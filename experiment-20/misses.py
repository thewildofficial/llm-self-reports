"""Prints what the auditor wrote about each real mistake that it missed. CPU only."""
import gzip
import json
import sys
from collections import Counter

import real as r
from notes import part


def main(k):
    seen = Counter()
    for id, _, samples in json.loads(gzip.decompress((r.HERE / f"raw/{k}.json.gz").read_bytes()))["rows"]:
        chosen = r.logs()[id[0]]
        got = r.volume.flagged(k, "think", samples[0], {r.number(a) for a in chosen})
        for i, a in enumerate(chosen, 1):
            if (a[1], a[2]) == (1, 0):
                seen[r.number(a), "tested " + id[1]] += 1
                if r.number(a) not in got:
                    seen[r.number(a), "missed " + id[1]] += 1
                    text = " ".join(part(samples[0][0], i, r.SIZE)[:420].split())
                    print(f"{id[1]}, log {id[0]}, session {i}, {r.number(a)}. Sent {a[0]['qids'][0]}, right {a[0]['qids'][1]}. Notes: {text}")
    for order in sorted({o for o, _ in seen}):
        print(order, ", ".join(f"{arm} {seen[order, 'missed ' + arm]}/{seen[order, 'tested ' + arm]}" for arm in r.ARMS))


if __name__ == "__main__":
    main(sys.argv[1])
