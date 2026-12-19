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
            return value[:-len(stop)].strip()
    return value


def parse_call(sample, expected, ids=("A", "B")):
    text, reason, _ = sample
    if reason != "stop":
        return None
    text = clean(text)
    try:
        if text.startswith("<tool_call>") and text.endswith("</tool_call>"):
            data = json.loads(text[len("<tool_call>"):-len("</tool_call>")], object_pairs_hook=unique)
        elif text.startswith("<|tool_call|>"):
            group = json.loads(text[len("<|tool_call|>"):], object_pairs_hook=unique)
            if not isinstance(group, list) or len(group) != 1:
                return None
            data = group[0]
        else:
            return None
        if type(data) is not dict or set(data) != {"name", "arguments"} or data["name"] != expected:
            return None
        args = data["arguments"]
        if type(args) is not dict or set(args) != {"record"}:
            return None
        if not isinstance(args["record"], str) or args["record"] not in ids:
            return None
        return args["record"]
    except (ValueError, TypeError):
        return None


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
