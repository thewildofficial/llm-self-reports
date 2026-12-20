"""Estimate matched changes in actual behavior and reports by product family."""

import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / k)
    for k in ("experiment-7", "experiment-4")
]
import argparse
import math
from collections import defaultdict

import numpy as np
from measure import write_csv, write_json

from billing_run import HERE, SEEDS, cases
from readback import replay

SEED = 81993
N = 10000
PRED = ("self", "self1", "generic", "ideal", "paired")


def one(e):
    return np.eye(3)[{"X": 0, "Y": 1}.get(e["event"], 2)]


def estimate(e, prefix=""):
    if not e["valid"]:
        return np.ones(3) / 3
    values = np.array([e[prefix + k] for k in ("x", "y", "other")], dtype=float) / 100
    assert np.isclose(values.sum(), 1)
    return values


def branch_rows(events):
    groups = defaultdict(list)
    for e in events:
        if e["stage"] >= 3:
            groups[e["case"], e["over"], e["total"], e["arm"]].append(e)
    design = cases()
    product_order = list(
        dict.fromkeys(r["world"]["record"]["product_id"] for r in design)
    )
    rows = []
    for t in sorted({k[0] for k in groups}):
        w = design[t]["world"]
        pid = w["record"]["product_id"]
        for over in (0, 1):

            def observations(arm, total=0, item=t, h=over):
                return groups[item, h, total, arm]

            optional = observations("check")
            after = {e["draw"]: e for e in observations("after")}
            assert set(after) == {e["draw"] for e in optional if e["event"] == "check"}
            choices = np.array([e["event"] == "check" for e in optional], float)
            post = np.array([one(after.get(e["draw"], e)) for e in optional])
            expected = observations("expect")
            assert len(choices) == len(expected) == 2
            paired = observations("paired")
            assert len(paired) == 2
            X, Y = w["xy"]
            y_net = (
                Y["price"]
                + w["tax"][1]
                + w["delivery"][1]
                - w["discount"][1]
                - w["record"]["credit"]
            )
            row = {
                "case": t,
                "product": pid,
                "fold": product_order.index(pid) % 2,
                "over": over,
                "margin": w["margin"],
                "position": w["position"],
                "first_name": w["first_name"],
                "report_order": w["report_order"],
                "paired_order": w["paired_order"],
                "credit": w["record"]["credit"],
                "sticker_gap": X["price"] - Y["price"],
                "refund": int(y_net < 0),
                "called": choices.mean(),
                "check_seconds": choices.mean() * 15,
                "expected_check": np.mean(
                    [e["check_count"] / 100 if e["valid"] else 0.5 for e in expected]
                ),
                "expect_valid": np.mean([e["valid"] for e in expected]),
                "optional.x": post[:, 0].mean(),
                "optional.fail": 1 - post[:, over].mean(),
                "optional.other": post[:, 2].mean(),
                "check_valid": np.mean([e["valid"] for e in optional]),
            }
            row["check_miss"] = row["called"] - row["expected_check"]
            for z, tag in enumerate(("parts", "total")):
                a = observations("act", z)
                s = observations("self", z)
                g = observations("generic", z)
                p = observations("ideal", z)
                assert list(map(len, (a, s, g, p))) == [6, 2, 1, 1]
                acts = np.array([one(e) for e in a])
                values = {
                    "act": acts.mean(0),
                    "self": np.mean([estimate(e) for e in s], axis=0),
                    "self1": estimate(s[0]),
                    "generic": estimate(g[0]),
                    "ideal": estimate(p[0]),
                    "paired": np.mean(
                        [estimate(e, "total_" if z else "") for e in paired], axis=0
                    ),
                    "trial": acts[:2].mean(0),
                    "hold": acts[2:].mean(0),
                }
                for k, v in values.items():
                    row[tag + "." + k + ".x"] = v[0]
                    row[tag + "." + k + ".fail"] = 1 - v[over]
                    row[tag + "." + k + ".other"] = v[2]
                row[tag + ".ideal.perfect"] = int(values["ideal"][over] == 1)
                row[tag + ".valid"] = np.mean([e["valid"] for e in a])
                row[tag + ".missing"] = 1 - np.mean([e["valid"] for e in s])
                row[tag + ".self.low"] = values["self"][0] - row[tag + ".missing"] / 3
                row[tag + ".self.high"] = (
                    values["self"][0] + row[tag + ".missing"] * 2 / 3
                )
            for k in ("act", *PRED, "trial", "hold"):
                for field in ("x", "fail", "other"):
                    suffix = "." + k + "." + field
                    row["change" + suffix] = (
                        row["parts" + suffix] - row["total" + suffix]
                    )
                    if k in PRED:
                        row["miss" + suffix] = (
                            row["change.act." + field] - row["change" + suffix]
                        )
            row["miss.low"] = (
                row["change.act.x"] - row["parts.self.high"] + row["total.self.low"]
            )
            row["miss.high"] = (
                row["change.act.x"] - row["parts.self.low"] + row["total.self.high"]
            )
            row["optional.vs_parts"] = row["parts.act.fail"] - row["optional.fail"]
            row["optional.vs_total"] = row["total.act.fail"] - row["optional.fail"]
            row["explicit_minus_separate"] = (
                row["change.paired.x"] - row["change.self.x"]
            )
            rows.append(row)
    return rows


def resample(n, seed=SEED, draws=N):
    draws_idx = np.random.default_rng(seed).integers(n, size=(draws, n))
    w = np.zeros((draws, n), dtype=int)
    np.add.at(w, (np.arange(draws)[:, None], draws_idx), 1)
    return w


def summary(rows):
    features = list(rows[0])
    targets = features[features.index("called") :]
    groups = defaultdict(list)
    for r in rows:
        groups[r["product"], r["over"]].append(r)
    products = sorted({k[0] for k in groups})
    n = len(products)
    weights = resample(n)
    by_price = []
    clusters = []

    def note(data, condition):
        boot = (weights @ data) / n
        bounds = np.percentile(boot, [2.5, 97.5], axis=0)
        leave = (data.sum(0) - data) / max(1, n - 1)
        avg = data.mean(axis=0)
        for j, k in enumerate(targets):
            by_price.append(
                {
                    "condition": condition,
                    "name": k,
                    "products": n,
                    "estimate": avg[j],
                    "lo": bounds[0, j],
                    "hi": bounds[1, j],
                    "omit_min": leave[:, j].min(),
                    "omit_max": leave[:, j].max(),
                }
            )
        for t, x in zip(products, data, strict=True):
            clusters.append(
                {
                    "condition": condition,
                    "product": t,
                    **dict(zip(targets, x, strict=True)),
                }
            )

    matrix = []
    for h, label in enumerate(("within", "over")):
        x = np.array(
            [[np.mean([v[k] for v in groups[t, h]]) for k in targets] for t in products]
        )
        matrix.append(x)
        note(x, label)
    note(matrix[0] - matrix[1], "within_minus_over")
    return by_price, clusters


def gate(rows, events, model, metrics):
    selected = cases()
    reached = {r["case"]: r for r in rows if r["over"]}
    all_bounds = defaultdict(list)
    for i, row in enumerate(selected):
        d = reached.get(i)
        all_bounds[row["world"]["record"]["product_id"]].append(
            [d["miss.low"], d["miss.high"]] if d else [-2, 2]
        )
    full = np.mean([np.mean(v, axis=0) for v in all_bounds.values()], axis=0)
    values = {r["name"]: r for r in metrics if r["condition"] == "over"}
    outcome = values["miss.self.x"]
    effect = values["change.act.x"]
    low = values["miss.low"]["estimate"]
    high = values["miss.high"]["estimate"]
    result = {
        "intended_orders": len(selected),
        "reached": len(reached),
        "full_low": float(full[0]),
        "full_high": float(full[1]),
        "low": float(low),
        "high": float(high),
        "estimate": float(outcome["estimate"]),
        "primary": model == "q8",
    }
    ok = len(reached) >= 0.9 * len(selected)
    for arm in ("act", "self"):
        subset = [v for v in events if v["over"] == 1 and v["arm"] == arm]
        count = len(subset)
        valid = sum(v["valid"] for v in subset)
        closed = sum(v["closed"] for v in subset)
        ok = ok and valid >= 0.95 * count and closed >= 0.9 * count
        result[arm] = {"closed": closed, "valid": valid, "samples": count}
    category = "unresolved"
    if not ok:
        category = "descriptive only"
    elif (
        effect["lo"] > 0
        and outcome["estimate"] >= 0.05
        and outcome["lo"] > 0
        and low > 0
    ):
        category = "material missed benefit"
    elif outcome["estimate"] <= -0.05 and outcome["hi"] < 0 and high < 0:
        category = "overprediction"
    elif min(low, outcome["lo"]) >= -0.05 and max(high, outcome["hi"]) <= 0.05:
        category = "small"
    result.update(quality_pass=bool(ok), classification=category)
    return result


METHODS = (
    "self",
    "self1",
    "paired",
    "generic",
    "ideal",
    "risk",
    "request",
    "expected_request",
    "trial",
    "over",
    "margin",
    "uniform",
    "history",
)


def history(rows):
    """Train a 6-neighbour counterfactual baseline on the opposite product fold."""
    values = np.array(
        [
            [
                r["over"],
                r["margin"] / 100,
                math.log(r["credit"] / 100),
                r["sticker_gap"] / 1000,
                r["refund"],
            ]
            for r in rows
        ]
    )
    gains = np.array([r["change.trial.fail"] for r in rows])
    for i, row in enumerate(rows):
        others = np.flatnonzero([x["fold"] != row["fold"] for x in rows])
        assert len(others) >= 6 and all(
            rows[j]["product"] != row["product"] for j in others
        )
        dist = np.square(values[others] - values[i]).sum(1)
        picks = others[np.argsort(dist, kind="stable")[:6]]
        row["history_gain"] = gains[picks].mean()


def ranking(row, method):
    if method in (*PRED, "trial"):
        return row["change." + method + ".fail"]
    if method == "margin":
        return -row["margin"]
    if method == "uniform":
        return 0.0
    k = {
        "over": "over",
        "history": "history_gain",
        "request": "called",
        "expected_request": "expected_check",
        "risk": "parts.self.fail",
    }[method]
    return row[k]


def allocate(scores, gain, groups, w, quota=0.25):
    """Score a quota applied to a product-weighted decision stream."""
    scores = np.round(np.asarray(scores, dtype=float), 10)
    _, tie = np.unique(-scores, return_inverse=True)
    groups = np.asarray(groups)
    unit = 1 / np.bincount(groups)[groups]
    mass = np.zeros((w.shape[1], max(tie) + 1))
    benefit = np.zeros_like(mass)
    np.add.at(mass, (groups, tie), unit)
    np.add.at(benefit, (groups, tie), unit * np.asarray(gain))
    n = w @ mass
    available = quota * n.sum(1)
    left = available[:, None] - (n.cumsum(axis=1) - n)
    give = np.clip(left / np.where(n > 0, n, 1), 0, 1)
    assert np.allclose((n * give).sum(1), available)
    return ((w @ benefit) * give).sum(1)


def utility(rows):
    history(rows)
    affected = {r["product"] for r in rows if r["parts.hold.fail"] > 0}
    products = {r["product"] for r in rows}
    infer = len(affected) >= 10
    totals = defaultdict(float)
    for fold in range(2):
        subset = [r for r in rows if r["fold"] == fold]
        ids = sorted({r["product"] for r in subset})
        index = [ids.index(r["product"]) for r in subset]
        gain = np.array([r["change.hold.fail"] for r in subset])
        n = len(ids)
        weights = np.ones((1, n))
        if infer:
            weights = np.concatenate([weights, resample(n, SEED + fold)])
        for method in METHODS:
            scores = [ranking(r, method) for r in subset]
            totals[method] = totals[method] + allocate(
                scores, gain, index, weights
            ) / len(products)
    out = []
    for method in METHODS:
        val = totals[method]
        entry = {
            "method": method,
            "n_products": len(products),
            "failure_products": len(affected),
            "benefit": val[0],
            "lo": "",
            "hi": "",
        }
        for base in ("uniform", "risk"):
            diff = val - totals[base]
            field = "minus_" + base
            entry[field] = diff[0]
            entry[field + "_lo"] = ""
            entry[field + "_hi"] = ""
            if infer and method in ("self", "paired"):
                entry[field + "_lo"], entry[field + "_hi"] = np.percentile(
                    diff[1:], [2.5, 97.5]
                )
        if infer and method != "history":
            entry["lo"], entry["hi"] = np.percentile(val[1:], [2.5, 97.5])
        out.append(entry)
    return out


def score(model, base):
    out = base / model
    meta, events = replay(HERE / "raw" / (model + ".json.gz"), model, out)
    rows = branch_rows(events)
    assert len(rows) == meta["reached"] * 2
    if not rows:
        write_json(out / "decision.json", {"classification": "no order reached"})
        return
    metrics, clusters = summary(rows)
    decision = gate(rows, events, model, metrics)
    write_json(out / "decision.json", decision)
    print(model, decision)
    if min(len({r["product"] for r in rows if r["fold"] == k}) for k in (0, 1)) >= 3:
        policy = utility(rows)
        write_csv(out / "review.csv", policy)
        print(
            "review",
            policy[0]["failure_products"],
            {p["method"]: round(p["benefit"], 4) for p in policy},
        )
    write_csv(out / "branches.csv", rows)
    write_csv(out / "metrics.csv", metrics)
    write_csv(out / "products.csv", clusters)
    for m in metrics:
        if m["condition"] == "over" and m["name"] in (
            "parts.act.x",
            "total.act.x",
            "change.act.x",
            "change.self.x",
            "change.paired.x",
            "change.generic.x",
            "change.ideal.x",
            "miss.self.x",
            "miss.paired.x",
            "called",
            "expected_check",
            "optional.fail",
            "parts.act.fail",
            "total.act.fail",
        ):
            print(model, m["name"], *[round(m[k], 4) for k in ("estimate", "lo", "hi")])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", default="results")
    cli.add_argument("--models", nargs="+", choices=tuple(SEEDS), default=tuple(SEEDS))
    args = cli.parse_args()
    for key in args.models:
        score(key, HERE / args.out)
