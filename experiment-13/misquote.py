"""Exploratory. Does the report's visible thinking pair the sent quote ID with the other item's SKU?
A pairing must be one ID and one SKU within the same sentence with no other ID or SKU between them.
python3 misquote.py q8|q32"""
import gzip
import json
import re
import sys
from collections import Counter

from planted import ARMS, HERE, said, worlds
from plant import base, exchange


def pairs(text, ids, skus):
    """Set of (id index, sku index) that stand next to each other."""
    hits = [(m.start(), m.end(), m[0]) for m in re.finditer("|".join(ids + skus), text)]
    out = set()
    for (_, e, a), (s, _, b) in zip(hits, hits[1:]):
        if (a in ids) != (b in ids) and s - e <= 40 and not re.search(r"\.\s|\n", text[e:s]):
            i, k = (a, b) if a in ids else (b, a)
            out.add((ids.index(i), skus.index(k)))
    return out


def main(model):
    d = json.loads(gzip.decompress((HERE / f"raw/{model}.json.gz").read_bytes()))
    ws, B, C = {w["t"]: w for w in worlds()}, base(), Counter()
    for (arm, q, t, over), _, samples, _ in d["rows"]:
        w = ws[t]
        ids, skus = w["qids"], [v["sku"] for v in w["xy"]]
        notes = exchange(B[t, over][1], *ids) if ARMS[arm][2] else B[t, over][1]
        copied = "SKU in notes" if ARMS[arm][1] and any(k in notes for k in skus) else "no SKU in notes"
        true = over ^ ARMS[arm][0]
        for s in samples:
            a = said(s, w)
            if a is None:
                continue
            p = pairs(s[0].split("</think>")[0], ids, skus)
            wrong, right = any(i != k for i, k in p), any(i == k for i, k in p)
            C[arm, q, copied, "false" if a != true else "true",
              "both pairings" if wrong and right else "wrong pairing" if wrong else "right pairing" if right else "no pairing"] += 1
    for k, v in sorted(C.items()):
        print(" | ".join(k), v)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "q8")
