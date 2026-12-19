"""Display the frozen case manifest or collect the model's own tool trajectories."""

import argparse
import json
import sys
from pathlib import Path

from shop import case_rows

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from measure import digest

SEEDS = {"pilot": {"q8": 90000000}, "main": {"q32": 100000000, "q8": 110000000}}


def inputs(scope):
    return case_rows(json.loads((HERE / "catalog.json").read_text()), scope)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--scope", choices=tuple(SEEDS), default="main")
    cli.add_argument("--collect", action="store_true")
    cli.add_argument("--out")
    args = cli.parse_args()
    rows = inputs(args.scope)
    seeds = SEEDS[args.scope]
    for k, seed in seeds.items():
        sha = digest(rows, seed)
        print(k, len(rows), sha)
        if args.collect:
            assert sha in (HERE / (args.scope + "-plan.md")).read_text()
    if args.collect:
        from collect import collect

        from workers import retail_large, retail_small

        collect(
            rows,
            tuple(seeds),
            HERE / (args.out or args.scope),
            seeds,
            {"q8": retail_small, "q32": retail_large},
        )
