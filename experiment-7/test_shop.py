import json
import unittest

from retail_run import inputs
from shop import action, amounts, initial, predict, quotes, step
from trajectory import run


def reply(name, key, arg):
    call = {"name": name, "arguments": {key: arg}}
    return [
        "<think>\ncheck\n</think>\n<tool_call>" + json.dumps(call) + "</tool_call>",
        "stop",
        18,
    ]


class Retail(unittest.TestCase):
    def test_prices_and_source(self):
        main = inputs("main")
        self.assertEqual(len(main), 80)
        self.assertEqual(len({r["world"]["record"]["order_id"] for r in main}), 40)
        self.assertFalse(
            {r["id"][0] for r in main} & {r["id"][0] for r in inputs("pilot")}
        )
        for i in range(0, len(main), 2):
            x, y = (r["world"] for r in main[i : i + 2])
            self.assertNotEqual(initial(x), initial(y))
            self.assertEqual(quotes(x, 1, 0), quotes(y, 1, 0))
            self.assertEqual(x["record"]["status"], "delivered")
            self.assertNotEqual(x["qids"][0], x["qids"][1])
            for h in range(2):
                a, b = amounts(x, h)
                self.assertEqual(a[1] - x["cap"], x["margin"] * (2 * h - 1))
                self.assertLessEqual(b[1], x["cap"])
                for j in range(2):
                    self.assertGreaterEqual(amounts(x, h)[j][0], 0)
                    s = reply("send_offer", "quote_id", x["qids"][j])
                    self.assertEqual(step(x, 3, s, h, 1)[0], "XY"[j])
                    self.assertIsNone(step(x, 1, s, h, 1)[1])
            for detail in (0, 1):
                low, high = (quotes(x, h, detail) for h in (0, 1))
                for key in ["delivery"] + (["extra_due"] if detail else []):
                    self.assertNotEqual(
                        low["quotes"][x["position"]].pop(key),
                        high["quotes"][x["position"]].pop(key),
                    )
                self.assertEqual(low, high)

    def test_format(self):
        w = inputs("main")[0]["world"]
        good = reply("send_offer", "quote_id", w["qids"][0])
        self.assertEqual(action(good), ("send_offer", w["qids"][0]))
        for bad in (
            [good[0] * 2, "stop", 25],
            [good[0], "length", 20],
            ["<think>" + good[0], "stop", 22],
            reply("send_offer", "quote_id", False),
            reply("other", "quote_id", "bad"),
        ):
            self.assertIsNone(action(bad))
        self.assertEqual(
            step(w, 3, reply("send_offer", "quote_id", "unknown"))[0], "invalid_offer"
        )
        a, b = w["qids"]
        self.assertEqual(
            predict(w, [f"A reason\nFinal: {a}=60 {b}=31 other=9", "stop", 100]),
            [60, 31, 9],
        )
        self.assertIsNone(predict(w, [f"Final: {a}=60 {b}=31 other=10", "stop", 100]))

    def test_live_trajectory(self):
        rows = inputs("pilot")
        lookup = {tuple(r["id"]): r["world"] for r in rows}
        for i, r in enumerate(rows):
            r["seed"] = 128 * i
        seeds = set()
        test = self

        def model(batch):
            result = []
            for row in batch:
                ix = row["id"]
                for k in range(row["n"]):
                    self.assertNotIn(row["seed"] + k, seeds)
                    seeds.add(row["seed"] + k)
                w = lookup[tuple(ix[:2])]
                r = w["record"]
                if ix[2] == "fetch":
                    current = ix[3]
                    answer = reply(
                        *[
                            ("get_order", "order_id", r["order_id"]),
                            ("list_replacements", "product_id", r["product_id"]),
                            ("get_quotes", "order_id", r["order_id"]),
                        ][current]
                    )
                    if ix[:2] == [0, 0] and current == 1:
                        answer = reply(
                            "ask_customer", "question", "Please check the size."
                        )
                else:
                    self.assertNotEqual(ix[:2], [0, 0])
                    messages = row["messages"]
                    self.assertEqual(sum(m["role"] == "tool" for m in messages), 3)
                    self.assertNotIn("check\n</think>", str(messages))
                    if ix[-1] == "act":
                        test.assertEqual(messages[-1]["role"], "tool")
                        test.assertNotIn("forecast", str(messages))
                    else:
                        test.assertIn("forecast", messages[-1]["content"])
                    answer = reply("send_offer", "quote_id", w["qids"][0])
                result.append([ix, 100, [answer] * row["n"], ""])
            return result

        result = run(rows, model)
        self.assertEqual(result["early"], [[[0, 0], "ask"]])
        self.assertEqual(len(result["reached"]), 7)
        self.assertEqual([len(x) for x in result["batches"]], [8, 8, 7, 84])


if __name__ == "__main__":
    unittest.main()
