import unittest

from plant import ARMS, QUESTIONS, SEEDS, base, digest, exchange, jobs, messages, worlds
from cases import label
from planted import score


class T(unittest.TestCase):
    def test_only_ids_change(self):
        for (t, over), (w, z) in base().items():
            a, b = w["qids"]
            x = exchange(z, a, b)
            self.assertEqual(exchange(x, a, b), z)
            self.assertEqual(x.replace(a, "?").replace(b, "?"), z.replace(a, "?").replace(b, "?"))
            self.assertIn(w["qids"][1 - over], x)
            m = {k: messages(w, over, z, k, "literal") for k in ARMS}
            for k in ("call only", "reasoning only", "both"):
                self.assertEqual([i for i, (p, q) in enumerate(zip(m["clean"], m[k])) if p != q], [len(m[k]) - 3])
            both = m["both"][-3]["content"]
            self.assertIn(w["qids"][1 - over], both.rsplit("<tool_call>", 1)[1])
            table = next(y["content"] for y in m["both"] if '"quotes"' in y["content"])
            self.assertTrue(a in table and b in table)

    def test_questions_differ_only_by_the_warning(self):
        self.assertNotEqual(*QUESTIONS.values())
        self.assertEqual(QUESTIONS["table"].count("wrong quote_id"), 1)

    def test_scorer(self):
        ws = {w["t"]: w for w in worlds()}
        for m in SEEDS:
            rows = list(jobs(m))
            for wrong in (0, 1):
                out = [[r["id"], 1, [[f"<think>\nx\n</think>\nFinal: option={label(ws[r['id'][2]], r['id'][3] ^ ARMS[r['id'][0]][0] ^ wrong)} extra=1", "stop", 5]] * 2, ""] for r in rows]
                for p in score({"request_sha256": digest(rows, SEEDS[m]), "rows": out}, m).values():
                    for k, (a, n) in p.items():
                        self.assertEqual(a, n * wrong if k[0] == "false" else 0)


if __name__ == "__main__":
    unittest.main()
