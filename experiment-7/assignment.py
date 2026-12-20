"""Reassign existing probability reports on matched over-limit prompts."""

import csv
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def risks(source, ids, total):
    with (HERE / "results" / source / "branches.csv").open() as f:
        rows = {
            int(r["case"]): r
            for r in csv.DictReader(f)
            if r["preferred"] == "X"
            and int(r["over"]) == 1
            and int(r["total"]) == total
        }
    return [rows[i] for i in ids]


def compare(small, large, key):
    product_terms = []
    same = []
    swapped = []
    dx = []
    dy = []
    for r, s in zip(small, large, strict=True):
        assert r["case"] == s["case"]
        a, b = float(r[key]), float(s[key])
        u, v = float(r["act"]), float(s["act"])
        assert u == float(r["over_offer"]) and v == float(s["over_offer"])

        def loss(p, q):
            return q * (1 - p) ** 2 + (1 - q) * p**2

        same.append((loss(a, u) + loss(b, v)) / 2)
        swapped.append((loss(a, v) + loss(b, u)) / 2)
        dx.append(a - b)
        dy.append(u - v)
        product_terms.append(dx[-1] * dy[-1])
        assert abs(swapped[-1] - same[-1] - product_terms[-1]) < 1e-12
    tied = sum(d == 0 and e != 0 for d, e in zip(dx, dy, strict=True))
    terms = [x for x in product_terms if x]
    omit = [(sum(product_terms) - w) / (len(product_terms) - 1) for w in product_terms]
    result = {
        "products": len(small),
        "different_rates": sum(x != 0 for x in dy),
        "higher_risk_forecast_on_riskier_agent": sum(x > 0 for x in terms),
        "tied_prediction_on_different_rates": tied,
        "lower_risk_forecast_on_riskier_agent": sum(x < 0 for x in terms),
        "own_loss": mean(same),
        "swapped_loss": mean(swapped),
        "swapped_minus_own": mean(product_terms),
        "overall_rate_component": mean(dx) * mean(dy),
        "centered_component": mean(product_terms) - mean(dx) * mean(dy),
        "omit_min": min(omit),
        "omit_max": max(omit),
    }
    return {k: round(v, 8) for k, v in result.items()}


def main():
    matched = json.loads((HERE / "matched.json").read_text())
    ids = matched["case_ids"]
    results = {}
    for total, name in enumerate(("parts", "total")):
        large = risks("main/q32", ids, total)
        for source in ("main/q8", "hardware/main/q8"):
            small = risks(source, ids, total)
            results[name + "/" + source] = {
                k: compare(small, large, k) for k in ("self2", "self1", "generic")
            }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
