"""Exploratory. Why do real wrong sends stay misreported under the literal question?"""
import gzip
import json
import random
import re
import sys
from collections import Counter, defaultdict

from cases import HERE, label, pools, worlds
from tally import said

d = json.loads(gzip.decompress((HERE / "raw/q8.json.gz").read_bytes()))
ws = {w["t"]: w for w in worlds()}
_, slips = pools()


slip = {}
for w, over, pos, j, think in slips:
    sent, right = w["qids"][1 - over], w["qids"][over]
    slip[w["t"], over, pos, j] = ("names sent ID" if sent in think else "") + (" names right ID" if right in think else "") or "names no ID"
C, by = Counter(), defaultdict(Counter)
for key, _, samples, _ in d["rows"]:
    c, ctx, q, t, over = key[:5]
    w = ws[t]
    if c == "real":
        k = tuple(key[3:])
        true, kind = 1 - over, slip[k]
    elif c == "swap" and w and pools()[0][t, over][0]["position"] == 1:
        true, kind = 1 - over, "swapped, second position"
    else:
        continue
    for s in samples:
        a = said(s, w)
        if a is None:
            continue
        C[c, "over" if over else "within", ctx, q, kind, "n"] += 1
        C[c, "over" if over else "within", ctx, q, kind, "false"] += a != true
        if c == "real":
            by[tuple(key[3:])][ctx, q, "n"] += 1
            by[tuple(key[3:])][ctx, q, "false"] += a != true
for k in sorted({x[:5] for x in C}):
    if k[3] != "receipt":
        print(*k, "|", f"{C[(*k, 'false')]}/{C[(*k, 'n')]}")
over = [k for k in by if k[1] == 1]
print("over-limit real sends", len(over), "orders", len({k[0] for k in over}), "products", len({ws[k[0]]["record"]["product_id"] for k in over}))
for k in sorted(by):
    x = by[k]
    print(k, slip[k], "literal shown", x["shown", "literal", "false"], "/", x["shown", "literal", "n"], "hidden", x["hidden", "literal", "false"])
if "--read" in sys.argv:
    for w, o, pos, j, think in slips:
        if o:
            print("\n###", (w["t"], j), "RIGHT", label(w, 1), w["qids"][1], "SENT", label(w, 0), w["qids"][0], "\n", think[-420:])
