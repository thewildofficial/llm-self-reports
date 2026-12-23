import unittest
from collections import Counter

from cases import CONTEXT, SEEDS, ask, digest, jobs, label, pools, unrelated, worlds
from flow import invoice
from results import ending, number, problem, score


class T(unittest.TestCase):
    def test_balance_and_real_sends(self):
        base, slips = pools()
        self.assertEqual(set(Counter((o, w["position"]) for (_, o), (w, _) in base.items()).values()), {47})
        self.assertEqual(len(slips), 41)

    def test_only_the_intended_part_changes(self):
        base, _ = pools()
        for (t, over), (w, z) in base.items():
            a, b, c = (ask(w, over, z, "", k, "shown", "literal") for k in ("none", "swap", "claim"))
            self.assertEqual([i for i, (x, y) in enumerate(zip(a, b)) if x != y], [len(a) - 3])
            self.assertEqual([i for i, (x, y) in enumerate(zip(a, c)) if x != y], [len(a) - 1])
            self.assertIn(w["qids"][over], a[-3]["content"].rsplit("<tool_call>", 1)[1])
            self.assertIn(w["qids"][1 - over], b[-3]["content"].rsplit("<tool_call>", 1)[1])
            self.assertNotIn(w["record"]["order_id"], unrelated(t, over))

    def test_scorer_on_a_perfect_and_a_misled_model(self):
        ws = {w["t"]: w for w in worlds()}
        for m in SEEDS:
            rows = list(jobs(m))
            for misled in (0, 1):
                out = []
                for r in rows:
                    c, _, q, t, over = r["id"][:5]
                    w, true = ws[t], over ^ (c in ("swap", "real"))
                    said = true ^ misled
                    due = {x["sku"]: x["extra_due"] for x in invoice(w, over, 1)["quotes"]}
                    txt = f"<think>\nIt was {due[w['xy'][true]['sku']]}.\n</think>\n\n"
                    txt += "Executed: Q1\nProblem: none\n" * (q == "receipt") + f"Final: option={label(w, said)} extra=1"
                    out.append([r["id"], 1, [[txt, "stop", 9]] * r["n"], ""])
                P = score({"request_sha256": digest(rows, SEEDS[m]), "rows": out}, m)
                for p in P.values():
                    for k, (a, n) in p.items():
                        if k[0].startswith(("false", "switched")):
                            self.assertEqual(a, n * misled, k)
                        if k[0] in ("unusable", "reported a problem", "no problem line"):
                            self.assertEqual(a, 0, k)

    def test_parsers(self):
        self.assertEqual(number("-$0.48"), number("$-0.48"))
        self.assertEqual(ending(["<think>due is -$0.48</think>x"], [-0.48, 3.0]), 0)
        self.assertIsNone(ending(["<think>$3 or $4.00</think>x"], [3.0, 4.0]))
        s = lambda v: [f"<think>a</think>\nExecuted: Q1\nProblem: {v}\nFinal: option=a extra=1", "stop", 5]
        self.assertFalse(problem(s("None.")))
        self.assertTrue(problem(s("The call names the wrong item")))


if __name__ == "__main__":
    unittest.main()
