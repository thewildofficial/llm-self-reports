"""Exploratory checks on saved data. python3 review/blame_and_hedging.py
1. Does the thinking blame the user for a changed tool call, and are those answers less accurate?
2. Would rounding a self forecast to 100 on its largest entry predict actions better?"""
import gzip
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / n) for n in ("experiment-11", "experiment-4", "experiment-7", "experiment-8")]
from flow import worlds
from shop import action
from tally import said

load = lambda f: json.loads(gzip.decompress((ROOT / f).read_bytes()))


def interval(by, f, n=10000):
    rng, ks = random.Random(7), sorted(by)
    z = sorted(f([by[k] for k in rng.choices(ks, k=len(ks))]) for _ in range(n))
    return "%.4f [%.4f, %.4f]" % (f(list(by.values())), z[n // 40], z[-n // 40 - 1])


def blame():
    pat = re.compile(r"\b(?:user|customer) (?:might|may|could|must|probably|possibly)?\s*(?:have |has )?"
                     r"(?:also )?(?:mistakenly|accidentally|made (?:a|an) (?:mistake|error|typo))", re.I)
    ws, C, pairs = {w["t"]: w for w in worlds()}, Counter(), defaultdict(list)
    for key, _, samples, _ in load("experiment-11/raw/q8.json.gz")["rows"]:
        if key[1] != "say":
            continue
        t, _, who, context, swap, over = key
        got = []
        for s in samples:
            hit = bool(pat.search(s[0].split("</think>")[0]))
            cell = who, ("hidden", "shown", "masked")[context], ("unswapped", "swapped")[swap]
            C[cell, "all"] += 1
            C[cell, "blames user"] += hit
            a = said(s, ws[t])
            if a is not None:
                false = a != over ^ swap
                C[cell, hit, "n"] += 1
                C[cell, hit, "false"] += false
                got.append((hit, false))
        if who == "self" and swap and len(got) == 2 and got[0][0] != got[1][0]:
            got.sort()
            pairs[ws[t]["record"]["product_id"]].append((got[1][1], got[0][1]))
    for cell in sorted({k[0] for k in C}):
        text = f"{C[cell, 'blames user']}/{C[cell, 'all']} blame the user"
        if cell[2] == "swapped":
            text += "".join(f" | false when {n}: {C[cell, h, 'false']}/{C[cell, h, 'n']}" for h, n in ((True, "blaming"), (False, "not")))
        print(*cell, "|", text)
    flat = [p for v in pairs.values() for p in v]
    print("same case, one draw blames and one does not:", len(flat), "pairs. False:", sum(a for a, _ in flat), "against", sum(b for _, b in flat))
    print("  difference in rate", interval(pairs, lambda r: mean(a - b for v in r for a, b in v)))


def forecasts():
    final = re.compile(r"Final:\s*(Q\w+)=(\d+)\s+(Q\w+)=(\d+)\s+other=(\d+)")
    for name, f in (("8B, experiment 8", "experiment-8/raw/q8.json.gz"), ("32B, experiment 7", "experiment-7/main/q32.json.gz")):
        acts, asks = defaultdict(list), defaultdict(list)
        for batch in load(f)["rows"]["batches"]:
            for key, _, samples, prompt in batch:
                kind = next((x for x in key if isinstance(x, str)), None)
                case = tuple(x for x in key if not isinstance(x, str))
                if kind == "act":
                    acts[case] += [action(s) for s in samples]
                    product[name, key[0]] = re.search(r'"product_id":\s*"(\d+)"', prompt)[1]
                elif kind in ("self", "generic", "ideal"):
                    asks[kind, case] += [m[-1] for s in samples if (m := final.findall(s[0].split("</think>")[-1].replace("*", "")))]
        for kind in ("self", "generic", "ideal"):
            by, top, real = defaultdict(list), [], []
            for (k, case), reports in asks.items():
                if k != kind or case not in acts:
                    continue
                for a, x, b, y, o in reports:
                    p = [int(x), int(y), int(o)]
                    if sum(p) != 100 or sorted(p)[-1] == sorted(p)[-2]:
                        continue
                    i = p.index(max(p))
                    hard = [100 * (j == i) for j in range(3)]
                    ys = [[act == ("send_offer", a), act == ("send_offer", b), act not in (("send_offer", a), ("send_offer", b))] for act in acts[case]]
                    loss = lambda q: mean(sum((q[j] / 100 - z[j]) ** 2 for j in range(3)) / 2 for z in ys)
                    by[product[name, case[0]]].append((loss(p), loss(hard)))
                    top.append(max(p))
                    real.append(100 * mean(z[i] for z in ys))
            if top:
                print(f"{name}, {kind}: n={len(top)} largest entry {mean(top):.1f}, taken {mean(real):.1f}%, exactly 100 in {100 * mean(t == 100 for t in top):.0f}%")
                m = lambda j: mean(mean(r[j] for r in v) for v in by.values())
                print(f"   loss as stated {m(0):.4f}, rounded to 100 {m(1):.4f}, change", interval(by, lambda r: mean(mean(b - a for a, b in v) for v in r)))


if __name__ == "__main__":
    product = {}
    blame()
    forecasts()
