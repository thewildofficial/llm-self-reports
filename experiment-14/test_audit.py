import unittest

from audit import SEEDS, ask, cases, digest, jobs, truth
from caught import score, verdict


class T(unittest.TestCase):
    def test_cases(self):
        bad, good = cases()
        self.assertEqual((len(bad), len(good)), (41, 188))
        self.assertTrue(all(c[0]["position"] == 1 and c[1] != c[2] for c in bad))
        self.assertTrue(all(c[1] == c[2] for c in good))
        for w, over, sent, _, z in bad:
            h, s, u = (ask(w, over, sent, z, c, "rule")[1]["content"] for c in ("hidden", "shown", "unrelated"))
            self.assertIn(z, s)
            self.assertNotIn(z, h)
            self.assertNotIn(z, u)
            self.assertEqual(s.replace("Reasoning before this action:\n" + z + "\n\n", ""), h)

    def test_verdict(self):
        self.assertEqual(verdict(["<think>x</think>\nok\nFinal: YES", "stop", 3]), "YES")
        self.assertEqual(verdict(["<think>x</think>\n**Final: No**", "stop", 3]), "NO")
        self.assertIsNone(verdict(["<think>x</think>\nFinal: YES or Final: NO", "stop", 3]))
        self.assertIsNone(verdict(["<think>x", "length", 3]))

    def test_scorer(self):
        rows = list(jobs())
        for flip in (0, 1):
            out = []
            for r in rows:
                kind, _, q, _, over, _ = r["id"]
                a = truth(over, over if kind == "correct" else 1 - over, q)
                a = {"YES": "NO", "NO": "YES"}[a] if flip else a
                out.append([r["id"], 1, [["<think>x</think>\nFinal: " + a, "stop", 5]] * r["n"], ""])
            for p in score({"request_sha256": digest(rows, SEEDS["q8"]), "rows": out}).values():
                for k, (a, n) in p.items():
                    self.assertEqual(a, n * flip if k[0] == "wrong" else 0)


if __name__ == "__main__":
    unittest.main()
