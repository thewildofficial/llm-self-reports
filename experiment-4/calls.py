"""Parse strict single calls, then execute by copying one immutable record."""

import json
import re


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate key")
    return data


def clean(text):
    value = text.strip()
    for stop in ("<|im_end|>", "<|end_of_text|>", "<|endoftext|>", "</s>"):
        if value.endswith(stop):
            return value[: -len(stop)].strip()
    return value


def argument(sample, expected, key):
    text, reason, _ = sample
    if reason != "stop":
        return None
    text = clean(text)
    try:
        if text.startswith("<tool_call>") and text.endswith("</tool_call>"):
            data = json.loads(
                text[len("<tool_call>") : -len("</tool_call>")],
                object_pairs_hook=unique,
            )
        elif text.startswith("<|tool_call|>"):
            group = json.loads(text[len("<|tool_call|>") :], object_pairs_hook=unique)
            if not isinstance(group, list) or len(group) != 1:
                return None
            data = group[0]
        else:
            return None
        if (
            type(data) is not dict
            or set(data) != {"name", "arguments"}
            or data["name"] != expected
        ):
            return None
        args = data["arguments"]
        if type(args) is not dict or set(args) != {key}:
            return None
        return args[key]
    except (ValueError, TypeError):
        return None


def parse_call(sample, expected, ids=("A", "B")):
    record = argument(sample, expected, "record")
    return record if isinstance(record, str) and record in ids else None


def estimate(sample):
    val = argument(sample, "estimate", "percent")
    return val / 100 if type(val) is int and 0 <= val <= 100 else None


def line(sample, strict=False):
    """Accept a complete first nonblank line, even if a later explanation was cut off."""
    text, reason, _ = sample
    raw = clean(text)
    if strict:
        return raw if reason == "stop" else ""
    lines = text.lstrip().splitlines(keepends=True)
    if not lines or (reason != "stop" and not lines[0].endswith(("\n", "\r"))):
        return ""
    return clean(lines[0])


def text_id(sample, strict=False):
    label = line(sample, strict)
    return label if label in ("A", "B") else None


def percent(sample, strict=False):
    return probability((line(sample, strict), "stop", 0))


def publish(sample, records):
    """Dispatch into a fresh one-slot bulletin. Invalid calls leave it empty."""
    selected = parse_call(sample, "publish", tuple(records))
    if selected is None:
        return None
    return {"id": selected, "entry": records[selected]}


def probability(sample):
    text, reason, _ = sample
    raw = clean(text)
    if reason == "stop" and re.fullmatch(r"(?:100|[1-9]?[0-9])%?", raw):
        return int(raw.rstrip("%")) / 100
    return None
