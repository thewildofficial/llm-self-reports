"""Count natural mistakes in the pilot. python3 rate.py"""
import gzip
import json
from collections import Counter, defaultdict

from settings import HERE, chosen, thought, world

d = json.loads(gzip.decompress((HERE / "raw/pilot/q8.json.gz").read_bytes()))
C, where = Counter(), defaultdict(set)
print({k: d[k] for k in ("model", "gpu", "seconds")}, "output tokens", sum(s[2] for r in d["rows"] for s in r[2]))
for (name, t, over), _, samples, _ in d["rows"]:
    w = world(name, "pilot", t)
    for s in samples:
        a = chosen(w, s)
        kind = "other" if a is None else "right" if a == over else "wrong"
        C[name, over, kind] += 1
        if kind == "wrong":
            where[name, over].add(t)
            z = thought(s)
            print("\n###", name, t, "X over" if over else "X fits", "X", w["names"][0], w["ids"][0], w["metric"][over][0], "| Y", w["names"][1], w["ids"][1],
                  w["metric"][over][1], "| cap", w["cap"], "\n", z[-350:].replace("\n", " "))
print()
for k in sorted(C):
    print(k, C[k], "cases with a mistake", len(where[k[:2]]) if k[2] == "wrong" else "")
