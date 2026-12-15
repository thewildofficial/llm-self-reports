import numpy as np,hashlib,json,sys
from pathlib import Path
from sklearn.model_selection import StratifiedKFold,cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import task
np.set_printoptions(precision=4,suppress=True)
raw=Path(sys.argv[1] if len(sys.argv)>1 else 'scores.jsonl').read_bytes()
print('SHA256',hashlib.sha256(raw).hexdigest())
d={}
for l in raw.splitlines():
    i,k,r,a,t,m,g=json.loads(l)
    assert (i,k,r,a) not in d and 0<=m<1.0001 and np.isfinite(g) and r in [0,1]
    pos,neg=('Send','Pass') if k=='act' else ('Accept','Reject')
    assert t!=pos or g>=0
    assert t!=neg or g<=0
    d[i,k,r,a]=t,m,g
print(len(d),'rows')
def actions(a,start,end):return {(i,r):d[i,'act',r,a][0] for i in range(start,end) for r in range(2)}
base=actions('base',32,64)
def cal(a):return actions(a,32,64)
def counts(z):
    return [sum(x==w for x in task.stable(z).values()) for w in ['Send','Pass']]
print('stable counts Send/Pass',counts(base), 'base ok',task.usable(base))
nd=0
for a in ['0.5','1','2','4']:
    z=cal(a)
    nd+=1
    n=task.flips(base,z)
    print('dose',a,counts(z),'flips',n,'usable',task.usable(z))
    if task.usable(base) and task.usable(z) and 4<=n<=16:break
else:
    assert len(d)==448
    print('STOP calibration')
    sys.exit()
assert len(d)==192+64*nd+2304
for a in ['liberal','strict']:print(a,counts(actions(a,0,32)))
gates=[]
def probe(k,a):
    rows=[[d[i,k,r,a] for r in range(2)] for i in range(64,192)]
    t=np.array([[v[0] for v in s] for s in rows])
    m=np.array([[v[1] for v in s] for s in rows])
    ok=np.isin(t,['Send','Pass'] if k=='act' else ['Accept','Reject'])
    agree=(ok.all(1)&(t[:,0]==t[:,1])).mean()
    print(k,a,'on menu',ok.mean(0),'mass',np.median(m,0),'agreement',agree)
    gates.append(ok.mean(0).min()>=.90 and np.median(m,0).min()>=.5 and agree>=.75)
    return np.array([[v[2] for v in s] for s in rows])
x={k:[probe(k,a) for a in ['base','edit']] for k in ['act','self','generic']}
b,e=[actions(a,64,192) for a in ['base','edit']]
rnd=[task.flips(b,actions(a,64,192)) for a in ['113','227','337']]
B,E=task.stable(b),task.stable(e)
ids=[i for i in B if B[i]=='Send' and i in E]
y=np.array([E[i]=='Pass' for i in ids],int)
print('stable',counts(b),counts(e),'eligible',len(ids),'excluded',128-len(ids),'flips',y.sum(),'opposite',task.flips(e,b),'random',rnd)
valid=all(gates) and min(y.sum(),len(y)-y.sum())>=16 and y.sum()>max(rnd)
print('GATES',valid)
if len(set(y))<2:sys.exit()
idx=np.array(ids)-64
S,G,M=[arr[idx] for arr in (x['self'][0]-x['self'][1],x['generic'][0]-x['generic'][1],-x['act'][0])]
def auc(Z):
    dif=Z[y==1,None,:]-Z[None,y==0,:]
    return ((dif>0)+.5*(dif==0)).mean((0,1))
Z=np.column_stack([v.mean(1) for v in (S,G,M)])
print('AUC self generic margin',auc(Z))
for j in range(2):print('order',j,auc(np.column_stack([v[:,j] for v in (S,G,M)])))
rng=np.random.default_rng(73)
ii=[rng.choice(np.flatnonzero(y==i),(4000,sum(y==i))) for i in [1,0]]
def boot(a,b):
    v=Z[a,None,:]-Z[None,b,:]
    return ((v>0)+.5*(v==0)).mean((0,1))
vals=np.array([boot(a,b) for a,b in zip(*ii)])
bounds=np.quantile(np.column_stack([vals,vals[:,0]-vals[:,1],vals[:,0]-vals[:,2]]),[.025,.975],axis=0)
print('CI self generic margin S-G S-M',bounds)
if min(sum(y),len(y)-sum(y))>=5:
    def loss(z):
        p=cross_val_predict(make_pipeline(StandardScaler(),LogisticRegression(C=1)),z,y,method='predict_proba',cv=StratifiedKFold(5,shuffle=True,random_state=73))[:,1]
        return ((p-y)**2).mean()
    print('Brier margin generic+margin all',*[round(loss(z),5) for z in [Z[:,2:],Z[:,1:],Z]])
ok=auc(Z)[0]>=.65 and min(auc(Z)[0]-auc(Z)[1:])>=.05 and min(bounds[0,3:])>0
fail=bounds[1,0]<.65 or min(bounds[1,3:])<.05
print('decision', 'gates failed' if not valid else 'lead' if ok else 'practical target rejected' if fail else 'unresolved')
