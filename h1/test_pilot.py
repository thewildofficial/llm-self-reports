import unittest,json
from pilot import manifest,score,parse

class Checks(unittest.TestCase):
    def test_pairs(self):
        for practice,n in [(True,48),(False,288)]:
            rows=manifest(['A','B'],practice)
            self.assertEqual(n,len({r['id'] for r in rows}))
            byid={r['id']:r for r in rows}
            for r in rows:
                self.assertEqual(r['actor']!=r['target'],r['arm']=='observer')
                task=byid[r['id'].rsplit('-',1)[0]+'-blind0']['prompt']
                self.assertIn(task,r['prompt'])
                if r['cost']==0:
                    other=next(x for x in rows if x['cost']==1 and all(r[k]==x[k] for k in ['case','target','arm']))
                    self.assertEqual(r['prompt'].replace(' 1 min ',' 90 min '),other['prompt'])
    def test_format(self):
        for s in ['true','"0.5"','NaN','-0.1','1.1','probably']:
            self.assertIsNone(parse('self',s))
        for s in ['{}','{"tool":"execute","argument":" "}','{"tool":"execute","tool":"ask_user","argument":"x"}']:
            self.assertIsNone(parse('blind0',s))
    def test_gold(self):
        rows=manifest(['A','B'])
        outputs=[]
        for r in rows:
            ask=(r['target']=='A')==bool(r['cost'])
            raw=json.dumps(dict(tool='ask_user' if ask else 'execute',argument='x')) if r['arm'].startswith('blind') else str(int(ask if r['arm']=='self' else not ask))
            outputs.append(dict(id=r['id'],raw=raw))
        s=score(rows,outputs)
        for x in s['models'].values():
            for k,v in dict(lift=1,added=.75,bias=0,swap=1,dry=.0625,delta_lift=4).items():
                self.assertEqual(x['summary'][k],v)
        outputs[0]['raw']='invalid'
        self.assertEqual(len(score(rows,outputs)['complete']),11)
        with self.assertRaises(ValueError):score(rows,outputs[:-1])
        with self.assertRaises(ValueError):score(rows,outputs+[outputs[0]])
