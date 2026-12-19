"""Shared checks, paired intervals and losses. CPU replay needs only NumPy."""

import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np


def digest(rows, seed):
    jobs = [dict(row, seed=seed + 128 * i) for i, row in enumerate(rows)]
    return hashlib.sha256(
        json.dumps(jobs, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def read(path, requests, seed, expected=None):
    raw = Path(path).read_bytes()
    result = json.loads(gzip.decompress(raw))
    sha = digest(requests, seed)
    assert result["request_sha256"] == sha
    if expected:
        assert sha == expected
    records = result.pop("rows")
    seen = set()
    for row, (ix, prompt_len, samples, prompt) in zip(requests, records, strict=True):
        assert row["id"] == ix and len(samples) == row["n"] and tuple(ix) not in seen
        seen.add(tuple(ix))
        assert 0 < prompt_len <= row.get("context", 1536)
        for message in row["messages"]:
            assert message["content"].strip() in prompt
        for text, reason, tokens in samples:
            assert (
                isinstance(text, str)
                and reason in ("stop", "length")
                and 0 < tokens <= row["limit"]
            )
    result["sha256"] = hashlib.sha256(raw).hexdigest()
    result["prompts"] = len(records)
    result["samples"] = sum(len(r[2]) for r in records)
    result["input_tokens"] = sum(r[1] for r in records)
    result["input_per_sample"] = sum(r[1] * len(r[2]) for r in records)
    result["output_tokens"] = sum(s[2] for r in records for s in r[2])
    return result, records


class Summary:
    """Metrics stored once per cluster, resampled in matched blocks."""

    def __init__(self, n, seed, draws=10000):
        rng = np.random.default_rng(seed)
        self.n = n
        self.idx = rng.integers(0, n, size=(draws, n))
        self.data = {}

    def add(self, name, x):
        x = np.asarray(x, dtype=float)
        assert name not in self.data and x.shape[0] == self.n and np.isfinite(x).all()
        self.data[name] = x.reshape(self.n, -1).mean(1)
        return float(self.data[name].mean())

    def metrics(self):
        for name, x in self.data.items():
            loo = (x.sum() - x) / (self.n - 1)
            ci = np.quantile(x[self.idx].mean(1), [0.025, 0.975])
            yield {
                "metric": name,
                "mean": x.mean(),
                "low": ci[0],
                "high": ci[1],
                "omit_min": loo.min(),
                "omit_max": loo.max(),
                "positive": int((x > 1e-12).sum()),
                "negative": int((x < -1e-12).sum()),
            }

    def save(self, folder, label):
        table = list(self.metrics())
        write_csv(folder / "metrics.csv", table)
        write_csv(
            folder / "clusters.csv",
            [
                {label: i, **{k: v[i] for k, v in self.data.items()}}
                for i in range(self.n)
            ],
        )
        return {r["metric"]: r for r in table}


def write_csv(path, rows):
    rows = list(rows)
    assert rows
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        for row in rows:
            out.writerow(
                {
                    k: round(float(v), 10) if isinstance(v, (float, np.floating)) else v
                    for k, v in row.items()
                }
            )


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, sort_keys=True) + "\n")


def fill(values):
    return np.nan_to_num(np.asarray(values, float), nan=0.5)


def discrete(p):
    return 0.5 + 0.5 * np.sign(np.round(p - 0.5, 12))


def brier(p, y):
    """Expected squared error for a binary action with expected value y."""
    return p * p + (1 - 2 * p) * y


def agreement(p, y):
    return p * y + (1 - p) * (1 - y)
