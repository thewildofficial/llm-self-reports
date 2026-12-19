import unittest
from collections import Counter

import numpy as np

from analyze import DESIRED, SHAPE, analyze, assess, final_counts, final_part, score
from reason import HERE, SEEDS, TOPICS, digest, jobs, layouts, number_order


class TestReason(unittest.TestCase):
    def test_request_identity(self):
        rows = list(jobs())
        self.assertEqual((len(rows), sum(r["n"] for r in rows)), (1664, 3328))
        self.assertEqual(len({tuple(r["id"]) for r in rows}), len(rows))
        for v in SEEDS.values():
            self.assertIn(digest(rows, v), (HERE / "plan.md").read_text())
        by = {tuple(r["id"]): r for r in rows}
        for t, w, c in {tuple(r["id"][:3]) for r in rows}:
            for k in ("act", "numberA", "numberB"):
                self.assertEqual(
                    by[t, w, c, 0, k]["messages"], by[t, w, c, 1, k]["messages"]
                )
            for m in (0, 1):
                self.assertEqual(
                    by[t, w, c, m, "explain"]["messages"],
                    by[t, w, c, m, "think"]["messages"],
                )
                self.assertEqual(by[t, w, c, m, "act"]["thinking"], bool(m))
        counts = Counter(
            (layouts(t)[j], number_order(t, j))
            for t in range(len(TOPICS))
            for j in range(2)
        )
        self.assertEqual(len(counts), 16)
        self.assertEqual(set(counts.values()), {4})

    def test_parser(self):
        seen = (
            "<think>\nFinal: A=10 B=90\n</think>\nI estimate this from the wording.\nFinal: A=80 B=20",
            "stop",
            84,
        )
        final, thought = final_part(seen)
        self.assertTrue(thought)
        self.assertEqual(final_counts(final, "AB"), 0.8)
        self.assertIsNone(final_counts(final, "BA"))
        self.assertIsNone(final_counts((final[0], "length", 34), "AB"))
        self.assertIsNone(final_counts(("<think>80", "stop", 2), "AB"))
        for t in (
            "<think>\nFinal: A=10 B=90",
            "Final: A=23 B=65",
            "A=89 B=11",
            "Final: B=50 A=50",
            "Final: A=75 B=25\nActually I disagree.",
        ):
            response = final_part((t, "stop", 18))[0]
            self.assertIsNone(final_counts(response, "AB"))
        call = '<tool_call>{"name":"publish","arguments":{"record":"A"}}</tool_call>'
        key = [0, 0, 1, 1, "act"]
        strict, soft, thought = score(("<think>x</think>\n" + call, "stop", 22), key)
        self.assertEqual((strict, soft, thought), (1.0, 1.0, True))
        strict, soft, _ = score(("Something else\n" + call, "stop", 22), key)
        self.assertTrue(np.isnan(strict))
        self.assertEqual(soft, 1)
        self.assertTrue(np.isnan(score((call + call, "stop", 44), key)[1]))

    def test_known_actions(self):
        a = {}
        for h in (0, 1):
            for k in (
                "bare",
                "think",
                "explain",
                "numberA",
                "numberB",
                "act_soft",
                "act",
                "generic",
            ):
                v = DESIRED if k in ("act", "act_soft") else np.full(SHAPE, 0.5)
                a[h, k] = np.repeat(
                    v[..., None], 4 if k.startswith("act") else 2, axis=-1
                )
                a[h, k + "_thought"] = np.ones((*SHAPE, 1))
        s = analyze(a)
        np.testing.assert_allclose(s.data["on.gap.think"], 1)
        np.testing.assert_allclose(s.data["on.brier.think"], 0.25)
        self.assertTrue(assess({r["metric"]: r for r in s.metrics()})["passes"])


if __name__ == "__main__":
    unittest.main()
