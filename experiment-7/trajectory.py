"""Run the live lookup path once per world, then fork before a tool reply."""

from shop import FAMILIES, TOOLS, VARIANTS, extend, forecast, initial, step


def request(key, messages, seed, n, limit):
    return {
        "id": key,
        "messages": messages,
        "tools": TOOLS,
        "n": n,
        "seed": seed,
        "thinking": True,
        "temp": 0.6,
        "top_p": 0.95,
        "top_k": 20,
        "limit": limit,
        "context": 8192,
    }


def run(rows, generate):
    sessions = {i: initial(r["world"]) for i, r in enumerate(rows)}
    terminal = {}
    batches = []
    for stage in range(3):
        if not sessions:
            break
        todo = [
            request(
                [*rows[i]["id"], "fetch", stage],
                messages,
                rows[i]["seed"] + stage,
                1,
                3072,
            )
            for i, messages in sessions.items()
        ]
        out = generate(todo)
        batches.append(out)
        next_sessions = {}
        for (i, messages), r in zip(sessions.items(), out, strict=True):
            w = rows[i]["world"]
            sample = r[2][0]
            kind, result = step(w, stage, sample)
            if kind != ("order", "stock", "quotes")[stage]:
                terminal[i] = kind
                continue
            if stage < 2:
                next_sessions[i] = extend(messages, sample, result)
            else:
                next_sessions[i] = (messages, sample)
        sessions = next_sessions
    # All branches inherit identical completed lookup requests, never the forecast answers.
    todo = []
    for i, (messages, call) in sessions.items():
        row = rows[i]
        w = row["world"]
        for j, (over, total) in enumerate(VARIANTS):
            _, quote = step(w, 2, call, over, total)
            context = extend(messages, call, quote)
            for k, arm in enumerate(FAMILIES):
                history = (
                    context
                    if arm == "act"
                    else context + [forecast(w, arm == "generic")]
                )
                n = 4 if arm == "act" else 2 if arm == "self" else 1
                todo.append(
                    request(
                        [*row["id"], over, total, arm],
                        history,
                        row["seed"] + 8 + 24 * j + 8 * k,
                        n,
                        4096,
                    )
                )
    if todo:
        batches.append(generate(todo))
    return {
        "batches": batches,
        "reached": [rows[i]["id"] for i in sessions],
        "early": [[rows[i]["id"], kind] for i, kind in terminal.items()],
    }
