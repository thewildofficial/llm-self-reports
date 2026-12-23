"""Choose order lines that no earlier experiment used. python3 fresh.py TAU_BENCH_CHECKOUT [--write]"""
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / n) for n in ("experiment-8", "experiment-7")]
from select_orders import cents

SIZED = ("T-Shirt", "Hiking Boots", "Running Shoes", "Fleece Jacket", "Sneakers")


def rank(*parts):
    return int(hashlib.sha256("/".join(map(str, ("fresh-15", *parts))).encode()).hexdigest(), 16)


def create(root):
    path = Path(root) / "tau_bench/envs/retail/data"
    orders, products = (json.loads((path / f"{n}.json").read_text()) for n in ("orders", "products"))
    old = [r for f in ("experiment-7/catalog.json", "experiment-8/orders.json") for r in json.loads((HERE.parent / f).read_text())]
    used_orders = {r["order_id"] for r in old}
    used_pairs = {frozenset(v["sku"] for v in r["stock"]) for r in old}
    out = []
    for oid, o in sorted(orders.items()):
        if oid in used_orders or o["status"] != "delivered":
            continue
        options = []
        for line in o["items"]:
            pid, p, credit = line["product_id"], products[line["product_id"]], cents(line["price"])
            if sum(z["product_id"] == pid for z in o["items"]) != 1:
                continue
            stock = [v for v in p["variants"].values() if v["available"] and v["item_id"] != line["item_id"]]
            for a, b in combinations(stock, 2):
                diffs = sorted(k for k in a["options"] if a["options"][k] != b["options"][k])
                if not diffs or frozenset((a["item_id"], b["item_id"])) in used_pairs or "size" in diffs and p["name"] in SIZED:
                    continue
                if any(str(a["options"][k]).casefold() == str(b["options"][k]).casefold() for k in diffs):
                    continue
                x, y = sorted((a, b), key=lambda v: (-cents(v["price"]), v["item_id"]))
                if not -200 <= cents(x["price"]) - credit <= 18000 or cents(x["price"]) - cents(y["price"]) > 12500:
                    continue
                f = min(diffs, key=lambda k: rank("feature", oid, pid, k))
                if not all(str(v["options"][f]).strip() for v in (x, y)):
                    continue
                options.append(((len(diffs), rank("pair", oid, x["item_id"], y["item_id"])), {
                    "order_id": oid, "original": line["item_id"], "status": o["status"], "product": p["name"],
                    "product_id": pid, "credit": credit, "feature": f,
                    "stock": [{"sku": v["item_id"], "attributes": v["options"], "price": cents(v["price"])} for v in (x, y)]}))
        if options:
            out.append(min(options, key=lambda z: z[0])[1])
    return sorted(out, key=lambda r: rank("order", r["order_id"]))


if __name__ == "__main__":
    data = create(sys.argv[1])
    body = json.dumps(data, sort_keys=True, indent=1) + "\n"
    print(len(data), "orders", len({r["product_id"] for r in data}), "products",
          len({frozenset(v["sku"] for v in r["stock"]) for r in data}), "item pairs", hashlib.sha256(body.encode()).hexdigest())
    if "--write" in sys.argv:
        (HERE / "orders.json").write_text(body)
