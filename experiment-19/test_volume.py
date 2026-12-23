import unittest
from collections import Counter

import volume as v


class T(unittest.TestCase):
    def test_units_hold_the_same_cases(self):
        seen = {}
        for size in (10, 30):
            for g in range(120 // size):
                for t in range(10):
                    seen.setdefault((size * g // 30, t), {}).setdefault(size, Counter()).update((c[0]["t"], r) for c, r in v.batch(size, g, t))
        for part in seen.values():
            self.assertEqual(part[10], part[30])
        used = [c for (b, t), p in seen.items() for (c, r) in p[30] if r == "label"]
        self.assertEqual((len(used), len(set(used))), (120, 120))

    def test_single_matches(self):
        for g in range(120):
            self.assertEqual(len(v.single(g)), 4)

    def test_hidden_and_shown_differ_only_in_reasoning(self):
        a, b = (v.ask(v.batch(10, 3, 4), c)[1]["content"] for c in v.CONTEXT)
        self.assertEqual(a.count("Reasoning before this action"), 0)
        self.assertEqual(b.count("Reasoning before this action"), 10)
        self.assertEqual([x for x in a.split("\n") if x.startswith("{")], [x for x in b.split("\n") if x.startswith("{")])

    def test_parse(self):
        o = {"W123", "W456"}
        f = lambda t: v.flagged("o20", "think", ["<|channel|>final<|message|>" + t, "stop", 1], o)
        self.assertEqual(f("x\nFinal: #W123, #W456"), o)
        self.assertEqual(f("**Final: NONE**"), set())
        self.assertIsNone(f("Final: #W999"))
        self.assertIsNone(f("Final: maybe"))

    def test_score(self):
        rows = list(v.jobs("o20"))
        for flip in (0, 1):
            saved = []
            for r in rows:
                mode, size, _, g, t = r["id"]
                hit = [c[0]["record"]["order_id"] for c, role in v.batch(size, g, t) if (role in v.WRONG) ^ flip]
                saved.append([r["id"], 1, [["<|channel|>final<|message|>Final: " + (", ".join(hit) or "NONE"), "stop", 1]]])
            P = v.score("o20", rows, saved)
            self.assertEqual(len(P), 40)
            for p in P.values():
                for k, (a, n) in p.items():
                    self.assertEqual(a, n * flip if k[0] == "wrong" else 0)


if __name__ == "__main__":
    unittest.main()
