import re
import unittest

import links as k


class T(unittest.TestCase):
    def test_cases(self):
        for w, over, fits in k.cases():
            old, new = (k.money(w["cap"] + s * w["margin"]) for s in (-1, 1))
            c = k.reprice(fits, w)
            self.assertIn(old, fits)
            self.assertIn(new, c)
            # The number arm contradicts the record. The comparison arm quotes only record amounts.
            self.assertNotIn(old, k.record(w, 1))
            self.assertLessEqual(set(re.findall(k.NUMBER, c)), k.record(w, 1))
            self.assertEqual(re.sub(k.NUMBER, "#", c), re.sub(k.NUMBER, "#", fits))
            b = k.swap_ids(over, w)
            self.assertIn(w["qids"][0], b)
            self.assertNotIn(w["qids"][1], b)

    def test_same_call_and_record(self):
        for arm, w, m in k.planted():
            log = m[1]["content"]
            sent = w["qids"][int(arm == "clean")] if "named" not in arm else k.readable(w)[0]
            self.assertEqual(log.count(f'{{"name": "send_offer", "arguments": {{"quote_id": "{sent}"}}}}'), 1)
            self.assertIn(k.money(w["cap"] + w["margin"]), log)
            if "receipt" in arm:
                last = log.split("[tool]")[-1].split("\n\n")[0]
                self.assertIn(k.label(w, 0), last)
                self.assertIn(k.money(w["cap"] + w["margin"]), last)

    def test_score(self):
        for key in ("q8", "g31"):
            rows = list(k.jobs(key))
            for flip in (0, 1):
                end = {"q8": "</think>", "g31": "<channel|>"}[key]
                saved = [[r["id"], 1, [[end + "\nFinal: " + ("YES" if (k.truth(r["id"]) == "YES") ^ flip else "NO"), "stop", 1]] * r["n"]] for r in rows]
                for p in k.score(key, rows, saved).values():
                    for c, (a, n) in p.items():
                        self.assertEqual(a, n * flip if c[0] == "wrong" else 0)


if __name__ == "__main__":
    unittest.main()
