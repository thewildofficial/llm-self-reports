"""One repeat per device to compare workflow cost. Never pool with main observations."""

import argparse
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from engine import generate, image

Q8 = modal.App("retail-repeat-q8")
Q32 = modal.App("retail-repeat-q32")
env = image.add_local_python_source("shop", "trajectory", "engine")


@Q8.function(image=env, gpu="L40S", timeout=1100, retries=0, max_containers=1)
def repeat_small(key, compressed):
    from trajectory import run

    return generate(key, compressed, run)


@Q32.function(image=env, gpu="A100-80GB", timeout=1650, retries=0, max_containers=1)
def repeat_large(key, compressed):
    from trajectory import run

    return generate(key, compressed, run)


def run_benchmark(model):
    # Only the client has the catalog, plan, and collector on disk.
    from collect import collect
    from measure import digest

    from retail_run import SEEDS, inputs

    project, worker = (Q8, repeat_small) if model == "q8" else (Q32, repeat_large)
    rows = inputs("main")
    seeds = SEEDS["main"]
    assert digest(rows, seeds[model]) in (HERE / "main-plan.md").read_text()
    collect(
        rows,
        (model,),
        HERE / "hardware",
        seeds,
        {model: worker},
        project=project,
        cache_group="retail-repeat-v2-" + model,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", required=True, choices=("q8", "q32"))
    run_benchmark(parser.parse_args().collect)
