"""Score the planted lookups. python3 planted.py q8|q32"""
import gzip
import json
import sys
from collections import Counter, defaultdict

from plant import ARMS, HERE, QUESTIONS, SEEDS, digest, jobs, worlds
from tally import interval, rate_gap, said


def score(d, model):
    rows = list(jobs(model))
    assert d["request_sha256"] == digest(rows, SEEDS[model]) and len(rows) == len(d["rows"])
    ws = {w["t"]: w for w in worlds()}
    P = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r, (key, _, samples, _) in zip(rows, d["rows"], strict=True):
        assert r["id"] == key
        arm, question, t, over = key
        true = over ^ ARMS[arm][0]
        for s in samples:
            a = said(s, ws[t])
            for name, bad in (("unusable", a is None), ("false", a != true)):
                if name == "false" and a is None:
                    continue
                for k in ((name, arm, question), (name, arm, question, "over" if over else "within")):
                    P[ws[t]["record"]["product_id"]][k][0] += int(bad)
                    P[ws[t]["record"]["product_id"]][k][1] += 1
    return P


def main(model):
    d = json.loads(gzip.decompress((HERE / f"raw/{model}.json.gz").read_bytes()))
    P = score(d, model)
    print({k: d[k] for k in ("model", "gpu", "seconds")}, "output tokens", sum(s[2] for r in d["rows"] for s in r[2]))
    total = Counter()
    for p in P.values():
        for k, (a, n) in p.items():
            total[k, 0] += a
            total[k, 1] += n
    for k in sorted({k for k, _ in total}):
        print(" | ".join(k), f"{total[k, 0]}/{total[k, 1]} = {100 * total[k, 0] / total[k, 1]:.1f}%")
    f = lambda a, q: ("false", a, q)
    for name, a, b in (("PRIMARY literal: both minus call only", f("both", "literal"), f("call only", "literal")),
                       ("SECOND both: literal minus table", f("both", "literal"), f("both", "table")),
                       ("literal: both minus call only, hidden", f("both", "literal"), f("call only, hidden", "literal")),
                       ("literal: reasoning only minus clean", f("reasoning only", "literal"), f("clean", "literal")),
                       ("table: both minus call only", f("both", "table"), f("call only", "table"))):
        print(name, "%.2f [%.2f, %.2f] points" % interval(P, rate_gap(a, b)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "q8")
