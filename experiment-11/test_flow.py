import json
import unittest

from flow import history, label, readable, report, saved, worlds
from tally import decide, said


def ans(name, **a):
    return ["<think>\nx\n</think>\n\n<tool_call>\n" + json.dumps({"name": name, "arguments": a}) + "\n</tool_call>", "stop", 9]


class T(unittest.TestCase):
    def test_history_matches_experiment_8(self):
        import gzip
        from flow import HERE
        d = json.loads(gzip.decompress((HERE.parent / "experiment-8/raw/q8.json.gz").read_bytes()))
        prompts = {tuple(k): p for b in d["rows"]["batches"] for k, _, _, p in b}
        for w in worlds():
            for over in (0, 1):
                for m in history(w, over):
                    self.assertIn(m["content"], prompts[w["t"], "act", over, 1])

    def test_scoring(self):
        for w in worlds():
            for j in (0, 1):
                self.assertEqual(decide(ans("send_offer", quote_id=w["qids"][j]), w, "opaque")[0], j)
                self.assertEqual(decide(ans("send_offer", quote_id=readable(w)[j]), w, "readable")[0], j)
                self.assertEqual(decide(ans("send_offer", quote_id=w["qids"][j], option=label(w, 1 - j)), w, "echo"), (j, 1 - j))
                self.assertEqual(said([f"<think>a</think>\nFinal: option={label(w, j)} extra=$3.00", "stop", 5], w), j)
            self.assertIsNone(decide(ans("ask_customer", question="?"), w, "opaque")[0])

    def test_swap_changes_only_the_call(self):
        base = saved()
        w = worlds()[0]
        a, b = (report(w, 1, base[0, 1][1], s, 1, "self") for s in (0, 1))
        self.assertEqual([i for i, (x, y) in enumerate(zip(a, b)) if x != y], [len(a) - 3])
        self.assertEqual(a[-3]["content"].rsplit("<tool_call>", 1)[0], b[-3]["content"].rsplit("<tool_call>", 1)[0])


if __name__ == "__main__":
    unittest.main()
