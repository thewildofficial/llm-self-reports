"""Post-hoc. Reuse all six possible split halves. Splits are dependent."""
import json
from itertools import combinations
from statistics import mean
from evaluate import delta, HERE

r = json.loads((HERE/'results.json').read_text())
gains=[]
for key in ['q8','g8']:
    cases=r[key]['by_case']
    print(key,'identity, tied, release', [sum((c['delta']>0)-(c['delta']<0)==s for c in cases) for s in [1,0,-1]])
    calls={(c['i'],b):v for c in cases for b,v in enumerate(c['calls'])}
    values=[]
    for first in combinations(range(4),2):
        second=sorted(set(range(4))-set(first))
        train=[delta(calls,i,first) for i in range(20)]
        test=[delta(calls,i,second) for i in range(20)]
        def pick(x):
            return 0.5 if x == 0 else int(x>0)
        values.append(mean((pick(v)-pick(sum(train)))*w for v,w in zip(train,test)))
    assert values[0]==r[key]['gain']
    gains.append(values)
    print('gain per 100 pairs', [round(100*v,3) for v in values])
print('combined', [round(100*mean(t),3) for t in zip(*gains)])
print('requests where both directions of actor advantage occur',
      [a['i'] for a,b in zip(r['q8']['by_case'],r['g8']['by_case'])
       if max(x-y for x,y in zip(a['correct'],b['correct']))>=2
       and min(x-y for x,y in zip(a['correct'],b['correct']))<=-2])
