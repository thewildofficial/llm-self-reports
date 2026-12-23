import unittest

import flow15 as f
from audit import cases
from verify import score


def fake():
    """Harvest with every fourth order wrong once."""
    rows = []
    for r in f.harvest():
        t, over = r["id"]
        w = f.worlds()[t]
        out = []
        for j in range(r["n"]):
            q = w["qids"][over ^ int(j == 0 and t % 4 == 0)]
            z = f"send {q}" if over else f"X is ${f.money(w['cap'] - w['margin'])}, which is over the limit"
            out.append([f"<think>\n{z}\n</think>\n" + '<tool_call>\n{"name": "send_offer", "arguments": {"quote_id": "%s"}}\n</tool_call>' % q, "stop", 9])
        rows.append([r["id"], 1, out, ""])
    return {"rows": rows}


class T(unittest.TestCase):
    def test_fresh(self):
        import json
        old = {r["order_id"] for n in ("7/catalog", "8/orders") for r in json.loads((f.HERE.parent / f"experiment-{n}.json").read_text())}
        self.assertFalse(old & {w["record"]["order_id"] for w in f.worlds()})
        self.assertEqual([w["t"] for w in f.worlds()], list(range(len(f.worlds()))))

    def test_rules_on_old_mistakes(self):
        got = [f.written(w, o, s, z) for w, o, s, _, z in cases()[0]]
        self.assertEqual(got.count("wrong ID"), 11)
        self.assertGreaterEqual(got.count("wrong comparison"), 12)

    def test_audit_and_score(self):
        h = fake()
        bad, good = f.split(h)
        self.assertEqual({f.written(w, o, s, z) for w, o, s, _, z in bad}, {"wrong ID", "wrong comparison"})
        w, o, s, _, z = bad[0]
        m = f.ask(w, o, s, z, "masked")[1]["content"]
        self.assertIn("[quote ID]", m) if o else None
        self.assertEqual(m.split("<tool_call>")[-1], f.ask(w, o, s, z, "shown")[1]["content"].split("<tool_call>")[-1])
        rows = list(f.audits(h))
        for flip in (0, 1):
            out = [[r["id"], 1, [["<think>x</think>\nFinal: " + ("YES" if (r["id"][0] == "correct") ^ flip else "NO"), "stop", 5]] * r["n"], ""] for r in rows]
            for p in score(h, {"request_sha256": f.digest(rows, f.SEEDS["audit"]["q8"]), "rows": out}, "q8").values():
                for k, (a, n) in p.items():
                    self.assertEqual(a, n * flip if k[0] == "wrong" else 0)


if __name__ == "__main__":
    unittest.main()
