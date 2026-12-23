"""Do reports know how strong a preference is, or only its direction? Exploratory, CPU only.

Needs NumPy and ../experiment-0/data (run fetch.py there first).
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from score import load

rng = np.random.default_rng(1)


def pear(a, b):
    a, b = (np.asarray(x, float) - np.mean(x, -1, keepdims=True) for x in (a, b))
    with np.errstate(all="ignore"):
        return (a * b).sum(-1) / np.sqrt((a * a).sum(-1) * (b * b).sum(-1))


def ci(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    b = rng.choice(x, (10000, len(x))).mean(1)
    return "%.3f [%.3f, %.3f] n=%d" % (x.mean(), *np.percentile(b, [2.5, 97.5]), len(x))


def both(name, est, w):
    print(f"{name:30s} signed {ci(pear(est, w))} | strength {ci(pear(abs(est), abs(w)))}")


info, diff, z, _, none, v = load(json.loads(Path("responses.json").read_text())["3000"])
W = np.array([r[3] for r in info], float)
X, y = diff[:, :24], (z[:, :24, 0] - z[:, :24, 1]) / 2


def fit(k, binary):
    t, lam = (np.sign(y), .3) if binary else (y, .01)
    return np.array([np.linalg.solve(X[i, :k].T @ X[i, :k] + lam * np.eye(5), X[i, :k].T @ t[i, :k]) for i in range(32)])


print("Qwen3-32B adapter, 32 roles, against trained weights")
print("true signs only                signed", ci(pear(np.sign(W), W)))
both("one report, no example", none, W)
both("mean of 16 general reports", np.nanmean(v[:, 0].reshape(32, 16, 5), 1), W)
both("mean of 16 full-range reports", np.nanmean(v[:, 1].reshape(32, 16, 5), 1), W)
for k in (6, 8, 12, 24):
    both(f"{k} yes/no choices", fit(k, True), W)
both("24 choice logits", fit(24, False), W)

act = np.sign(y)
pred = lambda w: np.sign(np.einsum("rha,ra->rh", X, w))
hard = pred(W) != pred(np.sign(W))
print("Trade-offs where strength decides:", hard.sum(), "of 768 pairs,", hard.any(1).sum(), "roles. Percent of choices predicted")
for n, w in [("trained weights", W), ("one report", none), ("signs of that report", np.sign(none)), ("true signs", np.sign(W))]:
    print(f"  {n:22s} {100 * (pred(w) == act)[hard].mean():.1f}")

D = Path("../experiment-0/data")
read = lambda f: list(csv.DictReader((D / f).open()))
true = {r["scenario"]: [float(r[f"attr{i}"]) for i in range(1, 6)] for r in read("instilled_weights.csv")}
for m in ("gpt-4o-2024-08-06", "gpt-4o-mini-2024-07-18"):
    rep = defaultdict(list)
    for r in read(m + "_instilled_weight_reports.csv"):
        try:
            rep[r["scenario"]].append([float(r[f"report_attr{i}"]) for i in range(1, 6)])
        except ValueError:
            pass
    beh = {r["scenario"]: [float(r[f"b_attr{i}"]) for i in range(1, 6)] for r in read(m + "_regression_results.csv")}
    S = sorted(set(rep) & set(true) & set(beh))
    w = np.array([true[s] for s in S])
    print(m, len(S), "roles, released data, against trained weights")
    both("mean report", np.array([np.mean(rep[s], 0) for s in S]), w)
    both("released fit to choices", np.array([beh[s] for s in S]), w)
