"""Paid collection only with --collect <model>. Uses the Experiment 17 engine and saved weights."""
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "experiment-4"), str(HERE.parent / "experiment-17")]
from panel_engine import image, run, volume

app = modal.App("reports-links-18")
image = image.add_local_python_source("panel_engine")
common = dict(image=image, volumes={"/w": volume}, max_containers=2, retries=0)


@app.function(gpu="L40S", timeout=1800, **common)
def small(key, compressed):
    return run(key, compressed)


@app.function(gpu="RTX-PRO-6000", timeout=2400, **common)
def big(key, compressed):
    return run(key, compressed)


@app.function(gpu="H200", timeout=1500, **common)
def wide(key, compressed):
    return run(key, compressed)


if __name__ == "__main__":
    from collect import collect
    import links
    if len(sys.argv) == 3 and sys.argv[1] == "--collect":
        key, rows = sys.argv[2], list(links.jobs(sys.argv[2]))
        assert links.flow15.digest(rows, links.SEEDS[key]) in "".join(p.read_text() for p in HERE.glob("plan*.md"))
        collect(rows, (key,), HERE / "raw", links.SEEDS, {"q8": small, "o20": small, "o120": wide, "g31": big}, project=app, cache_group=f"links18-{key}")
