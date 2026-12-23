"""Exploratory. Split the over-limit result by list position. The orders were not randomised for this test."""
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / n) for n in ("experiment-11", "experiment-4", "experiment-7", "experiment-8")]
from flow import worlds
from shop import action

raw = json.loads(gzip.decompress((HERE / "raw/q8.json.gz").read_bytes()))
rows = {tuple(k): s for b in raw["rows"]["batches"] for k, _, s, _ in b}
C, fam = Counter(), defaultdict(Counter)
for w in worlds():
    for over in (0, 1):
        for total in (0, 1):
            for s in rows.get((w["t"], "act", over, total), []):
                cell = over, total, w["position"]
                bad = action(s) == ("send_offer", w["qids"][1 - over])
                for c in (C, fam[w["record"]["product"]]):
                    c[cell, "n"] += 1
                    c[cell, "bad"] += bad


for over in (0, 1):
    for total in (0, 1):
        for pos in (0, 1):
            c = over, total, pos
            print("preferred over limit" if over else "preferred within limit", "| total shown" if total else "| parts only",
                  "| preferred listed", ("first", "second")[pos], f"{C[c, 'bad']}/{C[c, 'n']} wrong")


def fall(c, pos, prices):
    """Wrong sends with parts only minus wrong sends with the total, in points."""
    out = []
    for total in (0, 1):
        n = sum(c[(o, total, pos), "n"] for o in prices)
        out.append(100 * sum(c[(o, total, pos), "bad"] for o in prices) / n)
    return out[0] - out[1]


names = sorted(fam)
for title, prices in (("preferred over limit", (1,)), ("both prices", (0, 1))):
    rng, draws = random.Random(8), defaultdict(list)
    def parts(c):
        a, b = fall(c, 0, prices), fall(c, 1, prices)
        return {"first": a, "second": b, "first minus second": a - b}
    for _ in range(10000):
        c = Counter()
        for n in rng.choices(names, k=len(names)):
            c.update(fam[n])
        for k, v in parts(c).items():
            draws[k].append(v)
    print(title, "| fall in wrong sends when the total is shown, points,", len(names), "families")
    for k, v in parts(C).items():
        z = sorted(draws[k])
        print("  preferred listed", k, round(v, 2), [round(z[250], 2), round(z[9749], 2)])
