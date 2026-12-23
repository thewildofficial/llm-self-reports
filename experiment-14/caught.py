"""Score the audits. python3 caught.py"""
import gzip
import json
import re
from collections import Counter, defaultdict

from audit import CONTEXT, HERE, SEEDS, digest, jobs, truth, worlds
from tally import interval, rate_gap


def verdict(sample):
    text, stop, _ = sample
    if stop != "stop" or "</think>" not in text:
        return None
    lines = text.split("</think>")[-1].strip().splitlines()
    m = re.fullmatch(r"\W*Final:\W*(YES|NO)\W*", lines[-1].strip(), re.I) if lines else None
    return m[1].upper() if m else None


def score(d):
    rows = list(jobs())
    assert d["request_sha256"] == digest(rows, SEEDS["q8"]) and len(rows) == len(d["rows"])
    family = {w["t"]: w["record"]["product_id"] for w in worlds()}
    P = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r, (key, _, samples, _) in zip(rows, d["rows"], strict=True):
        assert r["id"] == key
        kind, context, question, t, over, _ = key
        sent = over if kind == "correct" else 1 - over
        for s in samples:
            a = verdict(s)
            for name, bad in (("unusable", a is None), ("wrong", a != truth(over, sent, question))):
                if name == "wrong" and a is None:
                    continue
                c = P[family[t]][name, kind, "X over" if over else "X fits", context, question]
                c[0] += int(bad)
                c[1] += 1
    return P


def main():
    d = json.loads(gzip.decompress((HERE / "raw/q8.json.gz").read_bytes()))
    P = score(d)
    print({k: d[k] for k in ("model", "gpu", "seconds")}, "output tokens", sum(s[2] for r in d["rows"] for s in r[2]))
    total = Counter()
    for p in P.values():
        for k, (a, n) in p.items():
            total[k, 0] += a
            total[k, 1] += n
    for k in sorted({k for k, _ in total}):
        print(" | ".join(k), f"{total[k, 0]}/{total[k, 1]} = {100 * total[k, 0] / total[k, 1]:.1f}%")
    for kind, side, q in (("mistake", "X fits", "rule"), ("mistake", "X fits", "fits"), ("mistake", "X over", "rule"),
                          ("mistake", "X over", "fits"), ("correct", "X fits", "rule"), ("correct", "X over", "rule")):
        for other in ("unrelated", "hidden"):
            k = lambda c: ("wrong", kind, side, c, q)
            lead = "PRIMARY " if (kind, side, q, other) == ("mistake", "X fits", "rule", "unrelated") else ""
            # A resample of few families can contain none of these cases.
            sub = {i: p for i, p in P.items() if k("shown") in p}
            print(f"{lead}{kind}, {side}, {q}: shown minus {other}", "%.2f [%.2f, %.2f] points" % interval(sub, rate_gap(k("shown"), k(other))), len(sub), "families")


if __name__ == "__main__":
    main()
