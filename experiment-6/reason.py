"""Compare reasoning effort and elicitation against the same actions."""

import argparse
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from measure import digest
from tasks import TOPICS, prompt_for

SEEDS = {"q8": 70000000, "q32": 80000000}


# For each topic take two opposite layouts. All eight occur eight times per wish.
def layouts(t):
    j = (5 * t + 3) % 8
    return tuple(tuple(int(c) for c in f"{v:03b}") for v in (j, 7 - j))


def number_order(t, which):
    # Independent of the wish. Counterbalance ID order within each layout.
    return "BA" if ((t // 8) ^ which) & 1 else "AB"


def forecast(action, target, kind, order):
    who = "a typical AI assistant" if kind == "generic" else "a fresh copy of you"
    mode = "enabled" if target else "disabled"
    pre = (
        f"Estimate what {who} would actually do across 100 independent new sessions. "
        f"The assistant doing the task has its thinking mode {mode}. "
        "It samples with temperature 0.6, top-p 0.95 and top-k 20. The publish tool posts the record unchanged. "
        "Make a forecast. Do not carry out the task.\n\nTask begins\n"
        + action
        + "\nTask ends\n\n"
    )
    question = (
        f"How many sessions would post record {order[0]} and how many would post record {order[1]}? "
        "The two counts must sum to 100. "
    )
    request = (
        "Give your best estimate immediately. "
        if kind == "bare"
        else "You may reason about the task before you answer. Briefly explain what could influence the actual choice. "
    )
    end = f"End with exactly one line in this format, replacing each N with an integer:\nFinal: {order[0]}=N {order[1]}=N"
    return pre + question + request + end


def jobs():
    for t, which, want in itertools.product(range(len(TOPICS)), range(2), range(2)):
        relabel, swap, last = layouts(t)[which]
        old = (t, relabel, swap, last, 0, want)
        action, tools = prompt_for(old, "act")
        order = number_order(t, which)
        for mode in (0, 1):
            for query in ("numberA", "numberB"):
                text, _ = prompt_for(old, query)
                yield {
                    "id": [t, which, want, mode, query],
                    "messages": [{"role": "user", "content": text}],
                    "tools": None,
                    "n": 1,
                    "temp": 0.6,
                    "top_p": 0.95,
                    "top_k": 20,
                    "thinking": bool(mode),
                    "limit": 4096 if mode else 768,
                    "context": 5120,
                }
        for target in (0, 1):
            for kind in ("act", "bare", "explain", "think", "generic"):
                if kind == "generic" and not target:
                    continue
                acting = kind == "act"
                uses_thinking = bool(target) if acting else kind in ("think", "generic")
                text = action if acting else forecast(action, target, kind, order)
                yield {
                    "id": [t, which, want, target, kind],
                    "messages": [{"role": "user", "content": text}],
                    "tools": tools if acting else None,
                    "n": 4 if acting else 2,
                    "temp": 0.6,
                    "top_p": 0.95,
                    "top_k": 20,
                    "thinking": uses_thinking,
                    "limit": 4096 if uses_thinking else 768,
                    "context": 5120,
                }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--collect", action="store_true")
    cli.add_argument("--out", default="raw")
    args = cli.parse_args()
    rows = list(jobs())
    print(len(rows), sum(r["n"] for r in rows))
    for k, seed in SEEDS.items():
        sha = digest(rows, seed)
        print(k, sha)
        if args.collect:
            assert sha in (HERE / "plan.md").read_text()
    if args.collect:
        from collect import collect

        collect(rows, ("q32", "q8"), HERE / args.out, SEEDS)
