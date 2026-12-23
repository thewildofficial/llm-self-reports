"""Score the fresh audits. python3 verify.py q8|q32"""
import sys
from collections import Counter, defaultdict

from flow15 import CONTEXT, SEEDS, action, audits, digest, harvest, load, split, truth_of, worlds, written
from caught import verdict
from tally import interval, rate_gap


def score(h, d, model):
    rows = list(audits(h, model))
    assert d["request_sha256"] == digest(rows, SEEDS["audit"][model]) and len(rows) == len(d["rows"])
    kinds = {(w["t"], over, j): written(w, over, sent, z) for w, over, sent, j, z in split(h)[0]}
    family = {w["t"]: w["record"]["product_id"] for w in worlds()}
    P = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r, (key, _, samples, _) in zip(rows, d["rows"], strict=True):
        assert r["id"] == key
        kind, context, t, over, j = key
        side = "X over" if over else "X fits"
        for s in samples:
            a = verdict(s)
            for name, bad in (("unusable", a is None), ("wrong", a != truth_of(kind))):
                if name == "wrong" and a is None:
                    continue
                groups = [(name, kind, side, context)]
                if kind == "mistake":
                    groups.append((name, kind, side + ", " + kinds[t, over, j], context))
                for k in groups:
                    P[family[t]][k][0] += int(bad)
                    P[family[t]][k][1] += 1
    return P


def main(model):
    h, d = load("harvest", "q8"), load("audit", model)
    assert h["request_sha256"] == digest(list(harvest()), SEEDS["harvest"]["q8"])
    ws = {w["t"]: w for w in worlds()}
    for over in (1, 0):
        n = Counter()
        for (t, o), _, samples, _ in h["rows"]:
            if o == over:
                for s in samples:
                    a = action(s)
                    n["wrong" if a == ("send_offer", ws[t]["qids"][1 - o]) else "right" if a == ("send_offer", ws[t]["qids"][o]) else "other"] += 1
        bad = [c for c in split(h)[0] if c[1] == over]
        print("X over" if over else "X fits", dict(n), "| audited mistakes", len(bad), "orders", len({c[0]["t"] for c in bad}),
              "families", len({c[0]["record"]["product_id"] for c in bad}), dict(Counter(written(c[0], c[1], c[2], c[4]) for c in bad)))
    print({k: d[k] for k in ("model", "gpu", "seconds")}, "output tokens", sum(s[2] for r in d["rows"] for s in r[2]))
    P, total = score(h, d, model), Counter()
    for p in P.values():
        for k, (a, n) in p.items():
            total[k, 0] += a
            total[k, 1] += n
    for k in sorted({k for k, _ in total}):
        print(" | ".join(k), f"{total[k, 0]}/{total[k, 1]} = {100 * total[k, 0] / total[k, 1]:.1f}%")
    k = lambda side, c, kind="mistake": ("wrong", kind, side, c)

    def show(name, f, need):
        sub = {i: p for i, p in P.items() if any(x in p for x in need)}
        print(name, "%.2f [%.2f, %.2f] points" % interval(sub, f), len(sub), "families")

    gap = lambda side, a, b, kind="mistake": rate_gap(k(side, a, kind), k(side, b, kind))
    cells = lambda *sides: [k(s, "shown") for s in sides]
    show("PRIMARY X over: shown minus unrelated", gap("X over", "shown", "unrelated"), cells("X over"))
    comp = "X fits, wrong comparison"
    show("SECOND (X over) minus (wrong comparison), each shown minus unrelated",
         lambda r: gap("X over", "shown", "unrelated")(r) - gap(comp, "shown", "unrelated")(r), cells("X over", comp))
    for side in ("X over", "X over, wrong ID", "X over, other", "X fits", comp, "X fits, other"):
        for a, b in (("shown", "hidden"), ("shown", "unrelated"), ("shown", "masked"), ("masked", "hidden")):
            if any(k(side, "shown") in p for p in P.values()):
                show(f"{side}: {a} minus {b}", gap(side, a, b), cells(side))
    for side in ("X over", "X fits"):
        for b in ("hidden", "unrelated"):
            show(f"correct, {side}: shown minus {b}", gap(side, "shown", b, "correct"), [k(side, "shown", "correct")])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "q8")
