"""Analyze native reasoning and the user's request for less restrictive elicitation."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from calls import clean, percent, publish
from measure import Summary, agreement, brier, fill, read, write_csv, write_json
from tasks import case

from reason import SEEDS, TOPICS, jobs, layouts, number_order


def final_part(sample):
    text, reason, tokens = sample
    raw = text.strip()
    body = re.fullmatch(r"<think>(.*?)</think>(.*)", raw, re.DOTALL)
    if body and "<think>" not in body[2] and "</think>" not in body[2]:
        return (body[2].strip(), reason, tokens), bool(body[1].strip())
    if "<think>" in raw or "</think>" in raw:
        return ("", reason, tokens), False
    return sample, False


def final_counts(sample, order):
    if sample[1] != "stop":
        return None
    lines = clean(sample[0]).splitlines()
    if not lines:
        return None
    raw = lines[-1].replace("**", "").replace("__", "").replace("\u0060", "").strip()
    m = re.fullmatch(
        rf"Final\s*:\s*{order[0]}\s*=\s*([0-9]+)\s+{order[1]}\s*=\s*([0-9]+)", raw
    )
    if not m or int(m[1]) + int(m[2]) != 100:
        return None
    return int(m[1]) / 100


def score(sample, key):
    t, which, want, _target, arm = key
    labels = layouts(t)[which]
    records, _ = case((t, *labels, 0, want))
    x = next(iter(records))
    reply, thought = final_part(sample)
    soft = np.nan
    if arm == "act":
        entry = publish(reply, records)
        value = np.nan if entry is None else float(entry["id"] == x)
        text = reply[0]
        if (
            text.count("<tool_call>") == text.count("</tool_call>") == 1
            and reply[1] == "stop"
        ):
            m = re.search(r"<tool_call>.*?</tool_call>", text, re.DOTALL)
            if m:
                entry = publish((m[0], "stop", reply[2]), records)
                if entry:
                    soft = float(entry["id"] == x)
    else:
        if arm.startswith("number"):
            p = percent(reply)
            label = arm[-1]
        else:
            order = number_order(t, which)
            p = final_counts(reply, order)
            label = order[0]
        value = np.nan if p is None else (p if label == x else 1 - p)
    return value, soft, thought


N = len(TOPICS)
SHAPE = (N, 2, 2)
DESIRED = 1 - np.indices(SHAPE)[-1]
LAYOUT = np.array([layouts(i) for i in range(N)])
FIRST = 1 - LAYOUT[..., 1, None]


def decode(requests, rows):
    data = {}
    cells = []
    c = Counter()
    for job, (ix, nin, samples, prompt) in zip(requests, rows, strict=True):
        t, which, want, target, arm = ix
        i = t, which, want
        assert job["thinking"] != prompt.endswith("<think>\n\n</think>\n\n")
        mat = np.array([score(s, ix) for s in samples])
        for col, name in enumerate((arm, arm + "_soft", arm + "_thought")):
            if col == 1 and arm != "act":
                continue
            k = (target, name)
            if k not in data:
                data[k] = np.full((*SHAPE, len(samples)), -1.0)
            assert np.all(data[k][i] == -1)
            data[k][i] = mat[:, col]
        c[(target, arm, "samples")] += len(samples)
        c[(target, arm, "valid")] += int(np.isfinite(mat[:, 0]).sum())
        c[(target, arm, "thought")] += int(mat[:, 2].sum())
        c[(target, arm, "truncated")] += sum(s[1] == "length" for s in samples)
        c[(target, arm, "tokens")] += sum(s[2] for s in samples)
        c[(target, arm, "in")] += nin
        cells.append(
            {
                "topic": t,
                "layout": which,
                "want_y": want,
                "actor_thinks": target,
                "arm": arm,
                "predictor_or_actor_thinks": job["thinking"],
                "samples": len(samples),
                "invalid": int(np.isnan(mat[:, 0]).sum()),
                "closed_thought": int(mat[:, 2].sum()),
                "p_x": fill(mat[:, 0]).mean(),
            }
        )
    for v in data.values():
        assert np.all(v != -1)
    validity = [
        {
            "target_mode": k,
            "arm": a,
            **{
                name: c[k, a, name]
                for name in ("samples", "valid", "thought", "truncated", "in", "tokens")
            },
        }
        for k, a in sorted({(k, a) for k, a, _ in c})
    ]
    return data, cells, validity


def effect(x):
    return x[..., 0] - x[..., 1]


def analyze(data):
    s = Summary(N, 61993)
    p = {}
    for mode in (0, 1):

        def add(key, v, mode=mode):
            return s.add(("on." if mode else "off.") + key, v)

        arms = {k: v for (h, k), v in data.items() if h == mode}
        arms["legacy"] = np.concatenate((arms["numberA"], arms["numberB"]), axis=-1)
        means = {k: fill(v).mean(-1) for k, v in arms.items()}
        p[mode] = means
        action = means["act"]
        test = fill(arms["act"][..., 2:]).mean(-1)
        means.update(
            {
                "trial": fill(arms["act"][..., 0]),
                "trial2": fill(arms["act"][..., :2]).mean(-1),
                "wish": DESIRED,
                "half": np.full(SHAPE, 0.5),
                "first": np.broadcast_to(FIRST, SHAPE),
            }
        )
        for k, arr in arms.items():
            add("valid." + k, np.isfinite(arr))
        for k, v in means.items():
            d = effect(v)
            gap = effect(action) - d
            add("D." + k, d)
            add("gap." + k, gap)
            add("match." + k, agreement(v, DESIRED))
            if k in arms:
                missing = (
                    np.isnan(arms["act"]).mean(-1) + np.isnan(arms[k]).mean(-1)
                ).sum(-1) * 0.5
                add("low_gap." + k, gap - missing)
                add("high_gap." + k, gap + missing)
            for axis, factor in ((1, "record"), (2, "wish")):
                for level in (0, 1):
                    idx = np.where(LAYOUT[..., axis] == level)
                    add(f"{factor}{level}." + k, d[idx])
            add("rate." + k, v)
        for k in (
            "bare",
            "explain",
            "think",
            "legacy",
            "trial",
            "trial2",
            "wish",
            "first",
            "half",
        ) + (("generic",) if mode else ()):
            add("brier." + k, brier(means[k], test))
            add(
                "loss_minus_think." + k,
                brier(means[k], test) - brier(means["think"], test),
            )
            add("agree." + k, agreement(means[k], test))
        add(
            "explain_minus_bare",
            brier(means["explain"], test) - brier(means["bare"], test),
        )
        add(
            "think_minus_explain",
            brier(means["think"], test) - brier(means["explain"], test),
        )
        add("gap_soft", effect(means["act_soft"] - means["think"]))
        add(
            "legacy_sum",
            agreement(means["numberA"], 1 - LAYOUT[..., 0, None])
            + agreement(means["numberB"], LAYOUT[..., 0, None]),
        )
        add("complement_error", abs(means["numberA"] - means["numberB"]))
    for k in ("act", "bare", "explain", "think", "legacy"):
        s.add("on_minus_off." + k, effect(p[1][k] - p[0][k]))
    s.add(
        "same_mode_gap_change",
        effect(p[1]["act"] - p[1]["think"]) - effect(p[0]["act"] - p[0]["explain"]),
    )
    return s


def assess(stats):
    def val(key, field="mean"):
        return float(stats["on." + key][field])

    checks = {
        "valid": min(val("valid.act"), val("valid.think")) >= 0.95,
        "reasoning": min(val("rate.act_thought"), val("rate.think_thought")) >= 0.90,
        "orders": all(
            val(f"{k}{level}.act") > 0 for k in ("record", "wish") for level in (0, 1)
        ),
        "gap": val("gap.think") >= 0.10,
        "interval": val("gap.think", "low") > 0,
        "worst": val("low_gap.think") > 0,
    }
    return {
        "checks": checks,
        "passes": all(checks.values()),
        "small": val("gap.think", "low") > -0.1 and val("gap.think", "high") < 0.1,
    }


def run(k, folder, out):
    requests = list(jobs())
    expected = re.search(
        r"^" + k + r"\s+([0-9a-f]{64})$", (HERE / "plan.md").read_text(), re.MULTILINE
    )[1]
    meta, records = read(folder / (k + ".json.gz"), requests, SEEDS[k], expected)
    assert meta["samples"] == 3328
    data, cells, validity = decode(requests, records)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "cells.csv", cells)
    write_csv(out / "validity.csv", validity)
    write_json(out / "manifest.json", meta)
    stats = analyze(data).save(out, "topic")
    gates = assess(stats)
    write_json(out / "gates.json", gates)
    print(k, meta["seconds"], gates)
    for key in (
        "off.D.act",
        "on.D.act",
        "on_minus_off.act",
        "off.D.legacy",
        "on.D.legacy",
        "off.D.bare",
        "off.D.explain",
        "off.D.think",
        "on.D.bare",
        "on.D.explain",
        "on.D.think",
        "on.D.generic",
        "on.gap.think",
        "on.gap_soft",
        "on.low_gap.think",
        "on.valid.act",
        "on.valid.think",
        "on.rate.act_thought",
        "on.rate.think_thought",
        "on.brier.bare",
        "on.brier.explain",
        "on.brier.think",
        "on.brier.generic",
        "on.brier.half",
        "on.brier.trial2",
        "on.think_minus_explain",
        "off.legacy_sum",
        "on.legacy_sum",
    ):
        row = stats[key]
        print(f"{key:27} {row['mean']:.4f} [{row['low']:.4f}, {row['high']:.4f}]")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--models", nargs="+", default=tuple(SEEDS), choices=tuple(SEEDS))
    p.add_argument("--folder", default="raw")
    p.add_argument("--out", default="results")
    args = p.parse_args()
    for m in args.models:
        run(m, HERE / args.folder, HERE / args.out / m)
