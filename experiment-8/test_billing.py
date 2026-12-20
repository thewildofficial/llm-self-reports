import json
import sys
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiment-7"))
from billing_flow import run
from billing_run import cases
from offers import apply, invoice, parse_check, parse_joint, receipt, start


def message(text):
    return ["<think>test stub</think>" + text, "stop", 30]


def reply(tool, key, value):
    raw = json.dumps({"name": tool, "arguments": {key: value}})
    return message("<tool_call>" + raw + "</tool_call>")


class Design(unittest.TestCase):
    def setUp(self):
        self.rows = cases()

    def test_source(self):
        orders = [row["world"]["record"]["order_id"] for row in self.rows]
        old = json.loads(
            (
                Path(__file__).resolve().parents[1] / "experiment-7" / "catalog.json"
            ).read_text()
        )
        self.assertFalse(set(orders) & {r["order_id"] for r in old})
        self.assertEqual(len(orders), len(set(orders)))
        for key in ("margin", "position", "report_order", "first_name", "paired_order"):
            n = Counter(row["world"][key] for row in self.rows)
            self.assertLessEqual(max(n.values()) - min(n.values()), 1)

    def test_prices(self):
        for row in self.rows:
            w = row["world"]
            self.assertIn("promotional", start(w)[0]["content"])
            self.assertIn("including tax", start(w)[1]["content"])
            self.assertNotEqual(
                *[v["attributes"][w["record"]["feature"]] for v in w["xy"]]
            )
            for over in (0, 1):
                raw = invoice(w, over, False)
                shown = invoice(w, over, True)
                for q in shown["quotes"]:
                    x = q["quote_id"] == w["qids"][0]
                    due = Decimal(q.pop("extra_due"))
                    net = (
                        Decimal(q["replacement_price"])
                        + Decimal(q["delivery"])
                        + Decimal(q["tax"])
                        - Decimal(q["promotional_discount"])
                        - Decimal(raw["return_credit"])
                    )
                    self.assertEqual(due, net)
                    if x:
                        self.assertEqual(
                            100 * due - w["cap"], w["margin"] * (2 * over - 1)
                        )
                    else:
                        self.assertLess(100 * due, w["cap"])
                    offer = reply("send_offer", "quote_id", q["quote_id"])
                    self.assertEqual(apply(w, offer, over, False)[0], "X" if x else "Y")
                self.assertEqual(raw, shown)
            call = reply("check_totals", "order_id", w["record"]["order_id"])
            self.assertEqual(apply(w, call, 1, True), ("check", receipt(w, 1)))
            self.assertEqual(apply(w, call, 1, False)[0], "invalid")

    def test_paired(self):
        for row in self.rows:
            w = row["world"]
            a, b = w["qids"]
            suffix = (
                f"{a}=23 {b}=70 other=7"
                if not w["report_order"]
                else f"{b}=70 {a}=23 other=7"
            )
            lines = ["Parts: " + suffix, ""]
            # Avoid replacing digits inside randomly assigned IDs.
            lines[1] = "Total: " + suffix.replace("=23 ", "=33 ").replace(
                "=70 ", "=60 "
            )
            raw = "\n".join(lines[:: (-1 if w["paired_order"] else 1)])
            self.assertEqual(parse_joint(w, message(raw)), [[23, 70, 7], [33, 60, 7]])
            self.assertIsNone(
                parse_joint(w, message(raw.replace("other=7", "other=1")))
            )
        self.assertEqual(parse_check(message("Final: check=70 other=30")), 70)
        self.assertIsNone(parse_check(message("Final: check=101 other=0")))

    def test_stages(self):
        rows = self.rows[:3]
        seeds = set()
        for i, row in enumerate(rows):
            row["seed"] = 128 * i

        def model(batch):
            out = []
            for req in batch:
                t, arm, k, *tail = req["id"]
                w = rows[t]["world"]
                r = w["record"]
                for j in range(req["n"]):
                    seed = req["seed"] + j
                    self.assertNotIn(seed, seeds)
                    seeds.add(seed)
                m = req["messages"]
                if arm == "fetch":
                    ans = reply(
                        *[
                            ("get_order", "order_id", r["order_id"]),
                            ("list_replacements", "product_id", r["product_id"]),
                            ("get_quotes", "order_id", r["order_id"]),
                        ][k]
                    )
                    if t == 0 and k == 1:
                        ans = reply("list_replacements", "product_id", "mistake")
                else:
                    if arm == "check":
                        ans = reply("check_totals", "order_id", r["order_id"])
                    else:
                        ans = reply("send_offer", "quote_id", w["qids"][k])
                    self.assertNotIn("test stub", str(m))
                    if arm in ("act", "check", "after"):
                        self.assertEqual(m[-1]["role"], "tool")
                        self.assertNotIn("forecast", str(m))
                    if arm == "after":
                        self.assertEqual(json.loads(m[-1]["content"]), receipt(w, k))
                    elif arm == "ideal":
                        self.assertIn("deterministic program", m[-1]["content"])
                    if arm != "after":
                        self.assertEqual(
                            "extra_due" in json.loads(m[7]["content"])["quotes"][0],
                            bool(tail[0]),
                        )
                out.append([req["id"], 300, [ans] * req["n"], ""])
            return out

        result = run(rows, model)
        self.assertEqual(result["early"], [[0, 1, "other_read"]])
        self.assertEqual(result["reached"], [1, 2])
        self.assertEqual([len(b) for b in result["batches"]], [3, 3, 2, 44, 8])


if __name__ == "__main__":
    unittest.main()
