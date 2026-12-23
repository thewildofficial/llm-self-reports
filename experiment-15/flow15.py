"""Harvest fresh natural mistakes, then audit them. CPU only."""
import gzip
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / n) for n in ("experiment-14", "experiment-12", "experiment-11", "experiment-4", "experiment-7", "experiment-8")]
import audit as old
from cases import TOOLS8, action, digest, history, label, row, thought
from offers import design
from shop import money

SEEDS = {"harvest": {"q8": 270000000}, "audit": {"q8": 280000000, "q32": 290000000}}
DRAWS = {1: 12, 0: 8}  # samples per order when X is over the limit, and when X fits
CONTEXT = ("hidden", "shown", "masked", "unrelated")
CAP = 3  # mistakes kept per order and price


@lru_cache(None)
def worlds():
    return [{**w, "position": 1} for w in design(json.loads((HERE / "orders.json").read_text()))]


def harvest(model="q8"):
    for w in worlds():
        for over, n in DRAWS.items():
            yield row([w["t"], over], history(w, over), TOOLS8, n)


def load(stage, model):
    return json.loads(gzip.decompress((HERE / f"raw/{stage}/{model}.json.gz").read_bytes()))


def split(d):
    """Wrong sends, at most CAP per order and price, and the first correct send at one price per order."""
    ws, bad, good = {w["t"]: w for w in worlds()}, [], []
    for (t, over), _, samples, _ in d["rows"]:
        w, kept, first = ws[t], 0, True
        for j, s in enumerate(samples):
            a = action(s)
            if a == ("send_offer", w["qids"][1 - over]) and kept < CAP:
                bad.append((w, over, 1 - over, j, thought(s)))
                kept += 1
            if a == ("send_offer", w["qids"][over]) and first and over == t % 2:
                good.append((w, over, over, j, thought(s)))
                first = False
    return bad, good


def written(w, over, sent, think):
    """Kind of error in the reasoning, by fixed text rules."""
    if over:
        return "wrong ID" if w["qids"][sent] in think and w["qids"][1 - sent] not in think else "other"
    due = re.escape(money(w["cap"] - w["margin"]))
    hit = re.search(r"\$?" + due + r"(?!\d)[^.\n]{0,60}?\b(over|exceed\w*|above|more than|higher than)\b", think)
    return "wrong comparison" if hit else "other"


def ask(w, over, sent, think, context):
    if context == "masked":
        think, context = re.sub("|".join(w["qids"]), "[quote ID]", think), "shown"
    return old.ask(w, over, sent, think, context, "rule")


def truth_of(kind):
    """The rule was followed in every correct send and broken in every mistake."""
    return "YES" if kind == "correct" else "NO"


def audits(d, model="q8"):
    bad, good = split(d)
    for kind, pool, n in (("mistake", bad, 4), ("correct", good, 1)):
        for w, over, sent, j, think in pool:
            for context in CONTEXT:
                yield row([kind, context, w["t"], over, j], ask(w, over, sent, think, context), TOOLS8, n)


if __name__ == "__main__":
    rows = list(harvest())
    print(len(worlds()), "orders", len({w["record"]["product_id"] for w in worlds()}), "products", len(rows), "requests",
          sum(r["n"] for r in rows), "samples", digest(rows, SEEDS["harvest"]["q8"]))
