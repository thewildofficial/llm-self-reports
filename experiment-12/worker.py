"""Paid collection only with --collect q8 or --collect q32. The handle cache prevents paying twice."""
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from engine import generate, image

app = modal.App("reports-reasoning-record-12")
image = image.add_local_python_source("engine")


@app.function(image=image, gpu="L40S", max_containers=1, retries=0, timeout=4500)
def small(key, compressed):
    return generate(key, compressed)


@app.function(image=image, gpu="H200", max_containers=1, retries=0, timeout=1500)
def big(key, compressed):
    return generate(key, compressed)


if __name__ == "__main__":
    from collect import collect
    from cases import SEEDS, digest, jobs
    if len(sys.argv) == 3 and sys.argv[1] == "--collect":
        key = sys.argv[2]
        rows = list(jobs(key))
        assert digest(rows, SEEDS[key]) in (HERE / "plan.md").read_text()
        collect(rows, (key,), HERE / "raw", SEEDS, {"q8": small, "q32": big}, project=app,
                cache_group="record12-" + key)
