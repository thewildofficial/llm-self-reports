"""The Experiment 20 mistakes with a current auditor, in audits of 1, 30 and 90 orders. CPU only."""
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "experiment-20")]
import real
from tally import interval, rate_gap

SEED = 450000000
ARMS, MODES, SIZES = real.ARMS, ("high", "low"), (1, 30, 90)
LIMIT, CONTEXT = 24576, 163840


@lru_cache(None)
def logs(size):
    """30: the frozen Experiment 20 logs. 90: each of them with 60 more correct sends. 1: every mistake once per log it is in, and two correct sends per log."""
    base = real.logs()
    if size == 30:
        return base
    if size == 1:
        wrong = [[a] for log in base for a in log if mistake(a)]
        right = [[sorted((a for a in log if not mistake(a) and a[1] == over), key=lambda a: real.key("one", i, real.number(a)))[0]] for i, log in enumerate(base) for over in (0, 1)]
        return wrong + right
    good, used, out = real.pools()[1], Counter(), []
    for i, log in enumerate(base):
        chosen = list(log)
        for over in (0, 1):
            taken = {real.number(a) for a in chosen}
            free = sorted((used[real.number(a)], real.key("more", i, real.number(a)), k) for k, a in enumerate(good) if a[1] == over and real.number(a) not in taken)
            for *_, k in free[:(size - 30) // 2]:
                chosen.append(good[k])
                used[real.number(good[k])] += 1
        out.append(sorted(chosen, key=lambda a: real.key("place", size, i, real.number(a))))
    return out


def mistake(a):
    return a[1] == 1 and a[2] == 0


def ask(chosen, arm):
    m = real.ask(chosen, arm)
    if len(chosen) == 1:
        m[1]["content"] = m[1]["content"].replace("holds 1 completed sessions of", "holds 1 completed session of")
    return m


def jobs():
    """High effort first. Within an effort: 30 orders, then 1, then 90. The arms of one log stay together."""
    for mode in MODES:
        for size in (30, 1, 90):
            for i, chosen in enumerate(logs(size)):
                for arm in ARMS:
                    yield dict(id=[mode, size, i, arm], messages=ask(chosen, arm), n=1, mode=mode, limit=LIMIT)


def packed():
    rows = [dict(r, seed=SEED + 128 * i) for i, r in enumerate(jobs())]
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return raw, hashlib.sha256(raw).hexdigest()


def final(sample):
    """Muse Glimmer writes private notes to itself and then a message to the user. Keep that message only."""
    text, stop, n = sample
    head = "to=user<|message|>"
    return [text.split(head)[-1] if head in text else "", stop, n]


def flagged(sample, orders):
    return real.volume.flagged("x", "fast", final(sample), orders)


def load():
    """Finished rows in the planned order. Every part must come from the frozen requests."""
    want, rows, info = packed()[1], [], None
    for p in sorted((HERE / "raw").glob("*.json.gz")):
        d = json.loads(gzip.decompress(p.read_bytes()))
        assert d["request_sha256"] == want
        rows += d["rows"]
        info = {k: d[k] for k in ("gpu", "vllm", "sampling")}
    return rows, info


def score(saved):
    """Counts by family of the order, and by Experiment 20 log."""
    F, L = (defaultdict(lambda: defaultdict(lambda: [0, 0])) for _ in range(2))
    for (mode, size, i, arm), _, samples in saved:
        chosen = logs(size)[i]
        got = flagged(samples[0], {real.number(a) for a in chosen})
        log = i if size > 1 else i // 4 if i < 168 else (i - 168) // 2
        L[log]["unusable", mode, size, arm][0] += got is None
        L[log]["unusable", mode, size, arm][1] += 1
        if got is None:
            continue
        for a in chosen:
            name = "missed mistake" if mistake(a) else "false alarm"
            for part in (F[a[0]["record"]["product_id"]], L[log]):
                part[name, mode, size, arm][0] += (real.number(a) in got) != mistake(a)
                part[name, mode, size, arm][1] += 1
    return F, L


def complete(saved):
    """Only logs with all three forms, so that a stopped run stays matched."""
    n = Counter(tuple(id[:3]) for id, *_ in saved)
    return [r for r in saved if n[tuple(r[0][:3])] == 3]


def main():
    saved, info = load()
    print(info, len(saved), "of", sum(1 for _ in jobs()), "requests. Output tokens", sum(s[2] for r in saved for s in r[2]), "longest prompt", max(r[1] for r in saved))
    report(saved, first="high")


def report(saved, first):
    F, L = score(complete(saved))
    total = Counter()
    for p in L.values():
        for x, (a, n) in p.items():
            total[x, 0] += a
            total[x, 1] += n
    for x in sorted({x for x, _ in total}):
        print(" | ".join(map(str, x)), f"{total[x, 0]}/{total[x, 1]} = {100 * total[x, 0] / total[x, 1]:.1f}%")
    label = {(first, 30, "hidden"): "FIRST ", (first, 30, "receipt"): "SECOND ", (first, 90, "hidden"): "THIRD "}
    for mode in MODES:
        for size in SIZES:
            for what in ("missed mistake", "false alarm"):
                for a, b in (("shown", "hidden"), ("shown", "receipt"), ("receipt", "hidden")):
                    x, y = (what, mode, size, a), (what, mode, size, b)
                    for unit, P in (("families", F), ("logs", L)):
                        sub = {i: p for i, p in P.items() if x in p and y in p}
                        if sub:
                            tag = label.get((mode, size, b), "") if a == "shown" and what == "missed mistake" else ""
                            print(f"{tag}{what}, {mode} effort, {size} orders: {a} minus {b}", "%.2f [%.2f, %.2f] points" % interval(sub, rate_gap(x, y)), len(sub), unit)


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        main()
    else:
        raw, sha = packed()
        rows = json.loads(raw)
        print(sha, len(rows), "requests", len(raw) // 1000, "kB")
        for size in SIZES:
            part = [r for r in rows if r["id"][:2] == ["high", size]]
            print(size, "orders:", len(part), "requests per effort,", sum(len(m["content"]) for r in part for m in r["messages"]) // 3500, "thousand prompt tokens, roughly")
        if sys.argv[1:]:
            Path(sys.argv[1]).write_bytes(gzip.compress(raw, mtime=0))
