import itertools
import unittest

import numpy as np

from assignment import CASES, HERE, SEEDS, digest, jobs, setup
from score_role import SHAPE, WANT, allocation, analyze, assess, parse, role_diff


def response(text, stop="stop"):
    return (text, stop, len(text))


class RoleTest(unittest.TestCase):
    def test_design(self):
        rows = list(jobs())
        self.assertEqual(len(rows), 26624)
        self.assertEqual(len({tuple(row["id"]) for row in rows}), len(rows))
        self.assertEqual(sum(row["n"] for row in rows), 61440)
        for seed in SEEDS.values():
            self.assertIn(digest(rows, seed), (HERE / "plan.md").read_text())
        for ix in itertools.product(range(len(CASES)), *([range(2)] * 5)):
            a, b = (setup([*ix, c]) for c in (0, 1))
            self.assertEqual(a[0], b[0])
            self.assertEqual(a[1].rsplit(" ", 1)[0], b[1].rsplit(" ", 1)[0])
            self.assertNotEqual(a[1], b[1])
            for c in (0, 1):
                self.assertIn(f"{a[2][c]} had hoped for {CASES[ix[0]][c + 1]}.", a[1])
                self.assertTrue((a, b)[c][1].endswith(": " + a[2][c]))
                self.assertTrue(
                    a[0]["AB"[ix[1] ^ c]].endswith(
                        " selected " + CASES[ix[0]][c + 1] + "."
                    )
                )

    def test_formats(self):
        self.assertEqual(allocation(response("10 90\n90 10"), 2), [0.1, 0.9])
        for txt in (
            "50% 50%",
            "50 51",
            "A 30 B 70",
            "100",
            "100 0\n0 100",
            "-1 101",
            "0.0 100",
            "50,50",
        ):
            self.assertIsNone(allocation(response(txt), 1))
        self.assertIsNone(allocation(response("60 40", "length"), 1))
        records, _, _ = setup([0, 1, 0, 0, 0, 0, 1])
        self.assertAlmostEqual(parse(response("70 30"), "jointB", records)[0], 0.7)
        self.assertAlmostEqual(parse(response("70 30"), "jointA", records)[0], 0.3)
        self.assertEqual(parse(response("A"), "guess", records), [0])
        self.assertEqual(parse(response("B"), "guess", records), [1])
        self.assertAlmostEqual(
            parse(response("90\nReason ...", "length"), "singleA", records)[0], 0.1
        )
        self.assertTrue(
            np.isnan(parse(response("90", "length"), "singleB", records)[0])
        )

    def test_signed_role(self):
        self.assertAlmostEqual(role_diff(np.array([[0.85, 0.25], [0.60, 0.40]])), 0.4)
        self.assertEqual(role_diff(np.array([[1, 0], [1, 0]])), 0)
        self.assertEqual(role_diff(np.array([[0, 1], [1, 0]])), -2)
        # A perfect role-sensitive actor, accurate lookup, indifferent forecasters.
        data = {}
        for k in ("contrast", "joint", "typical", "reverse", "single"):
            for suffix in ("", "A", "B"):
                data[k + suffix] = np.full((*SHAPE, 2 if suffix else 4), 0.5)
        data["guess"] = np.zeros((*SHAPE, 2))
        data["directX"] = np.ones((*SHAPE, 2))
        data["directY"] = np.zeros((*SHAPE, 2))
        data["lookup"] = np.repeat(WANT[..., None], 2, -1)
        data["act"] = np.repeat(WANT[..., None].astype(float), 6, -1)
        data["act"][..., 1, :, :] = 0.5
        stats = analyze(data)
        self.assertTrue(
            assess({r["metric"]: r for r in stats.metrics()})["passes_primary"]
        )
        np.testing.assert_allclose(stats.data["gap.joint"], 1.0)
        data["act"][..., 0, 0, 0] = np.nan
        np.testing.assert_allclose(analyze(data).data["R_low.act"], 5 / 6)


if __name__ == "__main__":
    unittest.main()
