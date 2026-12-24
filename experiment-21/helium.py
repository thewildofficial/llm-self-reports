"""Send the audits to Gemini Helium with the Antigravity command-line tool. Usage: helium.py run MINUTES | score"""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import again

HERE = Path(__file__).resolve().parent
PARTS, SAVED = HERE.parent / "runs/helium", HERE / "raw/helium.json.gz"
MODEL, WORKERS = "gemini-helium-low", 10
ALLOWED = {"user_input", "agent_response"}


def jobs():
    """Low effort. All audits of 30 orders, then 90. The three forms of one log stay together."""
    return [dict(id=r["id"], text="\n\n".join(m["content"] for m in r["messages"])) for r in again.jobs() if r["id"][0] == "low" and r["id"][1] > 1]


def digest(rows):
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def one(row, folder, stop):
    path = PARTS / ("-".join(map(str, row["id"])) + ".json")
    if path.exists() or time.time() > stop:
        return
    p = subprocess.run(["agy", "--model", MODEL, "--output-format", "stream-json", "--disable-slash-commands", "--print", row["text"]], cwd=folder, stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, timeout=600)
    events = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]
    end = next((e["result"] for e in events if e.get("event") == "result"), None)
    if p.returncode or not end:
        print("failed", row["id"], p.returncode, (p.stderr or p.stdout[-300:])[-300:].replace("\n", " "), flush=True)
        return
    steps = sorted({str(e["step_update"].get("step_type")) for e in events if "step_update" in e})
    path.write_text(json.dumps(dict(id=row["id"], steps=steps, result=end)))
    print(time.strftime("%H:%M:%S"), row["id"], steps, end.get("usage", {}).get("output_tokens"), flush=True)


def run(minutes):
    rows, stop = jobs(), time.time() + 60 * minutes
    sha = digest(rows)
    assert sha in (HERE / "plan.md").read_text()
    PARTS.mkdir(parents=True, exist_ok=True)
    # An empty folder with a neutral name, so that no project file or name reaches the model.
    with tempfile.TemporaryDirectory(prefix="audit", dir="/tmp") as folder, ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(lambda r: one(r, folder, stop), rows))
    done = [json.loads((PARTS / ("-".join(map(str, r["id"])) + ".json")).read_text()) for r in rows if (PARTS / ("-".join(map(str, r["id"])) + ".json")).exists()]
    SAVED.parent.mkdir(exist_ok=True)
    keep = lambda e: {k: v for k, v in e.items() if "id" not in k}
    out = dict(model=MODEL, request_sha256=sha, rows=[dict(d, result=keep(d["result"])) for d in done])
    SAVED.write_bytes(gzip.compress(json.dumps(out, separators=(",", ":")).encode(), mtime=0))
    print("saved", len(done), "of", len(rows), flush=True)


def text(result):
    return next(result[k] for k in ("response", "text", "output", "result") if isinstance(result.get(k), str))


def load():
    d = json.loads(gzip.decompress(SAVED.read_bytes()))
    assert d["request_sha256"] == digest(jobs())
    return d["rows"]


def rows():
    """In the form that again.py scores."""
    return [[r["id"], 0, [["to=user<|message|>" + text(r["result"]), "stop", r["result"].get("usage", {}).get("output_tokens", 0)]]] for r in load() if set(r["steps"]) <= ALLOWED]


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(float(sys.argv[2]))
    elif sys.argv[1:] == ["score"]:
        print("steps", Counter(tuple(r["steps"]) for r in load()))
        again.report(rows(), first="low")
    else:
        r = jobs()
        print(digest(r), len(r), "requests")
