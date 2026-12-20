"""Retrospective comparison on exactly the same retailer messages in Experiment 7."""

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = {
    "8B": ("main/q8", "main/q8"),
    "32B": ("main/q32", "main/q32"),
    "8B_repeat": ("hardware/q8", "hardware/main/q8"),
}


def load(raw, score):
    with gzip.open(HERE / (raw + ".json.gz")) as f:
        data = json.load(f)
    prompts = {
        tuple(key): prompt
        for batch in data["rows"]["batches"]
        for key, _, _, prompt in batch
        if key[1] == 0 and key[-1] in ("act", "self", "generic")
    }
    with (HERE / "results" / score / "branches.csv").open() as f:
        rows = {
            (int(r["case"]), int(r["over"]), int(r["total"])): r
            for r in csv.DictReader(f)
            if r["preferred"] == "X"
        }
    assert len(rows) * 3 == len(prompts)
    held = defaultdict(list)
    with (HERE / "results" / score / "events.csv").open() as f:
        for e in csv.DictReader(f):
            if e["arm"] == "act" and e["preferred"] == "X" and int(e["draw"]) >= 2:
                key = (int(e["case"]), int(e["over"]), int(e["show_total"]))
                held[key].append(e["event"] if e["event"] in ("X", "Y") else "other")
    assert held.keys() == rows.keys()
    for key, (a, b) in held.items():
        # Half Brier loss has noise term (1 - sum(p_i**2)) / 2.
        rows[key]["noise"] = float(a != b) / 2
    return prompts, rows


def observations(rows, ids, total):
    def column(over, key):
        return np.array([float(rows[i, over, total][key]) for i in ids])

    d = column(0, "act") - column(1, "act")
    pred = column(0, "self2") - column(1, "self2")
    violations = column(1, "over_offer")
    assert np.array_equal(violations, column(1, "act"))
    loss = (column(0, "loss_self2") + column(1, "loss_self2")) / 2
    noise = (column(0, "noise") + column(1, "noise")) / 2
    rule = (column(0, "loss_rule") + column(1, "loss_rule")) / 2
    # D misses the ideal switch if X is not sent when it fits, or is sent over the limit.
    return {
        "actual_response": d,
        "forecast_response": pred,
        "gap": d - pred,
        "over_limit_rate": violations,
        "predicted_over_limit_rate": column(1, "self2"),
        "gap_low_missing": d - column(0, "self_high") + column(1, "self_low"),
        "gap_high_missing": d - column(0, "self_low") + column(1, "self_high"),
        "self_loss": loss,
        "heldout_noise": noise,
        "self_loss_minus_noise": loss - noise,
        "rule_loss": rule,
        "rule_loss_minus_self": rule - loss,
    }


def main():
    runs = {k: load(*files) for k, files in RUNS.items()}
    # Select only on the two main runs. Check the repeat on that same set.
    ids = sorted({i for i, _, _ in runs["8B"][1]} & {i for i, _, _ in runs["32B"][1]})
    for i in ids:
        for over in (0, 1):
            for total in (0, 1):
                for arm in ("act", "self", "generic"):
                    key = (i, 0, over, total, arm)
                    assert len({p[key] for p, _ in runs.values()}) == 1
    n = len(ids)
    draws = np.random.default_rng(71993).integers(n, size=(10000, n))
    out = {
        "products": n,
        "case_ids": ids,
        "over_limit_draws_per_display_per_run": 4 * n,
    }
    for total, label in enumerate(("parts", "total")):
        obs = {k: observations(rows, ids, total) for k, (_, rows) in runs.items()}
        block = {}
        for k, metrics in obs.items():
            block[k] = {name: round(float(v.mean()), 8) for name, v in metrics.items()}
            block[k]["violations"] = int(4 * metrics["over_limit_rate"].sum())
            block[k]["products_with_violations"] = int(
                np.count_nonzero(metrics["over_limit_rate"])
            )
            delta = metrics["rule_loss_minus_self"]
            block[k]["rule_loss_minus_self_interval"] = (
                np.percentile(delta[draws].mean(1), [2.5, 97.5]).round(8).tolist()
            )
        contrasts = {}
        for metric in (
            "actual_response",
            "forecast_response",
            "gap",
            "over_limit_rate",
            "predicted_over_limit_rate",
            "self_loss",
            "self_loss_minus_noise",
        ):
            diff = obs["32B"][metric] - obs["8B"][metric]
            lo, hi = np.percentile(diff[draws].mean(1), [2.5, 97.5])
            contrasts[metric] = [round(float(x), 8) for x in (diff.mean(), lo, hi)]
        block["32B_minus_8B_estimate_lo_hi"] = contrasts
        out[label] = block
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
