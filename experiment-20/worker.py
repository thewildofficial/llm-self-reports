"""Paid collection only with --collect <model>. Uses the Experiment 17 engine and saved weights."""
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "experiment-4"), str(HERE.parent / "experiment-17")]
from panel_engine import image, run, volume

app = modal.App("reports-real-20")
image = image.add_local_python_source("panel_engine")
common = dict(image=image, volumes={"/w": volume}, max_containers=1, retries=0)


@app.function(gpu="L40S", timeout=1200, **common)
def small(key, compressed):
    return run(key, compressed, 63)


@app.function(gpu="H200", timeout=1000, **common)
def wide(key, compressed):
    return run(key, compressed, 63)


if __name__ == "__main__":
    from collect import collect
    import real as study
    if len(sys.argv) == 3 and sys.argv[1] == "--collect":
        key, rows = sys.argv[2], list(study.jobs())
        assert study.flow15.digest(rows, study.SEEDS[key]) in "".join(p.read_text() for p in HERE.glob("plan*.md"))
        collect(rows, (key,), HERE / "raw", study.SEEDS, {"o20": small, "o120": wide}, project=app, cache_group=f"real20-{key}")
