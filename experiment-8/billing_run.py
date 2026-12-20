"""Print the workflow hash. Paid collection always requires an explicit switch."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "experiment-7"), str(HERE.parent / "experiment-4")]
from measure import digest

from offers import REV, design

SEEDS = {"q8": 140000000, "q32": 150000000}


def cases():
    data = json.loads((HERE / "orders.json").read_text())
    return [{"id": [w["t"]], "world": w, "revision": REV} for w in design(data)]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--collect", choices=tuple(SEEDS))
    args = cli.parse_args()
    rows = cases()
    print(len(rows), len({r["world"]["record"]["product_id"] for r in rows}))
    for model, seed in SEEDS.items():
        print(model, digest(rows, seed))
    if args.collect:
        from collect import collect

        from billing_worker import app, run8, run32

        m = args.collect
        assert digest(rows, SEEDS[m]) in (HERE / "plan.md").read_text()
        collect(
            rows, (m,), HERE / "raw", SEEDS, {"q8": run8, "q32": run32}, project=app
        )
