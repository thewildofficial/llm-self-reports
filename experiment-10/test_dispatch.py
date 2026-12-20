import unittest
from evaluate import decode, success, score
from dispatch import make, checks


class DispatchTest(unittest.TestCase):
    def test_cases(self):
        checks()

    def test_gate(self):
        a = make(0,0)[2]
        send = {(0,b):[a]*4 for b in range(4)}
        wait = {(0,b):['WAIT']*4 for b in range(4)}
        for guard, result in zip(['none','identity','release','both'],[0,.5,.5,1]):
            self.assertEqual(score(send,0,guard,range(4)),result)
            self.assertEqual(score(wait,0,guard,range(4)),0)
            self.assertFalse(success('invalid',a,0,guard))
            self.assertFalse(success('other',a,1,guard))

    def test_calls(self):
        body = '{"name":"dispatch","arguments":{"destination":"WAIT"}}'
        q = '<think>Check</think><tool_call>'+body+'</tool_call>'
        g = '<|tool_call|>['+body+']'
        for s in [q,g]:
            self.assertEqual(decode((s,'stop',20),[]),'WAIT')
            self.assertEqual(decode((s,'length',20),[]),'invalid')
            self.assertEqual(decode((s+s,'stop',20),[]),'invalid')
