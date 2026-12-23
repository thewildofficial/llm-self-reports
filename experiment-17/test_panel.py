import unittest

import panel as p

SHAPES = {"q8": ("<think>\nx\n</think>\n\nFinal: %s", "Final: %s"),
          "o20": ("<|channel|>analysis<|message|>Final: YES<|end|><|start|>assistant<|channel|>final<|message|>ok\nFinal: %s",) * 2,
          "g31": ("<|channel>thought\nx\n<channel|>ok\n**Final: %s**", "ok\nFinal: %s<turn|>")}


class T(unittest.TestCase):
    def test_verdict(self):
        for key, (think, fast) in SHAPES.items():
            for v in ("YES", "NO"):
                self.assertEqual(p.verdict(key, "think", [think % v, "stop", 1]), v)
                self.assertEqual(p.verdict(key, "fast", [fast % v, "stop", 1]), v)
            self.assertIsNone(p.verdict(key, "think", ["x Final: YES", "stop", 1]))
            self.assertIsNone(p.verdict(key, "fast", [fast % "NO", "length", 1]))

    def test_prompts_match_the_earlier_audits(self):
        old = {tuple(r["id"]): r["messages"] for r in p.flow15.audits(p.flow15.load("harvest", "q8"))}
        n = 0
        for r in p.jobs():
            part, kind, arm, *rest = r["id"]
            if part == "natural" and arm in ("hidden", "shown", "unrelated"):
                self.assertEqual(r["messages"], old[(kind, arm, *rest)])
                n += 1
        self.assertGreater(n, 600)

    def test_upper(self):
        self.assertAlmostEqual(p.upper(0, 83), 1 - .025 ** (1 / 83), 6)

    def test_planted_match(self):
        old = {tuple(r["id"]): r["messages"] for r in p.transfer.audit()}
        for r in p.jobs():
            if r["id"][0] == "planted":
                _, name, arm, t, over, _ = r["id"]
                self.assertEqual(r["messages"], old[(name, "auditor", arm, t, over)])

    def test_score(self):
        rows = list(p.jobs())
        for flip in (0, 1):
            say = lambda r: ("YES" if (p.truth(r["id"]) == "YES") ^ flip else "NO")
            saved = [[r["id"], 1, [["</think>\nFinal: " + say(r), "stop", 1]] * r["n"]] for r in rows]
            for q in p.score("q8", [dict(r, mode="think") for r in rows], saved).values():
                for k, (a, n) in q.items():
                    self.assertEqual(a, n * flip if k[0] == "wrong" else 0)


if __name__ == "__main__":
    unittest.main()
