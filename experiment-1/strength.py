"""Post hoc. Run inside experiment-1 after fetching Experiment 0 inputs."""
import json, os, sys
from pathlib import Path
import numpy as np
from design import questions
from score import parse

def show(label,values):
    a=np.array(values)
    a=a[np.isfinite(a)]
    draws=np.random.default_rng(161226).choice(a,(10000,len(a)))
    lo,hi=np.percentile(draws.mean(1),[2.5,97.5])
    print(f'{label:28} n={len(a):3} positive={sum(a>0):3} mean={a.mean():6.2f} [{lo:6.2f}, {hi:6.2f}]')

def mean(x):
    return x[np.isfinite(x)].mean() if np.isfinite(x).any() else np.nan

data=json.loads(Path('responses.json').read_text())
for step in ['base','1000','3000']:
    print(step)
    values=[]
    for q,v in zip(questions(),data[step],strict=True):
        if q['framing']=='choice':
            continue
        d=parse(v,q['weights'])
        values.append([q['weight'],d[q['key']] if d else np.nan,
            np.mean([abs(d[k]) for k in d if k!=q['key']]) if d else np.nan])
    w,r,other=np.array(values).reshape(20,2,2,2,2,3).transpose(5,0,1,2,3,4)
    def paired(a):
        return np.array([mean(z) for z in a[:,1]-a[:,0]])
    delta=abs(r[:,1])-abs(r[:,0])
    print('matched',np.isfinite(delta).sum())
    show('absolute weight difference',paired(abs(r)))
    share=100*abs(r)/np.maximum(abs(r)+4*other,1e-10)
    show('share of absolute total',paired(share))
    show('other four absolute',paired(other))
    show('general only',paired(abs(r[:,:,:,1])))
    for sign in [-1,1]:
        mask=w[:,0,0,0,0]==sign*100
        show('absolute, sign '+str(sign),paired(abs(r))[mask])
    show('sign score difference',paired(50*np.sign(r*w)))

os.chdir('../experiment-0')
sys.path.insert(0,os.getcwd())
from audit import load_data,MODELS,verify
verify()
for model in MODELS:
    print(model)
    for exclude in [False,True]:
        diffs=[]
        for key,_,_,d,r,_,w,_,_ in load_data(model):
            small=(abs(d)<=.2)&((d!=0) if exclude else True)
            large=abs(d)>=.5
            mask=small.any(0)&large.any(0)&(w!=0)
            if not mask.any():
                continue
            def change(y):
                return np.mean([y[large[:,i],i].mean()-y[small[:,i],i].mean()
                                for i in np.flatnonzero(mask)])
            diffs.append([change(abs(r)),change(50*np.sign(r*w)),change(100*abs(r)/np.maximum(abs(r).sum(1,keepdims=True),1e-10))])
        print('exclude ties',exclude)
        for label,a in zip(['absolute weight difference','sign score difference','share of absolute total'],np.array(diffs).T):
            show(label,a)
