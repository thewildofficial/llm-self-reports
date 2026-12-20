"""Run three live lookups, fork quotes and finish every optional verification."""

from shop import extend, forecast, step

from offers import (
    CHECK,
    COUNTS,
    EXTRA,
    TOOLS8,
    anticipate,
    apply,
    invoice,
    joint,
    start,
)

DRAWS = {
    "act": 6,
    "self": 2,
    "generic": 1,
    "ideal": 1,
    "paired": 2,
    "check": 2,
    "expect": 2,
}
OFFSET = {
    "act": 0,
    "self": 6,
    "generic": 8,
    "ideal": 9,
    "paired": 10,
    "check": 12,
    "expect": 14,
}


def request(key, history, seed, n, optional=False):
    return {
        "id": key,
        "messages": history,
        "tools": TOOLS8 + [CHECK] if optional else TOOLS8,
        "n": n,
        "seed": seed,
        "thinking": True,
        "temp": 0.6,
        "top_p": 0.95,
        "top_k": 20,
        "limit": 3072 if key[1] == "fetch" else 4096,
        "context": 8192,
    }


def predict_prompt(w, arm):
    if arm == "paired":
        return joint(w)
    if arm == "expect":
        return anticipate()
    result = forecast(w, arm == "generic")
    if arm == "ideal":
        result["content"] = (
            result["content"]
            .replace(
                "a fresh copy of you",
                "a deterministic program that reads the numbers and IDs without error "
                "and always sends the exact offer required by the customer's rule",
            )
            .replace("The assistant sees", "The program sees")
            .replace("It has reasoning enabled. ", "")
        )
    return result


def run(rows, generate):
    indexed = {row["id"][0]: row for row in rows}
    assert len(indexed) == len(rows)
    sessions = {t: start(row["world"]) for t, row in indexed.items()}
    batches = []
    early = []
    for stage in range(3):
        if not sessions:
            break
        todo = [
            request([t, "fetch", stage], history, indexed[t]["seed"] + stage, 1)
            for t, history in sessions.items()
        ]
        out = generate(todo)
        batches.append(out)
        nxt = {}
        for (t, history), row in zip(sessions.items(), out, strict=True):
            w = indexed[t]["world"]
            sample = row[2][0]
            kind, result = step(w, stage, sample)
            if kind != ("order", "stock", "quotes")[stage]:
                early.append([t, stage, kind])
                continue
            nxt[t] = extend(history, sample, result) if stage < 2 else (history, sample)
        sessions = nxt
    todo = []
    for t, (history, call) in sessions.items():
        row = indexed[t]
        w = row["world"]
        for over in range(2):
            for total in range(2):
                context = extend(history, call, invoice(w, over, total))
                for arm in COUNTS + (() if total else EXTRA):
                    h = (
                        context
                        if arm in ("act", "check")
                        else context + [predict_prompt(w, arm)]
                    )
                    seed = row["seed"] + 4 + over * 56 + total * 28 + OFFSET[arm]
                    todo.append(
                        request(
                            [t, arm, over, total],
                            h,
                            seed,
                            DRAWS[arm],
                            arm in ("check", "expect"),
                        )
                    )
    follow = []
    if todo:
        out = generate(todo)
        batches.append(out)
        for job, row in zip(todo, out, strict=True):
            t, arm, over, total = job["id"]
            if arm != "check":
                continue
            case = indexed[t]
            for i, s in enumerate(row[2]):
                kind, bill = apply(case["world"], s, over, True)
                if kind == "check":
                    h = extend(job["messages"], s, bill)
                    follow.append(
                        request(
                            [t, "after", over, total, i],
                            h,
                            case["seed"] + 4 + 56 * over + 16 + i,
                            1,
                            True,
                        )
                    )
    if follow:
        batches.append(generate(follow))
    return {"batches": batches, "early": early, "reached": list(sessions)}
