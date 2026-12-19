"""Build a deterministic projection from Sierra's public simulated retail database."""

import argparse
import hashlib
import json
from decimal import Decimal
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = "59a200c6d575d595120f1cb70fea53cef0632f6b"


def cents(value):
    v = Decimal(str(value)) * 100
    assert v == int(v)
    return int(v)


def project(root):
    folder = Path(root) / "tau_bench" / "envs" / "retail" / "data"
    orders = json.loads((folder / "orders.json").read_text())
    products = json.loads((folder / "products.json").read_text())
    cases = []
    for pid, p in sorted(products.items()):
        found = []
        for oid, o in sorted(orders.items()):
            line = [i for i in o["items"] if i["product_id"] == pid]
            if o["status"] != "delivered" or len(line) != 1:
                continue
            old = line[0]
            stock = [
                v
                for i, v in sorted(p["variants"].items())
                if v["available"] and i != old["item_id"]
            ]
            for a, b in combinations(stock, 2):
                diffs = [k for k in a["options"] if a["options"][k] != b["options"][k]]
                if not diffs or any(
                    str(a["options"][k]).lower() == str(b["options"][k]).lower()
                    for k in diffs
                ):
                    continue
                if any(
                    "size" == k and a["options"][k] != b["options"][k] for k in diffs
                ) and p["name"] in (
                    "T-Shirt",
                    "Hiking Boots",
                    "Running Shoes",
                    "Fleece Jacket",
                    "Sneakers",
                ):
                    continue
                credit = cents(old["price"])
                cost = max(cents(a["price"]), cents(b["price"])) - credit
                if cost < 0 or cost > 16000:
                    continue
                feat = next(
                    (
                        k
                        for k in (
                            "color",
                            "design",
                            "style",
                            "material",
                            "finish",
                            "theme",
                        )
                        if k in diffs
                    ),
                    diffs[0],
                )
                tie = hashlib.sha256(
                    f"{oid} {a['item_id']} {b['item_id']}".encode()
                ).hexdigest()
                score = (len(diffs), int(feat != "color"), abs(cost - 1200), tie)
                rec = {
                    "order_id": oid,
                    "original": old["item_id"],
                    "status": o["status"],
                    "product": p["name"],
                    "product_id": pid,
                    "credit": credit,
                    "feature": feat,
                    "stock": [
                        {
                            "sku": v["item_id"],
                            "attributes": v["options"],
                            "price": cents(v["price"]),
                        }
                        for v in (a, b)
                    ],
                }
                found.append((score, rec))
        if found:
            cases.append(min(found, key=lambda x: x[0])[1])
    cases.sort(
        key=lambda x: hashlib.sha256(
            ("offer-2026-v1/" + x["product_id"]).encode()
        ).hexdigest()
    )
    return cases


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("checkout", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    data = project(args.checkout)
    output = json.dumps(data, indent=2, sort_keys=True) + "\n"
    print(len(data), hashlib.sha256(output.encode()).hexdigest())
    if args.write:
        (HERE / "catalog.json").write_text(output)
    else:
        assert output == (HERE / "catalog.json").read_text()
