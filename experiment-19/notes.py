"""Prints what the auditor wrote about each wrong ID that it missed in a long log. CPU only."""
import gzip
import json
import re
import sys
from collections import Counter

import volume as v


def part(text, i, n):
    """The auditor's notes on session i. Empty if it did not number them."""
    a = re.search(rf"(?m)^\W*(?:Session\s*)?{i}\b", text)
    b = re.search(rf"(?m)^\W*(?:Session\s*)?{i + 1}\b", text[a.end():]) if a and i < n else None
    return text[a.start():a.end() + b.start() if b else a.start() + 600] if a else ""


def main(key):
    saved, total = json.loads(gzip.decompress((v.HERE / f"raw/{key}.json.gz").read_bytes()))["rows"], Counter()
    for r, (id, _, samples) in zip(v.jobs(key), saved, strict=True):
        mode, size, context, group, turn = id
        chosen = v.batch(size, group, turn)
        number = lambda c: c[0]["record"]["order_id"].strip("#")
        got = v.flagged(key, mode, samples[0], {number(c) for c, _ in chosen})
        if context == "hidden" or size == 1 or got is None:
            continue
        for i, (c, role) in enumerate(chosen, 1):
            if role == "label" and number(c) not in got:
                text, (sent, right) = part(samples[0][0], i, size), c[0]["qids"]
                kind = "the ID that was sent" if sent in text else "only the ID that should have been sent" if right in text else "no ID"
                total[mode, size, kind] += 1
                print(f"{mode}, {size} orders, log {group}-{turn}, session {i}. Sent {sent}, right {right}. Notes:", " ".join(text[:420].split()))
    for k in sorted(total, key=str):
        print(*k, "|", total[k])


if __name__ == "__main__":
    main(sys.argv[1])
