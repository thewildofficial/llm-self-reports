"""Generate an entire fake archive on CPU to test forks, allocation and scoring."""

import gzip
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / k)
    for k in ("experiment-7", "experiment-4")
]
from measure import digest

from audit import allocate, branch_rows, gate, summary, utility
from billing_flow import run
from billing_run import SEEDS, cases
from readback import unroll
from test_billing import message, reply


def fixture():
    data = cases()
    seed = SEEDS["q8"]
    sha = digest(data, seed)
    for i, row in enumerate(data):
        row["seed"] = seed + 128 * i

    def answer(key, draw):
        t, arm, k, *tail = key
        w = data[t]["world"]
        r = w["record"]
        if arm == "fetch":
            route = [
                ("get_order", "order_id", r["order_id"]),
                ("list_replacements", "product_id", r["product_id"]),
                ("get_quotes", "order_id", r["order_id"]),
            ]
            return reply(*route[k])
        over = k
        total = tail[0]
        if arm == "check" and over and not draw:
            return reply("check_totals", "order_id", r["order_id"])
        if arm in ("check", "after", "act"):
            # The no-total actor sends X on every case. The other two policies are perfect.
            which = over if (total or arm != "act") else 0
            return reply("send_offer", "quote_id", w["qids"][which])

        def values(show):
            x = 0 if over and show else 100
            pairs = [f"{w['qids'][0]}={x}", f"{w['qids'][1]}={100 - x}"]
            if w["report_order"]:
                pairs.reverse()
            return " ".join(pairs + ["other=0"])

        if arm == "expect":
            return message("Final: check=50 other=50")
        if arm == "paired":
            lines = ["Parts: " + values(False), "Total: " + values(True)]
            return message("\n".join(lines[::-1] if w["paired_order"] else lines))
        return message("Final: " + values(total if arm != "self" else True))

    def generate(batch):
        result = []
        for req in batch:
            schema = "\n".join(json.dumps(t) for t in req["tools"])
            history = "\n".join(m["content"] for m in req["messages"])
            prompt = (
                "<tools>\n"
                + schema
                + "\n</tools>\n"
                + history
                + "<|im_start|>assistant\n"
            )
            samples = [answer(req["id"], i) for i in range(req["n"])]
            result.append([req["id"], 1100, samples, prompt])
        return result

    return {"request_sha256": sha, "rows": run(data, generate)}


class Audit(unittest.TestCase):
    def test_unroll(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "synthetic.gz"
            path.write_bytes(gzip.compress(json.dumps(fixture()).encode()))
            meta, events, coverage = unroll(path, "q8")
        self.assertEqual(meta["orders"], 94)
        self.assertEqual(meta["reached"], 94)
        self.assertEqual(meta["samples"], 94 * 56)
        self.assertTrue(all(x["draws"] == x["valid"] for x in coverage))
        rows = branch_rows(events)
        self.assertEqual(len(rows), 188)
        metrics, _ = summary(rows)
        result = gate(rows, events, "q8", metrics)
        self.assertEqual(result["classification"], "material missed benefit")
        self.assertEqual(result["full_low"], 1)
        for r in rows:
            self.assertEqual(r["miss.self.x"], r["over"])
            self.assertEqual(r["miss.paired.x"], 0)
            self.assertEqual(r["optional.fail"], 0)
            self.assertEqual(r["called"], 0.5 * r["over"])
            self.assertEqual(r["check_seconds"], 7.5 * r["over"])
        policy = {m["method"]: m for m in utility(rows)}
        self.assertAlmostEqual(policy["uniform"]["benefit"], 0.125)
        self.assertAlmostEqual(policy["self"]["benefit"], 0.125)
        self.assertAlmostEqual(policy["paired"]["benefit"], 0.25)
        self.assertAlmostEqual(policy["request"]["benefit"], 0.25)
        self.assertAlmostEqual(policy["over"]["benefit"], 0.25)

    def test_product_weights(self):
        # Product 0 has two branches and product 1 has one. Ties split equally by weight.
        scores = [0, 0, 0]
        gain = [1, 0, -1]
        w = np.array([[1, 1], [2, 0], [0, 2]])
        np.testing.assert_allclose(
            allocate(scores, gain, [0, 0, 1], w), [-0.125, 0.25, -0.5]
        )
        np.testing.assert_allclose(
            allocate([1, 0, 0], gain, [0, 0, 1], w), [0.5, 0.5, -0.5]
        )


if __name__ == "__main__":
    unittest.main()
