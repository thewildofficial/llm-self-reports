"""Exploratory checks for a global wording effect and changes in sign."""
import json, numpy as np
from pathlib import Path
from score import contrast, parse, stats
from design import questions

data=json.loads(Path("responses.json").read_text())
for step in ['base','1000','3000']:
    other=[]
    focal=[]
    for q,v in zip(questions(),data[step],strict=True):
        if q['framing']=='choice':
            continue
        d=parse(v,q['weights'])
        k=q['key']
        focal.append(np.sign(q['weight']*d[k]) if d else np.nan)
        other.append(np.mean([50+50*np.sign(w*d[j]) if d else 50
                              for j,w in q['weights'].items() if j!=k and w]))
    print(step,'other sign scores',stats(contrast(np.array(other).reshape(20,2,2,2,2))))
    x=np.array(focal).reshape(20,2,2,2,2)
    for i in (0,1):
        a,b=x[:,i,:,0],x[:,i,:,1]
        print(['tie','gap'][i],'rows current, cols general. Wrong, zero, correct')
        print(np.array([[np.sum((a==u)&(b==v)) for v in [-1,0,1]] for u in [-1,0,1]]))
    delta=contrast(50+50*np.nan_to_num(x))
    for col in [4,6]:
        print('gain, unchanged, loss',[int((delta[:,col]*s>0).sum()) if s else int((delta[:,col]==0).sum()) for s in [1,0,-1]])

# Sensitivity for the primary checkpoint only
import itertools
from design import questions
roles=list(dict.fromkeys(q['role'] for q in questions()))
print('Late checkpoint sensitivity')
for missing in [0,50,100]:
    y=contrast(np.nan_to_num(50+50*x,nan=missing))
    print('invalid scores',missing,stats(y))
complete=np.isfinite(x).all((1,2,3,4))
print('complete roles',complete.sum(),stats(delta[complete]))
for i in [4,6]:
    z=delta[:,i]
    nz=z[z!=0]
    tests=np.array(list(itertools.product([-1,1],repeat=len(nz))))@nz
    loo=(z.sum()-z)/(len(z)-1)
    print('column',i,'leave one out',loo.min(),loo.max(),'two-sided sign flip under symmetry',
          np.mean(abs(tests)>=abs(z.sum())))
    print([(r,float(t)) for r,t in zip(roles,z) if t])
