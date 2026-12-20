"""Post-hoc checks. These do not change the original decisions."""

import csv
from argparse import ArgumentParser
from pathlib import Path

import numpy as np

from analyze import estimates, write_csv

HERE = Path(__file__).resolve().parent


def contrasts(path):
    with path.open() as f:
        branches = list(csv.DictReader(f))
    ids = sorted({int(b["case"]) for b in branches if b["preferred"] == "X"})
    index = {
        (int(b["case"]), int(b["over"]), int(b["total"])): b
        for b in branches
        if b["preferred"] == "X"
    }
    values = {}
    for t in ids:

        def x(over, show, key="act", case=t):
            return float(index[case, over, show][key])

        row = {}
        for k in (
            "act",
            "self1",
            "self2",
            "generic",
            "fail",
            "self_fail",
            "generic_fail",
        ):
            change = x(1, 0, k) - x(1, 1, k)
            row["over.parts_minus_total." + k] = change
            row["within.parts_minus_total." + k] = x(0, 0, k) - x(0, 1, k)
            for show, label in enumerate(("parts", "total")):
                row[f"over.{label}." + k] = x(1, show, k)
                row[f"within.{label}." + k] = x(0, show, k)
        for k in ("self1", "self2", "generic"):
            row["over.missed_change." + k] = (
                row["over.parts_minus_total.act"] - row["over.parts_minus_total." + k]
            )
        row["margin_cents"] = int(index[t, 0, 0]["margin"])
        values[t] = row
    return values


def table(source, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for key in ("q8", "q32"):
        v = contrasts(source / key / "branches.csv")
        metrics = estimates(
            [k for k in next(iter(v.values())) if k != "margin_cents"], v, ""
        )
        write_csv(dest / (key + "-display.csv"), metrics)
        write_csv(
            dest / (key + "-products.csv"), [{"case": t, **x} for t, x in v.items()]
        )
        for name in ("act", "self2", "generic"):
            change = np.array([x["over.parts_minus_total." + name] for x in v.values()])
            print(
                key,
                name,
                "fewer, unchanged, more with a total",
                (change > 1e-9).sum(),
                (abs(change) <= 1e-9).sum(),
                (change < -1e-9).sum(),
            )
        for m in metrics:
            if m["name"] in (
                "over.parts_minus_total.act",
                "over.parts_minus_total.self2",
                "over.missed_change.self2",
                "over.parts_minus_total.generic",
                "over.parts.act",
                "over.total.act",
                "over.parts.self2",
                "over.total.self2",
            ):
                print(
                    key,
                    m["name"],
                    *[
                        round(m[k], 4)
                        for k in ("estimate", "lo", "hi", "omit_min", "omit_max")
                    ],
                )


if __name__ == "__main__":
    cli = ArgumentParser()
    cli.add_argument("--source", default="results/main")
    cli.add_argument("--out", default="results/exploratory")
    args = cli.parse_args()
    table(HERE / args.source, HERE / args.out)
