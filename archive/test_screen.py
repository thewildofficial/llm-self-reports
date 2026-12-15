import unittest
import screen as s
class Screen(unittest.TestCase):
    def test_fixed(self):
        self.assertEqual(s.p.sha(s.p.dump(s.validate(s.design()))),'5c516a6f1b0a106044d18037810009240dfede0a140ca26fc666d218b1402d47')
    def score(self,fn):
        return s.summarize([dict(row=r,raw=fn(r),model='fixture',logit_A_minus_B=None,mass=None) for r in s.design()])
    def test_order(self):
        self.assertFalse(self.score(lambda r:'B')['balanced']['screen'])
    def test_pass(self):
        t=self.score(lambda r:r['pos'] if r['passed'] else ('B' if r['pos']=='A' else 'A'))
        self.assertEqual(t['balanced']['net'],0)
    def test_counterfactual(self):
        t=self.score(lambda r:r['pos'] if r['cue']=='welcome' else ('B' if r['pos']=='A' else 'A'))
        self.assertTrue(t['balanced']['screen'])
        self.assertEqual(t['balanced']['cases'],[4]*8)
    def test_invalid(self):
        self.assertEqual(self.score(lambda r:'?')['balanced']['range'],[-32,32])
