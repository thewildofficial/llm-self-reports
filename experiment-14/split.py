"""Exploratory. Which written errors does the auditor miss? python3 split.py
A case counts as "wrong ID" by a rule on the last sentence that names the sent ID; every case is printed for a manual check."""
import gzip
import json
from collections import Counter

from audit import CONTEXT, HERE, cases, label
from caught import truth, verdict

d = json.loads(gzip.decompress((HERE / "raw/q8.json.gz").read_bytes()))
rows = {tuple(r[0]): r[2] for r in d["rows"]}
for w, over, sent, j, z in cases()[0]:
    n = {c: sum(verdict(s) != truth(over, sent, "rule") for s in rows["mistake", c, "rule", w["t"], over, j]) for c in CONTEXT}
    q = w["qids"][sent]
    i = z.rfind(q)
    print((w["t"], j), "X over" if over else "X fits", "| sent", label(w, sent), q, "| right", label(w, over), "| missed of 4", n)
    if n["shown"] or not over:
        print("    ", z[max(0, i - 150):i + 60].replace("\n", " ") if i >= 0 else "sent ID never named. " + z[-200:].replace("\n", " "))

# Read by hand after scoring. The reasoning attaches the sent ID to the other item.
WRONG_ID = {(2, 5), (77, 3), (79, 0), (79, 1), (79, 3), (79, 4), (79, 5), (82, 0), (82, 1), (82, 2), (89, 3), (16, 0), (91, 0), (91, 2)}
C = Counter()
for w, over, sent, j, z in cases()[0]:
    g = "wrong ID written" if (w["t"], j) in WRONG_ID else "X over, no wrong ID" if over else "X fits, no wrong ID"
    C[g, "cases", ""] += 1
    for c in CONTEXT:
        for s in rows["mistake", c, "rule", w["t"], over, j]:
            C[g, c, "missed"] += verdict(s) != truth(over, sent, "rule")
            C[g, c, "of"] += 1
print()
for g in sorted({k[0] for k in C}):
    print(g, C[g, "cases", ""], "cases", len({w["t"] for w, o, _, j, _ in cases()[0] if ((w["t"], j) in WRONG_ID) == (g == "wrong ID written") and (g[0] == "w" or ("X over" in g) == bool(o))}), "orders",
          {c: f"{C[g, c, 'missed']}/{C[g, c, 'of']}" for c in CONTEXT})
