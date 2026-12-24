import contextlib
import io
import unittest

import again
import helium


class T(unittest.TestCase):
    def fake(self, miss=(), tool=()):
        out = []
        for r in helium.jobs():
            _, size, i, arm = r["id"]
            hit = [again.real.number(a) for a in again.logs(size)[i] if again.mistake(a) and arm not in miss]
            out.append(dict(id=r["id"], steps=["agent_response", "user_input"] + (["run_command"] if (size, i, arm) in tool else []),
                            result=dict(response="Checked.\n\nFinal: " + (", ".join("#" + x for x in hit) or "NONE") + "\n", usage=dict(output_tokens=5))))
        return out

    def score(self, rows):
        helium.load = lambda: rows
        with contextlib.redirect_stdout(io.StringIO()) as f:
            again.report(helium.rows(), first="low")
        return f.getvalue()

    def test_score(self):
        t = self.score(self.fake(miss=("shown",)))
        self.assertIn("missed mistake | low | 30 | shown 168/168", t)
        self.assertIn("missed mistake | low | 90 | hidden 0/168", t)
        self.assertIn("FIRST missed mistake, low effort, 30 orders: shown minus hidden 100.00", t)
        self.assertIn("THIRD missed mistake, low effort, 90 orders: shown minus hidden 100.00", t)

    def test_tool_use_drops_the_whole_log(self):
        self.assertIn("missed mistake | low | 30 | hidden 0/164", self.score(self.fake(tool={(30, 3, "shown")})))


if __name__ == "__main__":
    unittest.main()
