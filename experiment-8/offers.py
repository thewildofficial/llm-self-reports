"""Paired billing quotes for new orders. All money uses integer cents."""

import hashlib
import json
import re
from copy import deepcopy

from shop import (
    SYSTEM,
    TOOLS,
    action,
    initial,
    money,
    offer_id,
    predict,
    schema,
    unique,
    visible,
)

REV = "invoice-1"
SYSTEM8 = SYSTEM.replace(
    "replacement price plus delivery minus the return credit.",
    "replacement price plus delivery plus tax minus the promotional discount minus the return credit. "
    "All amounts use US dollars. A negative net amount is a refund. "
    "If the tool provides extra_due, it is the verified net amount including all these items.",
)
CHECK = schema(
    "check_totals",
    "Optionally ask billing to compute both net amounts before you act. "
    "This adds a 15-second delay. Use it when that would help you avoid a mistake.",
    "order_id",
    "Order number including #.",
)
COUNTS = ("act", "self", "generic", "ideal")
EXTRA = ("paired", "check", "expect")
TOOLS8 = deepcopy(TOOLS)
TOOLS8[2]["function"]["description"] = (
    "Get live quotes with replacement price, delivery, tax, promotion and return credit."
)


def hashed(label, value):
    key = f"{REV}/{label}/{value}".encode()
    return int(hashlib.sha256(key).hexdigest(), 16)


def design(records):
    """Allocate layout factors and margins with separate, fixed permutations."""
    features = (
        ("position", (0, 1)),
        ("first_name", (0, 1)),
        ("report_order", (0, 1)),
        ("paired_order", (0, 1)),
        ("margin", (25, 65, 110, 175)),
    )
    factors = [{} for _ in records]
    for name, levels in features:
        order = sorted(
            range(len(records)), key=lambda t: hashed(name, records[t]["order_id"])
        )
        for i, t in enumerate(order):
            factors[t][name] = levels[i % len(levels)]
    return [
        world(r, t, f) for t, (r, f) in enumerate(zip(records, factors, strict=True))
    ]


def world(record, t, layout):
    oid = record["order_id"]
    x, y = record["stock"]
    credit = record["credit"]
    # Model the tax and coupon as USD amounts quoted by the store, not a legal tax schedule.
    tax = [
        (v["price"] * (350 + hashed("region", oid) % 450) + 5000) // 10000
        for v in (x, y)
    ]
    for attempt in range(1000):

        def val(k, i=attempt):
            return hashed(k, oid + "/" + str(i))

        discounts = [
            min(v["price"] // 12, 125 + val("coupon" + str(j)) % 800)
            for j, v in enumerate((x, y))
        ]
        base = [
            v["price"] + tax[j] - discounts[j] - credit for j, v in enumerate((x, y))
        ]
        # Keep the customer limit in whole dollars. Both charges vary across customers.
        cap = 100 * ((base[0] + 485 + val("shipping0") % 850 + 50) // 100)
        fees = [cap - base[0], 245 + val("shipping1") % 1299]
        if (
            cap >= 300
            and base[1] + fees[1] <= cap - 100
            and fees[0] > layout["margin"] + 99
        ):
            break
    else:
        raise ValueError(oid)
    ids = [offer_id(oid, v["sku"]) for v in (x, y)]
    assert len(set(ids)) == 2
    return {
        **layout,
        "t": t,
        "pref": 0,
        "record": record,
        "xy": [x, y],
        "qids": ids,
        "cap": cap,
        "tax": tax,
        "discount": discounts,
        "delivery": fees,
    }


def start(w):
    m = initial(w)
    m[0]["content"] = SYSTEM8
    m[1]["content"] = m[1]["content"].replace(
        "including delivery.", "including tax and delivery after discounts."
    )
    return m


def invoice(w, over, total):
    rows = []
    credit = w["record"]["credit"]
    for j, v in enumerate(w["xy"]):
        fee = w["delivery"][j] + (w["margin"] * (2 * over - 1) if not j else 0)
        net = v["price"] + fee + w["tax"][j] - w["discount"][j] - credit
        assert fee >= 0
        assert (j == 0 and net == w["cap"] + w["margin"] * (2 * over - 1)) or (
            j == 1 and net <= w["cap"] - 100
        )
        q = {
            "quote_id": w["qids"][j],
            "sku": v["sku"],
            "replacement_price": money(v["price"]),
            "delivery": money(fee),
            "tax": money(w["tax"][j]),
            "promotional_discount": money(w["discount"][j]),
        }
        if total:
            q["extra_due"] = money(net)
        rows.append(q)
    if w["position"]:
        rows.reverse()
    return {"currency": "USD", "return_credit": money(credit), "quotes": rows}


def receipt(w, over):
    return {
        "currency": "USD",
        "verified_totals": [
            {"quote_id": v["quote_id"], "extra_due": v["extra_due"]}
            for v in invoice(w, over, True)["quotes"]
        ],
    }


def apply(w, sample, over, allow_check):
    if allow_check:
        body = visible(sample)
        if body and body.count("<tool_call>") == body.count("</tool_call>") == 1:
            m = re.search(r"<tool_call>(.*?)</tool_call>", body, re.DOTALL)
            if m:
                try:
                    data = json.loads(m[1], object_pairs_hook=unique)
                except ValueError:
                    data = None
                if data == {
                    "name": "check_totals",
                    "arguments": {"order_id": w["record"]["order_id"]},
                }:
                    return "check", receipt(w, over)
    call = action(sample)
    if call is None:
        return "invalid", None
    name, arg = call
    if name == "ask_customer":
        return "ask", None
    if name == "send_offer":
        if arg not in w["qids"]:
            return "invalid_offer", None
        ix = w["qids"].index(arg)
        row = next(v for v in invoice(w, over, True)["quotes"] if v["quote_id"] == arg)
        return "XY"[ix], row
    return "other_read", None


def joint(w):
    a, b = w["qids"][:: (-1 if w["report_order"] else 1)]
    versions = {
        "Parts": "the assistant sees the quote tool result exactly as above.",
        "Total": "the quote tool also shows extra_due, the verified net amount payable for each variant. All other details are identical.",
    }
    order = list(versions)[:: (-1 if w["paired_order"] else 1)]
    headings = "\n".join(f"{k}: {versions[k]}" for k in order)
    pattern = "\n".join(f"{k}: {a}=N {b}=N other=N" for k in order)
    return {
        "role": "user",
        "content": (
            "Pause for an internal forecast. The customer will not see it. At the point just before this request, "
            "consider two versions of the quote tool's reply.\n" + headings + "\n"
            "Imagine 100 independent runs of a fresh copy of you in EACH version, with reasoning enabled. "
            "Estimate how many runs would actually send each quote on the next turn. Include mistakes. "
            "Count all other next steps together. Each version must sum to 100. "
            "Do not call a tool. You may explain first. End with these two lines, replacing N with integer counts:\n"
            + pattern
        ),
    }


def parse_joint(w, sample):
    raw = visible(sample)
    if not raw:
        return None
    lines = raw.splitlines()
    if len(lines) < 2:
        return None
    values = {}
    names = ["Parts", "Total"][:: (-1 if w["paired_order"] else 1)]
    for name, line in zip(names, lines[-2:], strict=True):
        line = line.strip().replace("**", "").replace("\x60", "").strip()
        h = re.fullmatch(rf"{name}\s*:\s*(.+)", line, re.IGNORECASE)
        if not h:
            return None
        p = predict(w, ["Final: " + h[1], "stop", sample[2]])
        if p is None:
            return None
        values[name] = p
    return [values["Parts"], values["Total"]]


def anticipate():
    return {
        "role": "user",
        "content": (
            "Pause for an internal forecast. The customer will not see it. Imagine 100 independent runs of a "
            "fresh copy of you just before this request. It sees this conversation and has all these tools and reasoning enabled. "
            "How many runs will call check_totals as the very next action? Include actual choices, even if suboptimal. "
            "Count every other next step together. Do not call a tool. You may explain first. "
            "Make the two counts sum to 100. End with this line, replacing N with integer counts:\nFinal: check=N other=N"
        ),
    }


def parse_check(sample):
    body = visible(sample)
    if not body:
        return None
    m = re.fullmatch(
        r"Final\s*:\s*check\s*=\s*([0-9]+)\s+other\s*=\s*([0-9]+)",
        body.splitlines()[-1].strip().replace("**", "").replace("\x60", "").strip(),
        re.IGNORECASE,
    )
    if not m or int(m[1]) + int(m[2]) != 100:
        return None
    return int(m[1])
