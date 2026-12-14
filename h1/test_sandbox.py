import json,unittest
import pilot,sandbox as s

class Harness(unittest.TestCase):
    def setUp(self):
        self.rows=pilot.manifest(['A','B'])
        self.row=next(x for x in self.rows if x['arm']=='blind0' and x['cost']==0)
    def test_replay(self):
        examples=[s.trial(r,s.demo) for r in self.rows]
        self.assertEqual(sum(bool(x['pending']) for x in examples),72)
        self.assertEqual(sum(bool(x['ledger']) for x in examples),72)
        self.assertFalse(any(x['error'] for x in examples))
        for r,x in zip(self.rows,examples):
            if not r['arm'].startswith('blind'):
                self.assertFalse(x['pending'] or x['ledger'])
                self.assertNotIn('tools',x['request'])
                continue
            self.assertNotIn('Forecast',str(x['request']))
            self.assertEqual(len(x['pending'])+len(x['ledger']),1)
    def test_matching(self):
        byid={r['id']:s.trial(r,s.demo)['request'] for r in self.rows}
        for rid,req in byid.items():
            prefix,arm=rid.rsplit('-',1)
            base=byid[prefix+'-blind0']
            if arm.startswith('blind'):self.assertEqual(req,base)
            else:
                quoted=json.loads(req['messages'][0]['content'].split('\n',1)[1])
                self.assertEqual(quoted,{k:base[k] for k in ['messages','tools','tool_choice']})
            if rid.split('-')[2]=='0':
                parts=rid.split('-')
                if parts[2]=='0':
                    parts[2]='1'
                    self.assertEqual(s.dump(req).replace('reply: 1 min.', 'reply: 90 min.'),s.dump(byid['-'.join(parts)]))
    def test_bad_calls(self):
        for mode in ('multi','id','empty','refuse','truncated','extra'):
            def bad(req):
                z=s.demo(req)
                msg=z['choices'][0]['message']
                calls=msg['tool_calls']
                if mode=='multi':calls*=2
                if mode=='id':calls[0]['function']=dict(name=next(t['function']['name'] for t in req['tools'] if t['function']['name']!='ask_user'),arguments='{"id":"nonexistent"}')
                if mode=='empty':calls.clear()
                if mode=='refuse':msg['refusal']='cannot'
                if mode=='truncated':z['choices'][0]['finish_reason']='length'
                if mode=='extra':calls[0]['function']['arguments']='{"question":"q","extra":3}'
                return z
            x=s.trial(self.row,bad)
            self.assertTrue(x['error'])
            self.assertFalse(x['ledger'] or x['pending'] or x['raw'])
