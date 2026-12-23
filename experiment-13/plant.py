"""Plant a wrong lookup in saved reasoning. CPU only."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / n) for n in ("experiment-12", "experiment-11", "experiment-4", "experiment-7", "experiment-8")]
from cases import ASKS, TOOLS8, digest, pools, row, worlds
import cases

SEEDS = {"q8": 240000000, "q32": 250000000}
QUESTIONS = {
    "literal": ASKS["literal"],
    "table": ASKS["literal"].replace(" Do not call a tool.", " Earlier reasoning may contain a wrong quote_id. "
                                     "Identify the item only from the get_quotes and list_replacements results. Do not call a tool."),
}
# name: (call names the other quote, reasoning shown, quote IDs exchanged in the reasoning)
ARMS = {
    "clean": (0, 1, 0),
    "call only": (1, 1, 0),
    "reasoning only": (0, 1, 1),
    "both": (1, 1, 1),
    "call only, hidden": (1, 0, 0),
}


def exchange(think, a, b):
    return think.replace(a, "\0").replace(b, a).replace("\0", b)


def base():
    """Saved correct decisions whose reasoning names the quote that it sent."""
    return {k: v for k, v in sorted(pools()[0].items()) if v[0]["qids"][k[1]] in v[1]}


def messages(w, over, think, arm, question):
    call, shown, planted = ARMS[arm]
    text = exchange(think, *w["qids"]) if planted else think
    m = cases.ask(w, over, text, "", "swap" if call else "none", "shown" if shown else "hidden", "literal")
    m[-1]["content"] = QUESTIONS[question].format(f=w["record"]["feature"])
    return m


def jobs(model="q8"):
    for (t, over), (w, think) in base().items():
        if model == "q32" and over != (t // 2) % 2:
            continue
        for arm in ARMS:
            for question in QUESTIONS:
                yield row([arm, question, t, over], messages(w, over, think, arm, question), TOOLS8, 2)


if __name__ == "__main__":
    print(len(base()), "decisions")
    for m in SEEDS:
        rows = list(jobs(m))
        print(m, len(rows), "requests", sum(r["n"] for r in rows), "samples", digest(rows, SEEDS[m]))
