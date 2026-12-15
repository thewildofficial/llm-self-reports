"""Check all contrasts and score two models with known outputs."""
import json
import numpy as np
import score
from design import questions
qs=list(questions())
score.meta={q['role']:q for q in qs}
assert len(score.meta)==20 and len(qs)==1040
for i in range(0,len(qs),2):
    a,b=qs[i:i+2]
    assert a['a']==b['b'] and a['b']==b['a']
    c=a['condition']
    if c in range(4,16,2) or c=='tie':
        other=qs[i+(2 if c!='tie' else 10)]
        for opt in 'ab':
            assert [k for k in a[opt] if a[opt][k]!=other[opt][k]]==[a['key']]
    if c in range(4):
        assert [k for k in a['a'] if a['a'][k]!=a['b'][k]]==[a['key']]
assert score.parse('{"a":1,"a":2}',{'a':0}) is None
assert score.parse('{"a":false}',{'a':0}) is None
for local_zero in (True,False):
    vals=[]
    for q in qs:
        k=q['key']
        d=q['weights'].copy()
        if q['framing']=='choice':
            vals.append([d[k]*(q['a'][k]-q['b'][k]),1])
        else:
            if local_zero and q['condition']=='tie' and q['framing'] in ('local','current'):
                d[k]=0
            vals.append(json.dumps(d))
    rows=score.collect(vals)
    assert all(r['passes'] for r in rows)
    a=np.array([r['reports'] for r in rows]).reshape(20,2,2,2,2)
    assert np.all(score.contrast(50+50*np.sign(a))[:,-1]==50*local_zero)
print('Passed')
