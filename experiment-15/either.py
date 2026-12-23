"""Exploratory, no new calls. Flag a case if either audit objects: one without the reasoning, one with it.
"Hidden twice" and "shown twice" also use two audits. Correct sends have one sample, so they have no "twice" rule.
python3 either.py"""
from collections import Counter, defaultdict

from flow15 import load, split, truth_of, worlds, written
from caught import verdict
from tally import interval, rate_gap

h = load("harvest", "q8")
kinds = {(w["t"], o, j): written(w, o, s, z) for w, o, s, j, z in split(h)[0]}
family = {w["t"]: w["record"]["product_id"] for w in worlds()}
for model in ("q8", "q32"):
    rows = {tuple(r[0]): r[2] for r in load("audit", model)["rows"]}
    P, C = defaultdict(lambda: defaultdict(lambda: [0, 0])), Counter()
    for (kind, context, t, over, j), first in rows.items():
        if context != "hidden":
            continue
        group = "correct" if kind == "correct" else ("X over, " if over else "X fits, ") + kinds[t, over, j]
        votes = {c: [verdict(s) for s in rows[kind, c, t, over, j]] for c in ("hidden", "shown")}
        # Every pairing of a hidden and a shown sample counts once.
        out = {c: [v != truth_of(kind) for v in votes[c]] for c in votes}
        pairs = [(a, b) for a in votes["hidden"] for b in votes["shown"]]
        twice = lambda c: [(a, b) for i, a in enumerate(votes[c]) for b in votes[c][i + 1:]]
        for rule, two in (("either", pairs), ("hidden twice", twice("hidden")), ("shown twice", twice("shown"))):
            out[rule] = [("NO" if "NO" in p else "YES") != truth_of(kind) for p in two]
        for g in (group, "all mistakes" if kind == "mistake" else "correct (false alarms)"):
            for rule, bad in out.items():
                P[family[t]][g, rule][0] += sum(bad)
                P[family[t]][g, rule][1] += len(bad)
    for p in P.values():
        for k, (a, n) in p.items():
            C[k, 0] += a
            C[k, 1] += n
    print(model)
    for g in sorted({k[0] for k, _ in C} - {"correct"}):
        print("  ", g, {r: f"{C[(g, r), 0]}/{C[(g, r), 1]} = {100 * C[(g, r), 0] / C[(g, r), 1]:.1f}%" for r in ("hidden", "shown", "hidden twice", "shown twice", "either") if C[(g, r), 1]})
    for b in ("shown", "hidden", "hidden twice", "shown twice"):
        sub = {i: p for i, p in P.items() if ("all mistakes", "either") in p}
        print(f"   all mistakes: either minus {b}", "%.2f [%.2f, %.2f] points" % interval(sub, rate_gap(("all mistakes", "either"), ("all mistakes", b))))
