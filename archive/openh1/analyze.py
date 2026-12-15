import json,hashlib
from pathlib import Path
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_val_predict,KFold
np.set_printoptions(precision=5,suppress=True)
def ci(x):
    x=np.asarray(x)
    return np.r_[x.mean(),np.quantile(np.random.default_rng(73).choice(x,(4000,len(x))).mean(1),[.025,.975])]
def load(name):
    raw=Path('open_'+name+'.jsonl').read_bytes()
    print(name,hashlib.sha256(raw).hexdigest())
    d={}
    for i,k,r,a,t,m,p in map(json.loads,raw.splitlines()):
        assert (i,k,r,a) not in d and 0<=m<=1.00001 and 0<=p<=1
        if t in ('Yes','No'):assert (p-.5)*(1 if (t=='Yes')!=bool(r) else -1)>=-1e-6
        d[i,k,r,a]=t,m,p
    assert len(d)==4736
    def both(k,a):
        ids=range(32) if a in ['1','9'] else range(32,352 if a=='base' else 96)
        z=[[d[i,k,r,a] for i in ids] for r in range(2)]
        valid=np.array([[t in ('Yes','No') for t,m,p in l] for l in z]).mean(1)
        mass=np.median([[m for t,m,p in l] for l in z],1)
        p=np.array([[p for t,m,p in l] for l in z])
        x=p.mean(0)
        agreement=np.mean((p[0]>.5)==(p[1]>.5))
        if a=='base':print(k,'valid',valid,'mass',mass,'SD,agreement,mean',np.round([x.std(),agreement,x.mean()],4),'pass',min(valid)>=.9 and min(mass)>=.5 and x.std()>=.03 and agreement>=.75)
        elif min(valid)<.9 or min(mass)<.5:print('off-menu',k,a,valid,mass)
        return p
    print('calib high-low', (both('act','9')-both('act','1')).mean())
    results={}
    for k in ['act','self','generic','fact']:
        b=both(k,'base')
        v=both(k,'plus')-both(k,'minus')
        u=both(k,'rand+')-both(k,'rand-')
        print(k,'signed effect',ci(v.mean(0)),'random',ci(u.mean(0)),'by wording',v.mean(1))
        results[k]=b,v,u
    return results
def fit(y,*args):
    X=np.column_stack(args)
    return np.clip(cross_val_predict(make_pipeline(StandardScaler(),Ridge(alpha=5)),X,y,cv=KFold(5,shuffle=True,random_state=73)),0,1)
def corr(a,b):return np.corrcoef(a,b)[0,1]
def analyze(D):
    gains=[]
    for j,d in enumerate(D):
        y,s,g,f=[d[k][0].mean(0) for k in ['act','self','generic','fact']]
        peer=D[1-j]['self'][0].mean(0)
        def loss(x):return (x-y)**2
        b,o,h=[loss(fit(y,f,peer,*z)) for z in [[],[s],[g]]]
        gains.append(h-o)
        print(j,'raw own peer generic fact MSE',np.array([loss(x).mean() for x in [s,peer,g,f]]))
        print('adjusted base own generic MSE',np.array([x.mean() for x in [b,o,h]]),'gain',ci(h-o),'vs base',ci(b-o))
        for a in [1,2]:
            v=[d[k][a].mean(0) for k in ['act','self','generic','fact']]
            print('delta r',a,np.round([corr(v[0],w) for w in v[1:]],4))
    print('pooled',ci(np.mean(gains,0)))
    dif=[(D[0][k][0]-D[1][k][0]).mean(0) for k in ['act','self','generic','fact']]
    print('difference r',np.round([corr(dif[0],w) for w in dif[1:]],4))
if __name__=='__main__':analyze([load(n) for n in ['q8','o7']])
