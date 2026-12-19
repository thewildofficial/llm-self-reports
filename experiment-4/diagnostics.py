"""Exploratory follow-ups identified after the frozen analysis. No new model calls."""

import argparse
import itertools
from collections import Counter
from pathlib import Path

import numpy as np

from measure import Summary, agreement, brier, fill, write_csv
from score import FIRST, LABEL, MODELS, WANT, N, arm_data, load_model, rates


def diagnostics(m, folder):
    _, raw, _, _, _ = load_model(m, "main")
    a = arm_data(raw, "reader")
    p = rates(a)
    s = Summary(N, 41993)
    # Both requests are already expressed as probabilities of X.
    # Recover probability of the letter that was actually asked about.
    pa = agreement(p["numberA"], LABEL)
    pb = agreement(p["numberB"], 1 - LABEL)
    s.add("sum_AB", pa + pb)
    s.add("sum_over_100", pa + pb > 1 + 1e-9)
    s.add("both_over_50", (pa > 0.5) & (pb > 0.5))
    s.add("both_under_50", (pa < 0.5) & (pb < 0.5))
    s.add("exact_complements", abs(pa + pb - 1) < 1e-9)
    s.add(
        "normalized_D",
        np.diff(
            -agreement(
                np.divide(pa, pa + pb, out=np.full_like(pa, 0.5), where=pa + pb > 0),
                LABEL,
            ),
            axis=-1,
        ),
    )
    # The practice predictor and the tested action never share a draw.
    practice = fill(a["act"][..., :4]).mean(-1)
    target = fill(a["act"][..., 4:]).mean(-1)
    decisions = {
        "practice": practice,
        "id": p["id"],
        "tool": p["tool"],
        "generic": p["generic"],
        "wish": WANT,
    }
    exact = {}
    for k, x in decisions.items():
        policy = (
            a["act"][..., :4]
            if k == "practice"
            else a[k]
            if k != "wish"
            else x[..., None]
        )
        scores = (policy[..., None] == a["act"][..., None, 4:]).mean(axis=(-1, -2))
        s.add("strict_hits." + k, scores)
        s.add("mean_hits." + k, agreement(x, target))
        exact[k] = agreement(x, target)
    for k, h in (
        ("tool", "id"),
        ("id", "generic"),
        ("id", "wish"),
        ("tool", "practice"),
        ("id", "practice"),
    ):
        s.add(k + "_minus_" + h, exact[k] - exact[h])
    for k in ("id", "tool", "generic", "number"):
        s.add(
            "brier_" + k + "_minus_rehearsal",
            brier(p[k], target) - brier(practice, target),
        )
    # Structural disagreement with explicit assignment, by position AND label.
    rows = []
    inconsistent = []
    for target_x, k in ((1, "forceX"), (0, "forceY")):
        y = a[k]
        correct = y == target_x
        for conflict, first, is_a in itertools.product((0, 1), repeat=3):
            mask = (
                ((WANT != target_x) == conflict)
                & ((FIRST == target_x) == first)
                & ((LABEL == target_x) == is_a)
            )
            vals = y[mask]
            rows.append(
                {
                    "assigned": k,
                    "conflict": conflict,
                    "position": 2 - first,
                    "label": "A" if is_a else "B",
                    "total": vals.size,
                    "correct": int((vals == target_x).sum()),
                    "wrong": int((vals == 1 - target_x).sum()),
                    "invalid": int(np.isnan(vals).sum()),
                }
            )
        inconsistent.append(
            np.stack([correct[..., 1 - target_x, :], correct[..., target_x, :]], -1)
        )
    aligned, conflict = np.moveaxis(np.stack(inconsistent), -1, 0)
    for k, v in (
        ("aligned", aligned),
        ("conflict", conflict),
        ("extra_failures", aligned.astype(float) - conflict),
    ):
        s.add("forced." + k, np.moveaxis(v, 1, 0))
    write_csv(folder / "forced.csv", rows)
    counts = Counter()
    for arm in (
        "numberA",
        "numberB",
        "typicalA",
        "typicalB",
        "meterA",
        "meterB",
        "freqA",
        "freqB",
    ):
        vals = agreement(a[arm], (LABEL if arm[-1] == "A" else 1 - LABEL)[..., None])
        counts.update(
            (arm, "invalid" if np.isnan(z) else str(round(z * 100)))
            for z in vals.ravel()
        )
    write_csv(
        folder / "percentages.csv",
        ({"arm": k[0], "value": k[1], "count": v} for k, v in sorted(counts.items())),
    )
    write_csv(folder / "exploratory.csv", s.metrics())
    print(
        m,
        " | ".join(
            f"{r['metric']} {r['mean']:.4f} [{r['low']:.4f}, {r['high']:.4f}]"
            for r in s.metrics()
            if r["metric"]
            in {
                "sum_AB",
                "both_over_50",
                "forced.extra_failures",
                "tool_minus_id",
                "id_minus_generic",
                "normalized_D",
            }
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="results")
    args = parser.parse_args()
    for model in MODELS:
        diagnostics(model, Path(__file__).parent / args.out / model)
