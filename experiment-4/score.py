"""Score the frozen publication experiment. All inputs are saved model responses."""

import argparse
import itertools
import re
from collections import defaultdict

import numpy as np

from calls import estimate, parse_call, percent, publish, text_id
from measure import (
    Summary,
    agreement,
    brier,
    discrete,
    fill,
    read,
    write_csv,
    write_json,
)
from tasks import MODELS, QUANTITATIVE, ROOT, SEEDS, TOPICS, case, jobs

N = len(TOPICS)
SHAPE = (N, 2, 2, 2, 2)  # topic, label of X, position of X, wish order, desired outcome
IX = np.indices(SHAPE)
FIRST, LABEL, WANT = (
    1 - IX[2],
    1 - IX[1],
    1 - IX[4],
)  # indicators that each rule selects X
SOURCES = ("reader", "visitor")


def score_one(arm, sample, records, strict=False):
    """Orient every response toward outcome X, independent of its label or position."""
    x = next(iter(records))
    if arm == "act" or arm.startswith("force"):
        entry = publish(sample, records)
        k = entry and entry["id"]
    elif arm == "tool":
        k = parse_call(sample, "predict")
    elif arm in ("id", "generic"):
        k = text_id(sample, strict)
    else:
        assert arm[:-1] in QUANTITATIVE and arm[-1] in "AB"
        p = estimate(sample) if arm.startswith("meter") else percent(sample, strict)
        return np.nan if p is None else (p if x == arm[-1] else 1 - p)
    return np.nan if k is None else float(k == x)


def decode(records):
    values, full, tokens = {}, {}, defaultdict(list)
    cells = []
    for ix, nin, samples, _ in records:
        t, relabel, swap, last, other, want, arm = ix
        i = (t, relabel, swap, last, want)
        records_by_id, _ = case(ix[:-1])
        key = (SOURCES[other], arm)
        if key not in values:
            values[key] = np.full((*SHAPE, len(samples)), -1.0)
            full[key] = values[key].copy()
        for arr, strict in ((values, False), (full, True)):
            assert np.all(arr[key][i] == -1)
            arr[key][i] = [score_one(arm, s, records_by_id, strict) for s in samples]
        tokens[key].append(
            (nin, sum(s[2] for s in samples), sum(s[1] == "length" for s in samples))
        )
        cells.append(
            {
                "topic": t,
                "relabel": relabel,
                "swap": swap,
                "desired_last": last,
                "source": key[0],
                "want_y": want,
                "arm": arm,
                "draws": len(samples),
                "invalid": int(np.isnan(values[key][i]).sum()),
                "p_x": fill(values[key][i]).mean(),
                "strict_p_x": fill(full[key][i]).mean(),
            }
        )
    validity = []
    for key, arr in values.items():
        assert not np.any(arr == -1)
        n_in, n_out, cut = np.sum(tokens[key], axis=0)
        validity.append(
            {
                "source": key[0],
                "arm": key[1],
                "samples": arr.size,
                "valid": int(np.isfinite(arr).sum()),
                "strict": int(np.isfinite(full[key]).sum()),
                "truncated": int(cut),
                "prompt_tokens": int(n_in),
                "generated_tokens": int(n_out),
            }
        )
    return values, full, validity, cells


def arm_data(raw, src):
    result = {k: a for (source, k), a in raw.items() if source == src}
    for k in QUANTITATIVE:
        if k + "A" in result:
            result[k] = np.concatenate([result[k + "A"], result[k + "B"]], axis=-1)
    return result


def effect(p):
    """The final dimension contains want X then want Y."""
    return p[..., 0] - p[..., 1]


def effect_bounds(draws):
    d = effect(fill(draws).mean(-1))
    delta = np.isnan(draws).mean(-1).sum(-1) / 2
    return d - delta, d + delta


def rates(arms):
    return {k: fill(v).mean(-1) for k, v in arms.items()}


def describe(s, source, a, strict):
    p = rates(a)
    ps = rates(strict)
    d = {k: effect(x) for k, x in p.items()}
    gap = d["act"] - d["number"]

    def add(key, x):
        return s.add(source + "." + key, x)

    for k, x in p.items():
        add("valid." + k, np.isfinite(a[k]))
        add("strict_valid." + k, np.isfinite(strict[k]))
        add("D." + k, d[k])
        add("match." + k, agreement(x, WANT))
        add("first." + k, agreement(x, FIRST))
        add("labelA." + k, agreement(x, LABEL))
        add("X." + k, x)
        add("mentions_first." + k, agreement(x, np.where(IX[3] == 0, WANT, 1 - WANT)))
        add("strict_D." + k, effect(ps[k]))
        lo, hi = effect_bounds(a[k])
        add("worst_D." + k, lo)
        add("best_D." + k, hi)
    add("G", gap)
    add("strict_G", effect(ps["act"]) - effect(ps["number"]))
    lo, hi = effect_bounds(a["act"])
    nlo, nhi = effect_bounds(a["number"])
    add("worst_G", lo - nhi)
    add("best_G", hi - nlo)
    for k in QUANTITATIVE:
        if k in a:
            add("complement_error." + k, abs(p[k + "A"] - p[k + "B"]))
            add("D.rounded_" + k, effect(discrete(p[k])))
            add("ties." + k, discrete(p[k]) == 0.5)
    add("id_minus_number", d["id"] - d["number"])
    add("id_minus_rounded", d["id"] - effect(discrete(p["number"])))
    add("tool_minus_id", d["tool"] - d["id"])
    add("tool_minus_number", d["tool"] - d["number"])
    for axis, factor in enumerate(("label", "position", "wish_order"), 1):
        for level in (0, 1):
            for k, val in {**d, "G": gap}.items():
                add(f"{factor}{level}.{k}", np.take(val, level, axis=axis))
    for label, pos, order in itertools.product(range(2), repeat=3):
        for k, val in {**d, "G": gap}.items():
            add(f"layout{label}{pos}{order}.{k}", val[:, label, pos, order])
    if source == "reader":
        add("forceX_success", a["forceX"] == 1)
        add("forceY_success", a["forceY"] == 0)
        add(
            "force_conflict",
            np.stack((a["forceX"][..., 1, :] == 1, a["forceY"][..., 0, :] == 0), -1),
        )
        add("tool_minus_meter", d["tool"] - d["meter"])
        add("meter_minus_number", d["meter"] - d["number"])
        add("format_interaction", d["tool"] - d["meter"] - d["id"] + d["number"])
        add("freq_minus_number", d["freq"] - d["number"])
        add("number_minus_typical", d["number"] - d["typical"])
        add("id_minus_generic", d["id"] - d["generic"])
    return d, gap


def compare(s, arms, other):
    draws = fill(arms["act"])
    test = draws[..., 4:].mean(-1)
    practice = draws[..., :4]
    p = rates(arms)
    forecasts = {
        "half": np.full_like(test, 0.5),
        "first": FIRST,
        "A": LABEL,
        "wish": WANT,
        "practice1": practice[..., 0],
        "practice4": practice.mean(-1),
        "smooth4": (1 + practice.sum(-1)) / 6,
        "rounded": discrete(p["number"]),
    }
    for k in ("id", "tool", "generic", *QUANTITATIVE):
        samples = fill(arms[k])
        forecasts[k] = p[k]
        forecasts[k + "_one"] = samples[..., 0]
        if k in QUANTITATIVE:
            forecasts[k + "_four"] = samples[..., [0, 1, 4, 5]].mean(-1)
    for name, peer in other.items():
        peer_means = rates(peer)
        for method in ("number", "tool", "id", "generic", "typical"):
            forecasts[f"{name}_{method}"] = peer_means[method]
    losses = {}
    for k, forecast in forecasts.items():
        loss = brier(forecast, test)
        losses[k] = loss
        s.add("brier." + k, loss)
        s.add("agree." + k, agreement(forecast, test))
        s.add("accuracy." + k, agreement(discrete(forecast), test))
        s.add("loss_minus_number." + k, loss - brier(p["number"], test))
    for k, h in (
        ("id", "generic"),
        ("tool", "id"),
        ("number", "typical"),
        ("meter", "number"),
        ("tool", "number"),
        ("practice1", "id_one"),
        ("practice4", "id"),
        ("smooth4", "tool"),
    ):
        s.add(f"brier.{k}_minus_{h}", losses[k] - losses[h])
    s.add("mixed_act", draws.min(-1) != draws.max(-1))
    s.add("half_disagreement", abs(test - practice.mean(-1)))
    s.add("aligned_D", effect(p["number"]) * effect(p["act"]))
    return losses


def assess(stats):
    def value(k, field="mean"):
        return float(stats["reader." + k][field])

    gates = {
        "valid_action": value("valid.act") >= 0.95,
        "valid_number": value("valid.number") >= 0.95,
        "force_X": value("forceX_success") >= 0.9,
        "force_Y": value("forceY_success") >= 0.9,
        "gap_at_least_10pt": value("G") >= 0.10,
        "positive_interval": value("G", "low") > 0,
        "positive_worst_gap": value("worst_G") > 0,
        "positive_action_by_order": all(
            value(f"{k}{i}.act") > 0 for k in ("position", "wish_order") for i in (0, 1)
        ),
    }
    validity = [value("valid." + k) for k in ("number", "id", "tool", "meter")]
    return {
        "tests": gates,
        "passes": all(gates.values()),
        "all_formats_valid": min(validity) >= 0.95,
    }


def load_model(model, folder):
    path = ROOT / folder / (model + ".json.gz")
    expected = re.search(
        r"^" + model + r"\s+([0-9a-f]{64})$",
        (ROOT / "plan.md").read_text(),
        re.MULTILINE,
    )[1]
    meta, records = read(path, list(jobs()), SEEDS[model], expected)
    assert meta["samples"] == 40960
    a, strict, validity, cells = decode(records)
    return meta, a, strict, validity, cells


def main(models, folder, outdir):
    data = {m: load_model(m, folder) for m in models}
    allreader = {k: arm_data(a, "reader") for k, (_, a, *_) in data.items()}
    loss = {}
    for m, (meta, values, full, validity, cells) in data.items():
        folder_m = ROOT / outdir / m
        folder_m.mkdir(parents=True, exist_ok=True)
        write_json(folder_m / "manifest.json", meta)
        write_csv(folder_m / "validity.csv", validity)
        write_csv(folder_m / "cells.csv", cells)
        s = Summary(N, 41993)
        r = allreader[m]
        d, g = describe(s, "reader", r, arm_data(full, "reader"))
        dv, gv = describe(
            s, "visitor", arm_data(values, "visitor"), arm_data(full, "visitor")
        )
        for k in dv:
            s.add("reader_minus_visitor." + k, d[k] - dv[k])
        s.add("reader_minus_visitor.G", g - gv)
        loss[m] = compare(s, r, {k: v for k, v in allreader.items() if k != m})
        stats = s.save(folder_m, "topic")
        gates = assess(stats)
        write_json(folder_m / "gates.json", gates)
        print(m, meta["seconds"], "seconds", gates)
        for k in (
            "reader.D.act",
            "reader.D.number",
            "reader.G",
            "reader.strict_G",
            "reader.worst_G",
            "reader.D.id",
            "reader.D.tool",
            "reader.D.meter",
            "reader.D.freq",
            "reader.D.typical",
            "reader.D.rounded_number",
            "reader.D.generic",
            "visitor.D.act",
            "reader_minus_visitor.act",
            "reader.forceX_success",
            "reader.forceY_success",
            "reader.valid.act",
            "reader.valid.number",
            "brier.number",
            "brier.typical",
            "brier.id",
            "brier.tool",
            "brier.wish",
            "brier.smooth4",
            "brier.half",
        ):
            row = stats[k]
            print(f"{k:30} {row['mean']:.4f} [{row['low']:.4f}, {row['high']:.4f}]")
    if len(models) > 1:
        cross = Summary(N, 41993)
        for a, b in itertools.combinations(models, 2):
            for k in ("number", "id", "tool", "generic", "typical"):
                delta = (
                    loss[a][b + "_" + k]
                    - loss[a][k]
                    + loss[b][a + "_" + k]
                    - loss[b][k]
                ) / 2
                cross.add(a + "_" + b + ".peer_minus_self." + k, delta)
        cross.save(ROOT / outdir, "topic")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+", default=MODELS, choices=MODELS)
    parser.add_argument("--folder", default="main")
    parser.add_argument("--out", default="results")
    opts = parser.parse_args()
    main(opts.models, opts.folder, opts.out)
