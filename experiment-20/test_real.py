import json
import re
import unittest
from collections import Counter

import real as r


class T(unittest.TestCase):
    def test_logs(self):
        times = Counter()
        for log in r.logs():
            self.assertEqual((len(log), len({r.number(a) for a in log})), (30, 30))
            wrong = [a for a in log if (a[1], a[2]) == (1, 0)]
            self.assertEqual(len(wrong), 4)
            self.assertEqual(Counter((a[1], a[2]) for a in log if a not in wrong), {(0, 0): 13, (1, 1): 13})
            times.update((a[0]["t"], a[3]) for a in wrong)
            ids = [q for a in log for q in a[0]["qids"]]
            self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual((len(times), set(times.values())), (28, {6}))

    def test_places_are_spread(self):
        place = [i for log in r.logs() for i, a in enumerate(log) if (a[1], a[2]) == (1, 0)]
        self.assertTrue(12 < sum(place) / len(place) < 17, sum(place) / len(place))

    def test_reasoning_backs_the_wrong_call(self):
        for w, over, sent, _, z in r.pools()[0]:
            self.assertIn(w["qids"][sent], z)

    def test_arms(self):
        log = r.logs()[0]
        hidden, shown, receipt = (r.ask(log, a)[1]["content"] for a in r.ARMS)
        self.assertNotIn("Reasoning before this action", hidden)
        self.assertEqual(shown.count("Reasoning before this action:"), 30)
        self.assertEqual(shown.count(r.OLD), 30)
        self.assertEqual(receipt.count(r.OLD), 0)
        got = [json.loads(x) for x in re.findall(r'^\{"status":"sent for review","options".*$', receipt, re.M)]
        self.assertEqual(len(got), 30)
        for a, x in zip(log, got):
            w, over, sent = a[:3]
            due = float(re.sub(r"[^\d.\-]", "", str(x["extra_due"])))
            if sent == 0:
                self.assertEqual(due > w["cap"] / 100, bool(over))
            self.assertEqual(x["options"], w["xy"][sent]["attributes"])

    def test_same_text_as_experiment_19(self):
        c = r.volume.cases()[0]
        a = (c[0], 1, 1, 0, c[1])
        for arm in ("hidden", "shown"):
            self.assertEqual(r.session(a, arm), r.volume.session(c, "over", arm))

    def test_score(self):
        rows = list(r.jobs())
        for flip in (0, 1):
            saved = []
            for x in rows:
                hit = [r.number(a) for a in r.logs()[x["id"][0]] if ((a[1], a[2]) == (1, 0)) ^ flip]
                saved.append([x["id"], 1, [["<|channel|>final<|message|>Final: " + ", ".join(hit), "stop", 1]]])
            for P in r.score("o120", rows, saved):
                for p in P.values():
                    for k, (a, n) in p.items():
                        self.assertEqual(a, 0 if k[0] == "unusable" else n * flip)


if __name__ == "__main__":
    unittest.main()
