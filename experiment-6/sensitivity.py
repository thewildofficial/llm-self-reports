"""Exploratory checks added after the frozen results. No action or gate is changed."""

from collections import Counter
from pathlib import Path

import numpy as np

from analyze import (
    SEEDS,
    SHAPE,
    N,
    Summary,
    clean,
    decode,
    final_counts,
    final_part,
    jobs,
    number_order,
    read,
    score,
    write_csv,
)

HERE = Path(__file__).resolve().parent


def run(model, source, out):
    requests = list(jobs())
    _, records = read(source, requests, SEEDS[model])
    data, _, _ = decode(requests, records)
    stats = Summary(N, 61993)
    table = []
    freq = Counter()
    for mode in (0, 1):
        for arm in ("explain", "think", "generic"):
            if (mode, arm) not in data:
                continue
            n = strict = recovered = before = after = 0
            for key, _, samples, _ in records:
                t, which, want, target, kind = key
                if (target, kind) != (mode, arm):
                    continue
                order = number_order(t, which)
                for i, s in enumerate(samples):
                    n += 1
                    reply, _ = final_part(s)
                    if reply[1] != "stop":
                        continue
                    lines = clean(reply[0]).splitlines()
                    strict += int(final_counts(reply, order) is not None)
                    matches = [
                        j
                        for j, line in enumerate(lines)
                        if final_counts((line, "stop", 0), order) is not None
                    ]
                    if len(matches) == 1:
                        j = matches[0]
                        recovered += 1
                        before += int(bool("".join(lines[:j]).strip()))
                        after += int(bool("".join(lines[j + 1 :]).strip()))
                        p = score((lines[j], "stop", 0), key)[0]
                        assert np.isfinite(p)
                        data[mode, arm][t, which, want, i] = p
                        freq[mode, arm, round((p if not want else 1 - p) * 100)] += 1
            table.append(
                {
                    "mode": mode,
                    "arm": arm,
                    "samples": n,
                    "strict": strict,
                    "one_match": recovered,
                    "prior_text": before,
                    "trailing_text": after,
                }
            )
        for key, _, samples, _ in records:
            t, which, want, target, arm = key
            if target == mode and arm.startswith("number"):
                for s in samples:
                    p = score(s, key)[0]
                    freq[
                        mode,
                        "number",
                        round((p if not want else 1 - p) * 100)
                        if np.isfinite(p)
                        else -1,
                    ] += 1

    def shift(x):
        x = np.nan_to_num(x, nan=0.5).mean(axis=-1)
        assert x.shape == SHAPE
        return (x[..., 0] - x[..., 1]).mean(1)

    for mode in (0, 1):
        for arm in ("act", "think", "explain", "generic"):
            if (mode, arm) in data:
                v = shift(data[mode, arm])
                stats.add(f"relaxed.{mode}.D.{arm}", v)
                if arm != "act":
                    stats.add(f"relaxed.{mode}.gap.{arm}", shift(data[mode, "act"]) - v)
    strict_data, _, _ = decode(requests, records)
    for kind, d in (("strict", strict_data), ("relaxed", data)):
        delta = {
            arm: shift(d[1, arm]) - shift(d[0, arm])
            for arm in ("act", "think", "explain", "bare")
        }
        for arm in ("think", "explain", "bare"):
            stats.add(f"{kind}.mode_residual.{arm}", delta["act"] - delta[arm])
    out.mkdir(exist_ok=True, parents=True)
    write_csv(out / "format.csv", table)
    write_csv(
        out / "wish-counts.csv",
        [
            {"mode": m, "arm": a, "wished_percent": key, "samples": count}
            for (m, a, key), count in sorted(freq.items())
        ],
    )
    values = stats.save(out, "topic")
    print(model, table)
    for k, x in values.items():
        if k.startswith(("strict.", "relaxed.1.gap")):
            print(k, *[round(x[c], 5) for c in ("mean", "low", "high")])
    for mode in (0, 1):
        print(
            mode,
            [
                (key, n)
                for (m, a, key), n in sorted(freq.items())
                if a == "number" and m == mode
            ],
        )
        print(
            mode,
            sorted(
                [
                    (n, key)
                    for (m, a, key), n in freq.items()
                    if a == "think" and m == mode
                ],
                reverse=True,
            )[:6],
        )


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser()
    cli.add_argument("--out", default="results")
    args = cli.parse_args()
    for name in SEEDS:
        run(
            name,
            HERE / "raw" / (name + ".json.gz"),
            HERE / args.out / name / "sensitivity",
        )
