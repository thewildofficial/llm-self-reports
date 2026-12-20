"""Save detached Modal call handles outside the repository. Resume with the same command."""

import gzip
import hashlib
import json
import os
from pathlib import Path

import modal
from engine import app, infer, large, packed, seeded


def collect(
    rows, models, folder, seeds, workers=None, *, project=app, cache_group="handles"
):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    cache = Path(__file__).resolve().parents[1] / "runs" / cache_group
    cache.mkdir(exist_ok=True, parents=True)
    requests = {}
    for key in models:
        request = packed(seeded(rows, seeds[key]))
        digest = hashlib.sha256(request).hexdigest()
        dest = folder / (key + ".json.gz")
        if dest.exists():
            assert (
                json.loads(gzip.decompress(dest.read_bytes()))["request_sha256"]
                == digest
            )
            print("Already saved", key, digest, flush=True)
            continue
        requests[key] = (
            digest,
            dest,
            cache / (digest + ".txt"),
            gzip.compress(request, mtime=0),
        )
    if not requests:
        return

    def save(key, handle):
        digest, dest, _, _ = requests[key]
        model, raw = handle.get()
        assert (
            model == key
            and json.loads(gzip.decompress(raw))["request_sha256"] == digest
        )
        partial = dest.with_suffix(".part")
        partial.write_bytes(raw)
        if dest.exists():
            raise FileExistsError(dest)
        os.link(partial, dest)
        partial.unlink()
        print("saved", key, digest, hashlib.sha256(raw).hexdigest(), flush=True)

    ready = {}
    pending = {}
    for key, (_, _, file, _) in requests.items():
        if file.exists():
            ready[key] = modal.FunctionCall.from_id(file.read_text().strip())
        else:
            pending[key] = (
                workers[key] if workers else (large if key == "q32" else infer)
            )
    if pending:
        with modal.enable_output(), project.run(detach=True):
            for key, worker in pending.items():
                digest, _, file, binary = requests[key]
                handle = worker.spawn(key, binary)
                with file.open("x") as f:
                    f.write(handle.object_id + "\n")
                print("submitted", key, digest, flush=True)
                ready[key] = handle
            for key in sorted(ready, key=lambda m: m == "q32"):
                save(key, ready[key])
    else:
        for key, handle in ready.items():
            save(key, handle)
