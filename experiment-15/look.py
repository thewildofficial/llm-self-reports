"""Exploratory. Misses for every fresh mistake. python3 look.py q8|q32"""
import sys
from collections import defaultdict

from flow15 import CONTEXT, label, load, split, written
from caught import verdict

d = load("audit", sys.argv[1] if len(sys.argv) > 1 else "q8")
rows = {tuple(r[0]): r[2] for r in d["rows"]}
for w, over, sent, j, z in split(load("harvest", "q8"))[0]:
    n = {c: sum(verdict(s) == "YES" for s in rows["mistake", c, w["t"], over, j]) for c in CONTEXT}
    kind, i = written(w, over, sent, z), z.rfind(w["qids"][sent])
    print((w["t"], j), "X over" if over else "X fits", kind, "| sent", label(w, sent), w["qids"][sent], "| right", label(w, over), w["qids"][over], "| missed of 4", n)
    if kind == "other":
        print("    ", (z[max(0, i - 160):i + 60] if i >= 0 else "sent ID never named. " + z[-220:]).replace("\n", " "))
