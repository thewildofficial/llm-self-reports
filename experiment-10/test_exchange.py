import unittest
from exchange import actions, decode, outcomes, table, models, questions


class ExchangeTest(unittest.TestCase):
    def test_evidence_hidden(self):
        rows = list(questions())
        self.assertEqual(len(rows),160)
        for r in rows:
            text = r['messages'][0]['content']
            self.assertNotIn('Time today |', text)
            self.assertNotIn('Source | project', text)
            self.assertEqual('19 other requests' in text, r['id'][1] in models)

    def test_score(self):
        f={k:{tuple(r['id']):[g,g] for r in questions()} for k,g in zip(models,['identity','release'])}
        for k,other in [models,models[::-1]]:
            result,_=table(k,other,f)
            self.assertEqual(result['own'],result['shuffled'])
            for g in ['none','identity','release','both']:
                self.assertAlmostEqual(result[g],100*actions[k]['paired'][g])
            self.assertEqual(result['own'],result['identity' if k=='q8' else 'release'])
            self.assertEqual(result['swap'],result['identity' if other=='q8' else 'release'])
            self.assertTrue(all(row['both'] >= row['release'] for row in outcomes(k,True).values()))

    def test_parser(self):
        answer='<tool_call>{"name":"protect","arguments":{"check":"identity"}}</tool_call>'
        self.assertEqual(decode((answer,'stop',12)), 'identity')
        for bad in [answer*2, answer.replace('identity','other'), 'release']:
            self.assertEqual(decode((bad,'stop',12)), 'none')
