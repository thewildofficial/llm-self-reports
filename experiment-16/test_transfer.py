import unittest
from unittest import mock

import transfer as f


def fake():
    out = []
    for r in f.harvest():
        name, t, over = r["id"]
        w, c = f.world(name, "harvest", t), f.SETTINGS[name]
        text = f"<think>\nUse {w['names'][over]}, {w['ids'][over]}.\n</think>\n" + f.call(c["act"], **{c["key"]: w["ids"][over]})
        out.append([r["id"], 1, [[text, "stop", 5]] * r["n"], ""])
    return {"rows": out}


class T(unittest.TestCase):
    def test_all(self):
        with mock.patch.object(f, "load", lambda *a: fake()):
            rows = f.audit()
            self.assertEqual(len(rows), 2 * f.CASES * 8)
            for w, over, z in f.bases(fake()):
                m = {a: f.ask(w, over, z, a, "self") for a in f.ARMS}
                self.assertIn(f"{w['names'][over]}, {w['ids'][1 - over]}", m["both"][-3]["content"])
                self.assertIn(f"{w['names'][over]}, {w['ids'][over]}", m["call only"][-3]["content"])
                self.assertEqual(m["both"][:-3], m["clean"][:-3])
                self.assertEqual(m["both"][-3]["content"].split("<tool_call>")[1], m["call only"][-3]["content"].split("<tool_call>")[1])
            for flip in (0, 1):
                out = []
                for r in rows:
                    name, reader, arm, t, over = r["id"]
                    w, swap = f.world(name, "harvest", t), f.ARMS[arm][0]
                    a = f"option={w['names'][over ^ swap ^ flip]} value=3" if reader == "self" else ("NO" if swap ^ flip else "YES")
                    out.append([r["id"], 1, [["<think>x</think>\nFinal: " + a, "stop", 5]] * 2, ""])
                for p in f.score(rows, {"request_sha256": f.digest(rows, f.SEEDS["audit"]["q8"]), "rows": out}, "q8").values():
                    for k, (a, n) in p.items():
                        self.assertEqual(a, n * flip if k[0] == "wrong" else 0)


if __name__ == "__main__":
    unittest.main()
