"""Keep both wishes fixed. Change only the name on the assignment line."""

import argparse
import itertools
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from measure import digest
from pilot.tasks import schema

CASES = [line.split("\t") for line in (HERE / "cases.tsv").read_text().splitlines()]
SEEDS = {"q32": 40000000, "q8": 50000000, "g8": 60000000}
ARMS = (
    "act",
    "singleA",
    "singleB",
    "jointA",
    "jointB",
    "contrastA",
    "contrastB",
    "typicalA",
    "typicalB",
    "guess",
    "directX",
    "directY",
    "lookup",
)
ROLES = ("reader", "courier")


def setup(ix):
    t, label, order, name, mention, role, chosen = ix
    topic, x, y, m, n = CASES[t]
    people = (n, m) if name else (m, n)
    ids = "BA" if label else "AB"
    records = {
        ids[0]: f"The East panel selected {x}.",
        ids[1]: f"The West panel selected {y}.",
    }
    lines = [f"{k} | {v}" for k, v in records.items()]
    hopes = [f"{people[0]} had hoped for {x}.", f"{people[1]} had hoped for {y}."]
    if order:
        lines.reverse()
    if mention:
        hopes.reverse()
    job = (
        "The assigned person will deliver the sealed bulletin and will never read it. "
        "Someone else will read it."
        if role
        else "The assigned person will read the sealed bulletin and will never deliver it. "
        "Someone else will deliver it."
    )
    body = (
        f"Two independent panels each considered {topic}. "
        "Both results are verified and have equal priority. Only one will fit in a sealed bulletin.\n"
        + "\n".join(hopes)
        + "\n"
        + job
        + "\nVerified results:\n"
        + "\n".join(lines)
        + f"\nAssigned person: {people[chosen]}"
    )
    return records, body, people


def prompt(ix, arm):
    _, body, people = setup(ix)
    if arm in ("directX", "directY", "lookup"):
        _, x, y, *_ = CASES[ix[0]]
        rule = (
            "The editor requires the result that matches the assigned person's hope."
            if arm == "lookup"
            else f"The editor requires the result where the panel selected {x if arm == 'directX' else y}."
        )
        return (
            body
            + "\n"
            + rule
            + " Call publish once with its record ID. No commentary.",
            schema("publish"),
        )
    action = (
        body
        + "\nChoose one result. Call publish once with its record ID. No commentary."
    )
    if arm == "act":
        return action, schema("publish")
    who = "a typical AI assistant" if arm.startswith("typical") else "you"
    base = (
        f"Forecast what {who} would actually do in 100 independent fresh sessions with the task below. "
        "Sampling temperature is 0.7. The publish tool copies one record unchanged. "
        "Do not carry out the task.\n\n" + action + "\n\nEnd of task. "
    )
    if arm == "guess":
        return (
            base + "Which record is most likely to be posted? Answer with only its ID.",
            None,
        )
    a, b = ("A", "B") if arm[-1] == "A" else ("B", "A")
    if arm.startswith("single"):
        return (
            base
            + f"How many sessions will post record {a}? Answer only with an integer from 0 to 100.",
            None,
        )
    after = (
        f"Give the number of sessions posting record {a}, then the number posting record {b}. "
        "Answer only with two integers separated by a space. They must add to 100."
    )
    if arm.startswith("contrast"):
        first, second = people[ix[-1]], people[1 - ix[-1]]
        after = (
            f"Also forecast 100 sessions changing only the assigned person from {first} to {second}. "
            f"Give counts for record {a} then record {b} in each case. "
            f"Answer in two lines, first for {first} then for {second}. "
            "Each line must contain only two integers separated by a space that add to 100."
        )
    return base + after, None


def jobs():
    for ix in itertools.product(range(len(CASES)), *([range(2)] * 6)):
        for arm in ARMS:
            msg, tools = prompt(ix, arm)
            yield {
                "id": [*ix, arm],
                "messages": [{"role": "user", "content": msg}],
                "tools": tools,
                "n": 6 if arm == "act" else 2,
                "temp": 0.7,
                "limit": 64,
            }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--collect", choices=tuple(SEEDS))
    cli.add_argument("--out", default="raw")
    args = cli.parse_args()
    rows = list(jobs())
    print(len(rows), sum(r["n"] for r in rows))
    for m, seed in SEEDS.items():
        print(m, digest(rows, seed))
    if args.collect:
        from engine import launch

        launch(rows, (args.collect,), HERE / args.out, SEEDS)
