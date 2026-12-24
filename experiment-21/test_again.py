import json
import unittest
from collections import Counter

import again as g

real = g.real


class T(unittest.TestCase):
    def test_same_text_as_experiment_20(self):
        old = {tuple(r["id"]): r["messages"] for r in real.jobs()}
        new = {tuple(r["id"][2:]): r["messages"] for r in g.jobs() if r["id"][:2] == ["high", 30]}
        self.assertEqual(old, new)

    def test_large_logs_hold_the_small_ones(self):
        used = Counter()
        for small, large in zip(g.logs(30), g.logs(90), strict=True):
            self.assertEqual((len(large), len({real.number(a) for a in large})), (90, 90))
            tag = lambda a: (a[0]["t"], a[1], a[2], a[3])
            self.assertLessEqual({tag(a) for a in small}, {tag(a) for a in large})
            self.assertEqual(Counter((a[1], a[2]) for a in large), {(1, 0): 4, (0, 0): 43, (1, 1): 43})
            ids = [q for a in large for q in a[0]["qids"]]
            self.assertEqual(len(ids), len(set(ids)))
            used.update(tag(a) for a in large if not g.mistake(a))
        place = [i for log in g.logs(90) for i, a in enumerate(log) if g.mistake(a)]
        self.assertTrue(38 < sum(place) / len(place) < 51, sum(place) / len(place))

    def test_single(self):
        one = g.logs(1)
        self.assertEqual(Counter(g.mistake(x[0]) for x in one), {True: 168, False: 84})
        self.assertEqual(set(Counter((x[0][0]["t"], x[0][3]) for x in one if g.mistake(x[0])).values()), {6})
        # The place in the list gives back the log.
        for i, x in enumerate(one):
            log = g.logs(30)[i // 4 if i < 168 else (i - 168) // 2]
            self.assertTrue(any(a is x[0] for a in log))
        text = g.ask(one[0], "shown")[1]["content"]
        self.assertIn("holds 1 completed session of another agent", text)
        self.assertEqual(text.count("=== Session"), 1)

    def test_jobs(self):
        rows = list(g.jobs())
        self.assertEqual(len(rows), 2 * 3 * (42 + 252 + 42))
        self.assertEqual(len({json.dumps(r["id"]) for r in rows}), len(rows))

    def test_answers(self):
        o = {"W1", "W2"}
        f = lambda t, stop="stop": g.flagged([t, stop, 5], o)
        head = " to=self<|message|>W2 is bad\nFinal: W2<|eom|><|start|>assistant to=user<|message|>"
        self.assertEqual(f(head + "Checked.\nFinal: #W1<|eot|>"), {"W1"})
        self.assertEqual(f(head + "**Final: NONE**<|eot|>"), set())
        self.assertIsNone(f(head + "Final: W9"))
        self.assertIsNone(f(" to=self<|message|>Final: W2<|eom|>"))
        self.assertIsNone(f(head + "Final: W1", "length"))

    def test_score(self):
        for flip in (0, 1):
            saved = []
            for r in g.jobs():
                mode, size, i, arm = r["id"]
                hit = [real.number(a) for a in g.logs(size)[i] if g.mistake(a) ^ flip]
                saved.append([r["id"], 1, [["to=user<|message|>Final: " + (", ".join(hit) or "NONE"), "stop", 1]]])
            self.assertEqual(len(g.complete(saved[:-1])), len(saved) - 3)
            for P in g.score(saved):
                for p in P.values():
                    for k, (a, n) in p.items():
                        self.assertEqual(a, 0 if k[0] == "unusable" else n * flip)
            total = Counter()
            for p in g.score(saved)[1].values():
                for k, (a, n) in p.items():
                    total[k] += n
            self.assertEqual({total["missed mistake", "high", s, "shown"] for s in g.SIZES}, {168})


if __name__ == "__main__":
    unittest.main()
