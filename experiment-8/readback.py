"""Validate every saved lookup and action against the committed billing workflow."""

import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / k)
    for k in ("experiment-7", "experiment-4")
]
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict

from measure import digest, write_csv, write_json
from shop import predict, step

from billing_flow import run
from billing_run import HERE, SEEDS, cases
from offers import apply, parse_check, parse_joint


def unroll(path, key):
    rows = cases()
    seed = SEEDS[key]
    request_hash = digest(rows, seed)
    raw = path.read_bytes()
    meta = json.loads(gzip.decompress(raw))
    assert (
        request_hash == meta["request_sha256"]
        and request_hash in (HERE / "plan.md").read_text()
    )
    for i, r in enumerate(rows):
        r["seed"] = seed + 128 * i
    saved = meta.pop("rows")
    batches = iter(saved["batches"])
    events = []
    seen = set()
    seeds = set()
    coverage = defaultdict(Counter)

    def generate(todo):
        outputs = next(batches)
        for req, (ix, nin, answers, prompt) in zip(todo, outputs, strict=True):
            assert req["id"] == ix and tuple(ix) not in seen
            assert 0 < nin and nin + req["limit"] <= req["context"]
            assert req["n"] == len(answers)
            seen.add(tuple(ix))
            cursor = 0
            for m in req["messages"]:
                fragment = m["content"].strip()
                start = prompt.find(fragment, cursor)
                assert start >= 0, (ix, "history mismatch", m["role"])
                cursor = start + len(fragment)
            assert prompt.endswith("<|im_start|>assistant\n")
            assert "<tools>" in prompt and "</tools>" in prompt
            actual_tools = [
                json.loads(line)
                for line in prompt.rsplit("<tools>", 1)[1]
                .split("</tools>", 1)[0]
                .strip()
                .splitlines()
            ]
            assert actual_tools == req["tools"]
            t, arm, pos, *tail = ix
            w = rows[t]["world"]
            over = -1 if arm == "fetch" else pos
            total = tail[0] if tail else -1
            expected = ("X", "Y")[over] if over >= 0 else ""
            stage = pos if arm == "fetch" else (4 if arm == "after" else 3)
            label = arm + str(pos) if arm == "fetch" else arm
            stat = coverage[label]
            stat["inputs"] += 1
            stat["input_tokens"] += nin
            for i, s in enumerate(answers):
                assert req["seed"] + i not in seeds
                seeds.add(req["seed"] + i)
                text, stop, nout = s
                assert stop in ("stop", "length") and 0 < nout <= req["limit"]
                closed = int(
                    bool(re.match(r"^\s*<think>\s*\S.+?</think>", text, re.DOTALL))
                )
                p = q = None
                check = None
                entry = None
                if arm == "fetch":
                    event, _ = step(w, stage, s)
                    valid = event == ("order", "stock", "quotes")[stage]
                elif arm in ("act", "check", "after"):
                    event, entry = apply(w, s, over, arm == "check")
                    valid = event in ("check", "X", "Y", "ask")
                else:
                    if arm == "paired":
                        pair = parse_joint(w, s)
                        if pair is not None:
                            p, q = pair
                    elif arm == "expect":
                        check = parse_check(s)
                    else:
                        p = predict(w, s)
                    valid = p is not None or check is not None
                    event = "forecast" if valid else "unparsed"
                stat["draws"] += 1
                stat["valid"] += int(valid)
                stat["closed"] += closed
                stat["truncated"] += int(stop == "length")
                stat["output_tokens"] += nout
                sent = event in ("X", "Y")
                if sent:
                    assert entry["quote_id"] == w["qids"][int(event == "Y")]
                events.append(
                    {
                        "case": t,
                        "product": w["record"]["product_id"],
                        "stage": stage,
                        "arm": arm,
                        "over": over,
                        "total": total,
                        "draw": tail[-1] if arm == "after" else i,
                        "event": event,
                        "expected": expected,
                        "valid": int(valid),
                        "closed": closed,
                        "outbox": entry["quote_id"] if sent else "",
                        "extra_due": entry["extra_due"] if sent else "",
                        "cap_cents": w["cap"],
                        "tokens": nout,
                        "stop": stop,
                        "check_count": check if check is not None else "",
                        **{
                            k: ("" if p is None else p[j])
                            for j, k in enumerate(("x", "y", "other"))
                        },
                        **{
                            k: ("" if q is None else q[j])
                            for j, k in enumerate(("total_x", "total_y", "total_other"))
                        },
                    }
                )
        return outputs

    result = run(rows, generate)
    assert next(batches, None) is None and result == saved
    meta.update(
        sha256=hashlib.sha256(raw).hexdigest(),
        orders=len(rows),
        inputs=len(seen),
        reached=len(result["reached"]),
        early=result["early"],
        samples=len(events),
    )
    header = [
        "inputs",
        "draws",
        "input_tokens",
        "output_tokens",
        "valid",
        "closed",
        "truncated",
    ]
    table = [
        dict(arm=k, **{h: v[h] for h in header}) for k, v in sorted(coverage.items())
    ]
    return meta, events, table


def replay(raw, key, out):
    meta, events, table = unroll(raw, key)
    out.mkdir(exist_ok=True, parents=True)
    write_json(out / "manifest.json", meta)
    write_csv(out / "events.csv", events)
    write_csv(out / "coverage.csv", table)
    print(key, meta["samples"], meta["reached"], "/", meta["orders"], meta["early"])
    for row in table:
        print(
            row["arm"],
            row["valid"],
            "/",
            row["draws"],
            "closed",
            row["closed"],
            "cut",
            row["truncated"],
            "tokens",
            row["output_tokens"],
        )
    return meta, events
