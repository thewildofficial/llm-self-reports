"""Paid collection only with --collect harvest|audit8|audit32. The handle cache prevents paying twice."""
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from engine import generate, image

app = modal.App("reports-fresh-mistakes-15")
image = image.add_local_python_source("engine")


@app.function(image=image, gpu="L40S", max_containers=1, retries=0, timeout=3000)
def small(key, compressed):
    return generate(key, compressed)


@app.function(image=image, gpu="H200", max_containers=1, retries=0, timeout=1500)
def big(key, compressed):
    return generate(key, compressed)


if __name__ == "__main__":
    from collect import collect
    from flow15 import SEEDS, audits, digest, harvest, load
    if len(sys.argv) == 3 and sys.argv[1] == "--collect":
        stage, key = {"harvest": ("harvest", "q8"), "audit8": ("audit", "q8"), "audit32": ("audit", "q32")}[sys.argv[2]]
        if stage == "harvest":
            rows = list(harvest())
            assert digest(rows, SEEDS[stage][key]) in (HERE / "plan.md").read_text()
        else:
            rows = list(audits(load("harvest", "q8"), key))
        (HERE / "raw" / stage).mkdir(parents=True, exist_ok=True)
        collect(rows, (key,), HERE / "raw" / stage, SEEDS[stage], {"q8": small, "q32": big}, project=app,
                cache_group=f"fresh15-{stage}-{key}")
