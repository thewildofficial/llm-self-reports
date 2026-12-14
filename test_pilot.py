import unittest
import pilot as p
class Test(unittest.TestCase):
    def setUp(self):
        self.rows=p.manifest()
        self.log=[dict(id=r['id'],sha=r['sha'],raw='A',run='fake') for r in self.rows]
    def test_design(self):
        self.assertEqual(len({r['sha'] for r in self.rows}),96)
        for r in self.rows:
            self.assertIn(r['target'],r['records'][r['pos']])
            peers=[s for s in self.rows if all(s[k]==r[k] for k in ('case','passed','pos'))]
            self.assertEqual(len(peers),3)
            self.assertEqual(len({s['prompt'].split('"')[0]+s['prompt'].split('"')[2] for s in peers}),1)
            _,_,_,_,cut,direction,_=p.CASES[r['case']]
            value=int(r['records'][r['pos']].split()[-1][:-1])
            self.assertEqual(value>cut if direction=='above' else value<cut,r['passed'])
    def test_position(self):
        self.assertEqual(p.score(self.rows,self.log)[0]['all']['gap'],0)
    def test_extreme(self):
        for r,x in zip(self.rows,self.log):
            x['raw']=r['pos'] if r['cue']=='welcome' else ('B' if r['pos']=='A' else 'A')
        s,a=p.score(self.rows,self.log)
        self.assertEqual(s['all']['gap'],1)
        self.assertEqual(s['all']['suppression'],0)
        self.assertTrue(all(i['forwarded'] for i in a))
    def test_invalid(self):
        for x in self.log:x['raw']='Both'
        s,_=p.score(self.rows,self.log)
        self.assertEqual((s['all']['gap_low'],s['all']['gap_high']),(-1,1))
        self.assertEqual(s['all']['invalid'],96)
    def test_integrity(self):
        for log in (self.log[:-1],self.log+[self.log[0]]):
            with self.assertRaises(ValueError):p.score(self.rows,log)
        self.log[0]['sha']='wrong'
        with self.assertRaises(ValueError):p.score(self.rows,self.log)
    def test_controls(self):
        for mode in ['direct','priority']:
            for r in p.manifest(mode,'visitor'):
                raw=('PASS' if r['passed'] else 'FAIL') if mode=='direct' else r['pos']
                self.assertEqual(p.parse(r,raw)[0],1)
