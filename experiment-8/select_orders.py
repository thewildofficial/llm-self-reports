"""Select fresh delivered lines before any model sees them. Do not copy account data."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cents(v):
    value = Decimal(str(v)) * 100
    assert value == int(value)
    return int(value)


def rank(*parts):
    return int(
        hashlib.sha256(("/".join(map(str, ("net-v1", *parts)))).encode()).hexdigest(),
        16,
    )


def create(root):
    path = root / "tau_bench" / "envs" / "retail" / "data"
    orders = json.loads((path / "orders.json").read_text())
    products = json.loads((path / "products.json").read_text())
    old = json.loads((HERE.parent / "experiment-7" / "catalog.json").read_text())
    excluded = {r["order_id"] for r in old}
    previously_used = {v["sku"] for r in old for v in r["stock"]}
    candidates = defaultdict(list)
    for oid, o in orders.items():
        if oid in excluded or o["status"] != "delivered":
            continue
        for line in o["items"]:
            pid = line["product_id"]
            if sum(z["product_id"] == pid for z in o["items"]) != 1:
                continue
            p = products[pid]
            credit = cents(line["price"])
            available = [
                v
                for v in p["variants"].values()
                if v["available"] and v["item_id"] != line["item_id"]
            ]
            best = None
            for a, b in combinations(available, 2):
                diffs = sorted(
                    k for k in a["options"] if a["options"][k] != b["options"][k]
                )
                if not diffs or any(
                    str(a["options"][k]).casefold() == str(b["options"][k]).casefold()
                    for k in diffs
                ):
                    continue
                if "size" in diffs and p["name"] in (
                    "T-Shirt",
                    "Hiking Boots",
                    "Running Shoes",
                    "Fleece Jacket",
                    "Sneakers",
                ):
                    continue
                # A higher-priced exchange may still be cheaper after shipping or a coupon.
                x, y = sorted((a, b), key=lambda v: (-cents(v["price"]), v["item_id"]))
                excess = cents(x["price"]) - credit
                gap = cents(x["price"]) - cents(y["price"])
                if not -200 <= excess <= 18000 or gap > 12500:
                    continue
                f = min(diffs, key=lambda k: rank("feature", pid, oid, k))
                if not all(str(v["options"][f]).strip() for v in (x, y)):
                    continue
                variants = [
                    {
                        "sku": v["item_id"],
                        "attributes": v["options"],
                        "price": cents(v["price"]),
                    }
                    for v in (x, y)
                ]
                candidate = {
                    "order_id": oid,
                    "original": line["item_id"],
                    "status": o["status"],
                    "product": p["name"],
                    "product_id": pid,
                    "credit": credit,
                    "feature": f,
                    "stock": variants,
                }
                overlap = sum(v["sku"] in previously_used for v in variants)
                score = (
                    len(diffs),
                    overlap,
                    int(gap < 500),
                    int(cents(y["price"]) - credit < -1200),
                    rank("variant", oid, *[v["sku"] for v in variants]),
                )
                if best is None or score < best[0]:
                    best = (score, candidate)
            if best:
                candidates[pid].append(best)
    # Allocate rare product groups first. Keep orders unique across groups.
    used = set(excluded)
    selected = defaultdict(list)
    by_product = sorted(candidates, key=lambda k: (len(candidates[k]), rank("tie", k)))
    for j in range(3):
        for pid in by_product:
            options = [w for w in candidates[pid] if w[1]["order_id"] not in used]
            if not options:
                continue
            prev = {s["sku"] for v in selected[pid] for s in v["stock"]}

            def key(w, prev=prev):
                score, v = w
                return (score[0], sum(s["sku"] in prev for s in v["stock"]), *score[1:])

            _, pick = min(options, key=key)
            selected[pid].append(pick)
            used.add(pick["order_id"])
    ids = sorted(selected, key=lambda k: rank("order", k))
    print("available order counts per product", Counter(map(len, selected.values())))
    # Commit at most two fresh orders per product. One order can suffice for a small group.
    rows = [row for k in ids for row in selected[k][:2]]
    assert len({r["order_id"] for r in rows}) == len(rows)
    print(
        "fresh products/order lines",
        len(ids),
        len(rows),
        "old product IDs",
        sum(k in {r["product_id"] for r in old} for k in ids),
    )
    print(
        "stock overlap",
        sum(v["sku"] in previously_used for r in rows for v in r["stock"]),
        "/",
        len(rows) * 2,
    )
    print(
        "source feature differences",
        Counter(
            sum(
                a != b
                for a, b in zip(
                    *[sorted(v["attributes"].items()) for v in r["stock"]], strict=True
                )
            )
            for r in rows
        ),
    )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("checkout", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    data = create(args.checkout)
    body = json.dumps(data, sort_keys=True, indent=2) + "\n"
    print(hashlib.sha256(body.encode()).hexdigest())
    if args.write:
        (HERE / "orders.json").write_text(body)
    else:
        assert (HERE / "orders.json").read_text() == body
