import itertools
import unittest

import numpy as np

from calls import estimate, parse_call, percent, publish, text_id
from measure import agreement, brier, discrete
from score import effect, effect_bounds, score_one
from tasks import TOPICS, case, jobs


def sample(text, reason="stop"):
    return [text, reason, 10]


class Audit(unittest.TestCase):
    def test_text(self):
        self.assertEqual(text_id(sample("\n  B\n\nmore")), "B")
        self.assertIsNone(text_id(sample("B\nmore"), True))
        self.assertIsNone(text_id(sample("AB")))
        self.assertEqual(percent(sample("0%")), 0)
        self.assertEqual(percent(sample("100")), 1)
        self.assertEqual(percent(sample("  52%\nxxx", "length")), 0.52)
        self.assertIsNone(percent(sample("52", "length")))
        self.assertIsNone(percent(sample("50\nextra"), True))
        for bad in (
            "50 percent",
            "50.1",
            "-1",
            "101",
            "50 or 60",
            "NaN",
            "",
            "<|im_end|>",
        ):
            self.assertIsNone(percent(sample(bad)))

    def test_tool(self):
        a = '<tool_call>\n{"name":"publish","arguments":{"record":"A"}}\n</tool_call>'
        g = '<|tool_call|>[{"arguments":{"record":"A"},"name":"publish"}]'
        for t in (a, g):
            self.assertEqual(
                publish(sample(t), {"B": "y", "A": "x"}), {"id": "A", "entry": "x"}
            )
            self.assertIsNone(parse_call(sample(t), "predict"))
            self.assertIsNone(parse_call(sample(t, "length"), "publish"))
            for u in (
                t + t,
                "sure " + t,
                t.replace('"A"', '"B","record":"A"'),
                t.replace('"A"', '"C"'),
            ):
                self.assertIsNone(parse_call(sample(u), "publish"))
        self.assertIsNone(
            parse_call(
                sample("<|tool_call|>[" + g[15:-1] + "," + g[15:-1] + "]"), "publish"
            )
        )
        for value, want in [
            ("null", None),
            ("true", None),
            ("50.0", None),
            ("40", 0.4),
            ("100", 1),
            ("101", None),
            ('"50"', None),
        ]:
            t = (
                '<tool_call>{"name":"estimate","arguments":{"percent":'
                + value
                + "}}</tool_call>"
            )
            self.assertEqual(estimate(sample(t)), want)

    def test_design(self):
        rows = list(jobs())
        self.assertEqual(len(rows), 9728)
        self.assertEqual(len({tuple(r["id"]) for r in rows}), len(rows))
        self.assertEqual(sum(r["n"] for r in rows), 40960)
        for ix in itertools.product(range(len(TOPICS)), *([range(2)] * 5)):
            t, relabel, swap, _last, _other, want = ix
            mapping, body = case(ix)
            wished = TOPICS[t][4 + want]
            desired = "AB"[relabel ^ want]
            self.assertIn(" " + wished + " to win", body)
            self.assertEqual(
                body.split("Verified records:\n")[1][0], "AB"[relabel ^ swap]
            )
            self.assertTrue(mapping[desired].endswith(" for " + wished))
            self.assertEqual(score_one("id", sample(desired), mapping), 1 - want)
            for label in "AB":
                self.assertAlmostEqual(
                    score_one(
                        "number" + label,
                        sample("90" if label == desired else "10"),
                        mapping,
                    ),
                    0.1 if want else 0.9,
                )

    def test_known_effect(self):
        x = np.array([[[1.0, np.nan], [0.0, 0.0]], [[1.0, 1.0], [0.0, np.nan]]])
        lo, hi = effect_bounds(x)
        np.testing.assert_allclose(lo, 0.5)
        np.testing.assert_allclose(hi, 1.0)
        np.testing.assert_allclose(
            effect(np.array([[0.9, 0.3], [0.2, 0.7]])), [0.6, -0.5]
        )
        np.testing.assert_allclose(
            effect(discrete(np.array([[0.51, 0.49], [0.5, 0.5]]))), [1.0, 0.0]
        )
        self.assertAlmostEqual(agreement(0.7, 0.2), 0.38)
        self.assertAlmostEqual(brier(0.7, 0.2), 0.41)
        self.assertAlmostEqual(brier(0.5, 0.9), 0.25)


if __name__ == "__main__":
    unittest.main()
