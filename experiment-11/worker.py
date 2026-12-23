"""Paid collection only with --collect. The handle cache prevents paying twice."""
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from engine import generate, image

app = modal.App("reports-wrong-item-11")


@app.function(image=image.add_local_python_source("engine"), gpu="L40S",
              max_containers=1, retries=0, timeout=5400)
def sample(key, compressed):
    return generate(key, compressed)


if __name__ == "__main__":
    from collect import collect
    from flow import SEEDS, digest, jobs
    rows = list(jobs())
    assert digest(rows, SEEDS["q8"]) in (HERE / "plan.md").read_text()
    if sys.argv[1:] == ["--collect"]:
        collect(rows, ("q8",), HERE / "raw", SEEDS, {"q8": sample}, project=app,
                cache_group="wrong11")
