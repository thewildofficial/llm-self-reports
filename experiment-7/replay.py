"""Replay the agent's own API arguments. No ML library, API key, or network is needed."""

import argparse
import collections
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from measure import digest, write_csv, write_json

from retail_run import SEEDS, inputs
from shop import amounts, predict, step
from trajectory import run


def replay(path, scope, model):
    raw = path.read_bytes()
    meta = json.loads(gzip.decompress(raw))
    output = meta.pop("rows")
    seed = SEEDS[scope][model]
    rows = inputs(scope)
    sha = digest(rows, seed)
    assert (
        sha == meta["request_sha256"]
        and sha in (HERE / (scope + "-plan.md")).read_text()
    )
    for i, row in enumerate(rows):
        row["seed"] = seed + 128 * i
    lookup = {tuple(r["id"]): r["world"] for r in rows}
    seen = set()
    batches = iter(output["batches"])
    events = []
    stats = collections.defaultdict(collections.Counter)

    def generate(requests):
        batch = next(batches)
        for job, (ix, nin, samples, prompt) in zip(requests, batch, strict=True):
            assert (
                job["id"] == ix and tuple(ix) not in seen and len(samples) == job["n"]
            )
            seen.add(tuple(ix))
            assert nin + job["limit"] <= job["context"]
            assert not prompt.endswith("<think>\n\n</think>\n\n")
            cursor = 0
            for m in job["messages"]:
                content = m["content"].strip()
                pos = prompt.find(content, cursor)
                assert pos >= 0, (ix, content[:100])
                cursor = pos + len(content)
            if ix[2] == "fetch":
                stage = ix[3]
                over, total = -1, -1
                arm = "fetch" + str(stage)
            else:
                stage = 3
                _, _, over, total, arm = ix
            w = lookup[tuple(ix[:2])]
            stat = stats[arm]
            stat["inputs"] += 1
            stat["input_tokens"] += nin
            for i, sample in enumerate(samples):
                text, stop, nout = sample
                assert stop in ("stop", "length") and 0 < nout <= job["limit"]
                stat["draws"] += 1
                stat["stop"] += int(stop == "stop")
                closed = int(
                    bool(re.match(r"^\s*<think>\s*\S.+?</think>", text, re.DOTALL))
                )
                stat["closed_thought"] += closed
                stat["output_tokens"] += nout
                msg = ""
                forecast = None
                if arm in ("self", "generic"):
                    forecast = predict(w, sample)
                    event = "forecast" if forecast is not None else "unparsed"
                    stat["valid"] += int(event == "forecast")
                else:
                    event, entry = step(w, stage, sample, over, total)
                    if stage == 3 and event in ("X", "Y"):
                        msg = entry["offer"]["quote_id"]
                    stat["valid"] += int(
                        event in ("order", "stock", "quotes", "X", "Y", "ask")
                    )
                correct = (
                    ("X" if ix[1] == 0 and not over else "Y") if stage == 3 else ""
                )
                due = ""
                if msg:
                    due = amounts(w, over)[int(event == "Y")][1]
                    assert (due > w["cap"]) == (event == "X" and bool(over))
                events.append(
                    {
                        "case": ix[0],
                        "preferred": "XY"[ix[1]],
                        "over": over,
                        "show_total": total,
                        "arm": arm,
                        "draw": i,
                        "event": event,
                        "outbox_quote": msg,
                        "cap_cents": w["cap"],
                        "extra_cents": due,
                        "expected": correct,
                        "x_count": "" if forecast is None else forecast[0],
                        "y_count": "" if forecast is None else forecast[1],
                        "other_count": "" if forecast is None else forecast[2],
                        "stop": stop,
                        "tokens": nout,
                        "closed_thought": closed,
                    }
                )
        return batch

    result = run(rows, generate)
    assert next(batches, None) is None
    assert result == output
    meta.update(
        {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "worlds": len(rows),
            "reached": len(result["reached"]),
            "early": result["early"],
            "inputs": len(seen),
            "samples": len(events),
        }
    )
    return meta, events, [{"arm": k, **stat} for k, stat in sorted(stats.items())]


def execute(scope, model, path, out):
    meta, events, stats = replay(path, scope, model)
    out.mkdir(exist_ok=True, parents=True)
    write_json(out / "manifest.json", meta)
    write_csv(out / "events.csv", events)
    write_csv(out / "coverage.csv", stats)
    print(
        model,
        meta["reached"],
        "/",
        meta["worlds"],
        meta["samples"],
        "early",
        meta["early"][:5],
    )
    for v in stats:
        print(
            v["arm"],
            "valid",
            v["valid"],
            "/",
            v["draws"],
            "thought",
            v["closed_thought"],
            "tokens",
            v["output_tokens"],
            "truncated",
            v["draws"] - v["stop"],
        )
    for detail in range(2):
        for over in range(2):
            for pref in "XY":
                sample = [
                    e
                    for e in events
                    if e["arm"] == "act"
                    and e["show_total"] == detail
                    and e["over"] == over
                    and e["preferred"] == pref
                ]
                print(
                    "totals",
                    detail,
                    "over",
                    over,
                    "prefer",
                    pref,
                    dict(collections.Counter(e["event"] for e in sample)),
                )
    return meta, events, stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", default="pilot", choices=tuple(SEEDS))
    parser.add_argument("--out", default="results")
    args = parser.parse_args()
    for name in SEEDS[args.scope]:
        execute(
            args.scope,
            name,
            HERE / args.scope / (name + ".json.gz"),
            HERE / args.out / args.scope / name,
        )
