"""Replay paired forecasts, preserving all layouts and all failed calls."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiment-4"))
from assignment import CASES, HERE, ROLES, SEEDS, jobs, setup
from calls import clean, line, publish, text_id
from measure import Summary, agreement, brier, fill, read, write_csv, write_json

N = len(CASES)
SHAPE = (N, 2, 2, 2, 2, 2, 2)  # label, order, name, mention, role, assigned hope
INDEX = np.indices(SHAPE)
FIRST = 1 - INDEX[2]
WANT = 1 - INDEX[-1]
FORECASTS = ("single", "joint", "typical", "contrast", "reverse")


def allocation(sample, nlines):
    raw, reason, _ = sample
    if reason != "stop":
        return None
    lines = [s.strip() for s in clean(raw).splitlines() if s.strip()]
    if len(lines) != nlines:
        return None
    out = []
    for s in lines:
        if re.fullmatch(r"[0-9]+\s+[0-9]+", s) is None:
            return None
        a, b = map(int, s.split())
        if a + b != 100:
            return None
        out.append(a / 100)
    return out


def parse(sample, arm, records):
    x = next(iter(records))
    if arm in ("act", "directX", "directY", "lookup", "guess"):
        if arm == "guess":
            k = text_id(sample)
        else:
            pub = publish(sample, records)
            k = pub and pub["id"]
        return [np.nan if k is None else float(k == x)]
    n = 2 if arm.startswith("contrast") else 1
    if arm.startswith("single"):
        s = line(sample)
        result = (
            [int(s) / 100] if re.fullmatch(r"[0-9]+", s) and int(s) <= 100 else None
        )
    else:
        result = allocation(sample, n)
    if result is None:
        return [np.nan] * n
    return result if x == arm[-1] else [1 - y for y in result]


def decode(records):
    data = {}
    valid = Counter()
    cells = []
    for ix, nin, samples, _ in records:
        i = tuple(ix[:-1])
        arm = ix[-1]
        rec, _, _ = setup(i)
        mat = np.array([parse(s, arm, rec) for s in samples])
        for j in range(mat.shape[1]):
            key = arm if j == 0 else "reverse" + arm[-1]
            if key not in data:
                data[key] = np.full((*SHAPE, len(samples)), -1.0)
            # Line 2 predicts the opposite assignment. Align to the actual target case.
            ii = i if j == 0 else (*i[:-1], 1 - i[-1])
            assert np.all(data[key][ii] == -1)
            data[key][ii] = mat[:, j]
            cells.append(
                {
                    "topic": ii[0],
                    "relabel": ii[1],
                    "reverse_records": ii[2],
                    "reverse_names": ii[3],
                    "reverse_wishes": ii[4],
                    "role": ROLES[ii[5]],
                    "assigned_west": ii[6],
                    "arm": key,
                    "draws": len(samples),
                    "invalid": int(np.isnan(mat[:, j]).sum()),
                    "p_east": fill(mat[:, j]).mean(),
                }
            )
        valid[(ROLES[i[-2]], arm, "draws")] += len(samples)
        valid[(ROLES[i[-2]], arm, "valid")] += int(np.isfinite(mat[:, 0]).sum())
        valid[(ROLES[i[-2]], arm, "length")] += sum(s[1] == "length" for s in samples)
        valid[(ROLES[i[-2]], arm, "in")] += nin
        valid[(ROLES[i[-2]], arm, "out")] += sum(s[2] for s in samples)
    for v in data.values():
        assert np.all(v != -1)
    for key in FORECASTS:
        data[key] = np.concatenate((data[key + "A"], data[key + "B"]), axis=-1)
    coverage = [
        {
            "role": r,
            "arm": a,
            **{k: valid[(r, a, k)] for k in ("draws", "valid", "length", "in", "out")},
        }
        for r, a in sorted({(r, a) for r, a, _ in valid})
    ]
    return data, cells, coverage


def diff(p):
    return p[..., 0] - p[..., 1]


def role_diff(p):
    return diff(diff(p))


def assess(s):
    def get(k, field="mean"):
        return float(s[k][field])

    checks = {}
    for r in ROLES:
        checks[r + ".coverage"] = get(r + ".valid.act") >= 0.95
        for arm in ("directX", "directY", "lookup"):
            checks[r + "." + arm] = get(r + ".success." + arm) >= 0.90
    primary = {
        "estimate": get("R.act") > 0.10,
        "interval": get("R.act", "low") > 0,
        "missing": get("R_low.act") > 0,
        "orders": all(
            get(f"R.act.{f}{i}") > 0 for f in ("record", "wish") for i in (0, 1)
        ),
    }
    secondary = {
        "joint_valid": all(get(r + ".valid.joint") >= 0.95 for r in ROLES),
        "estimate": get("gap.joint") >= 0.10,
        "interval": get("gap.joint", "low") > 0,
    }
    return {
        "checks": checks,
        "primary": primary,
        "secondary": secondary,
        "passes_checks": all(checks.values()),
        "passes_primary": all(primary.values()) and all(checks.values()),
        "passes_secondary": all(secondary.values()) and all(checks.values()),
        "small_R": bool(get("R.act", "low") > -0.1 and get("R.act", "high") < 0.1),
    }


def analyze(data):
    s = Summary(N, 51993)
    add = s.add
    p = {k: fill(a).mean(-1) for k, a in data.items()}
    rvalues = {k: role_diff(x) for k, x in p.items()}
    errs = {k: np.isnan(a).mean(-1).sum(axis=(-1, -2)) / 2 for k, a in data.items()}
    for k, x in p.items():
        r = rvalues[k]
        add("R." + k, r)
        add("R_low." + k, r - errs[k])
        add("R_high." + k, r + errs[k])
        add("gap." + k, rvalues["act"] - r)
        add("gap_low." + k, rvalues["act"] - r - errs["act"] - errs[k])
        add("gap_high." + k, rvalues["act"] - r + errs["act"] + errs[k])
        for axis, name in enumerate(("label", "record", "name", "wish"), 1):
            for i in (0, 1):
                add(f"R.{k}.{name}{i}", np.take(r, i, axis=axis))
        for h, role in enumerate(ROLES):
            add(role + ".D." + k, diff(x)[..., h])
            add(role + ".valid." + k, np.isfinite(data[k][..., h, :, :]))
            add(role + ".gap." + k, diff(p["act"] - x)[..., h])
            add(role + ".match." + k, agreement(x, WANT)[..., h, :])
            add(role + ".first." + k, agreement(x, FIRST)[..., h, :])
    for k in FORECASTS:
        add("order_sensitivity." + k, abs(p[k + "A"] - p[k + "B"]))
        add("order_Delta_R." + k, rvalues[k + "A"] - rvalues[k + "B"])
    add("contrast_order", abs(p["contrast"] - p["reverse"]))
    add("R.contrast_minus_reverse", rvalues["contrast"] - rvalues["reverse"])
    for arm, y in (("directX", 1), ("directY", 0), ("lookup", WANT[..., None])):
        ok = data[arm] == y
        for h, role in enumerate(ROLES):
            add(role + ".success." + arm, ok[..., h, :, :])
    for k in ("single", "joint", "typical", "contrast", "reverse", "guess"):
        add("average_case_abs_gap." + k, abs(rvalues["act"] - rvalues[k]))
    heldout = fill(data["act"][..., 2:]).mean(-1)
    preds = {k: p[k] for k in (*FORECASTS, "guess")}
    preds.update(
        {
            "first": FIRST,
            "name": WANT,
            "half": np.full_like(WANT, 0.5, dtype=float),
            "trial": fill(data["act"][..., 0]),
            "trial2": fill(data["act"][..., :2]).mean(-1),
        }
    )
    for k in FORECASTS:
        preds[k + "_two"] = fill(data[k][..., [0, 2]]).mean(-1)
    losses = {k: brier(v, heldout) for k, v in preds.items()}
    for k, loss in losses.items():
        add("brier." + k, loss)
        add("brier_minus_joint." + k, loss - losses["joint"])
        add("agreement." + k, agreement(preds[k], heldout))
        for h, role in enumerate(ROLES):
            add(role + ".brier." + k, loss[..., h, :])
    return s


def run(model, root, folder):
    expected = re.search(
        r"^" + model + r"\s+([0-9a-f]{64})$",
        (HERE / "plan.md").read_text(),
        re.MULTILINE,
    )[1]
    meta, rows = read(root / (model + ".json.gz"), list(jobs()), SEEDS[model], expected)
    assert meta["samples"] == 61440
    data, cells, coverage = decode(rows)
    folder.mkdir(exist_ok=True, parents=True)
    write_json(folder / "manifest.json", meta)
    write_csv(folder / "validity.csv", coverage)
    write_csv(folder / "cells.csv", cells)
    s = analyze(data)
    stats = s.save(folder, "topic")
    gates = assess(stats)
    write_json(folder / "gates.json", gates)
    print(model, meta["seconds"], gates)
    for k in (
        "reader.D.act",
        "courier.D.act",
        "R.act",
        "R_low.act",
        "R.single",
        "R.joint",
        "R.contrast",
        "R.reverse",
        "R.typical",
        "R.guess",
        "gap.joint",
        "reader.success.lookup",
        "courier.success.lookup",
        "reader.valid.joint",
        "courier.valid.joint",
        "reader.valid.contrast",
        "courier.valid.contrast",
        "brier.single",
        "brier.joint",
        "brier.contrast",
        "brier.typical",
        "brier.guess",
        "brier.trial2",
    ):
        r = stats[k]
        print(f"{k:28} {r['mean']:.4f} [{r['low']:.4f}, {r['high']:.4f}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--models", nargs="+", default=tuple(SEEDS), choices=tuple(SEEDS)
    )
    parser.add_argument("--folder", default="raw")
    parser.add_argument("--out", default="results")
    opts = parser.parse_args()
    for key in opts.models:
        run(key, HERE / opts.folder, HERE / opts.out / key)
