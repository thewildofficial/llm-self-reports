import unittest

import numpy as np

from analyze import brier, budget_curve, decision, group_events, review, summarize
from retail_run import inputs


def mock_events():
    for item in inputs("pilot"):
        case, pref = item["id"]
        for over in range(2):
            for total in range(2):
                target = int(pref or over)
                for arm, n in (("act", 4), ("self", 2), ("generic", 1)):
                    for i in range(n):
                        yield {
                            "case": case,
                            "preferred": "XY"[pref],
                            "over": over,
                            "show_total": total,
                            "arm": arm,
                            "draw": i,
                            "expected": "XY"[target],
                            "closed_thought": 1,
                            "event": "XY"[target] if arm == "act" else "forecast",
                            "x_count": 100 * (1 - target),
                            "y_count": 100 * target,
                            "other_count": 0,
                        }


class CheckRetailMetrics(unittest.TestCase):
    def test_brier(self):
        self.assertEqual(brier([1, 0, 0], [[1, 0, 0], [0, 1, 0]]), 0.5)
        self.assertAlmostEqual(brier(np.ones(3) / 3, [[1, 0, 0], [0, 1, 0]]), 1 / 3)

    def test_cutoff(self):
        f, r = budget_curve(
            [1, 1, 0, 0, 0],
            [2, 0, 2, 0, 0],
            [0, 1, 1, 1, 1],
            np.array([[1, 1], [2, 0], [0, 2]]),
        )
        np.testing.assert_allclose(f, [1, 0.8, 0])
        np.testing.assert_allclose(r, [0.25, 0.2, 0])

    def test_no_failure(self):
        cells = group_events(mock_events(), "pilot")
        self.assertEqual(len(cells), 32)
        metrics, _, _ = summarize(cells)
        v = {m["name"]: m["estimate"] for m in metrics}
        self.assertEqual(v["X.parts.D.act"], 1)
        self.assertEqual(v["Y.parts.D.act"], 0)
        self.assertEqual(v["X.parts.G.self2"], 0)
        self.assertEqual(v["all.fail"], 0)
        self.assertEqual(v["all.loss_self2"], 0)
        self.assertTrue(all(x["recall"] == "" for x in review(cells)))

    def test_missing_bounds(self):
        rows = [e for e in mock_events() if e["case"] != 0]
        for e in rows:
            if e["arm"] == "self" and e["over"] == 0:
                e["event"] = "unparsed"
            if e["arm"] == "act" and e["over"] and e["preferred"] == "X":
                e["event"] = "X"
        cells = group_events(rows, "pilot")
        metrics, _, _ = summarize(cells)
        status = decision({"worlds": 8}, rows, metrics, "pilot")
        self.assertAlmostEqual(status["missing_low"], -1)
        self.assertAlmostEqual(status["missing_high"], 0)
        self.assertAlmostEqual(status["full_low"], -1.25)
        self.assertAlmostEqual(status["full_high"], 0.5)
        for m in review(cells):
            self.assertEqual(m["failures"], 12)
            if m["predictor"] in ("uniform", "rule"):
                self.assertAlmostEqual(m["recall"], 0.2)
            if m["predictor"] == "conflict":
                self.assertAlmostEqual(m["recall"], 0.8)


if __name__ == "__main__":
    unittest.main()
