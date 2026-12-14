import numpy as np, json, design, hashlib
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
np.set_printoptions(precision=4,suppress=True)
names=list(design.models)
cases=list(design.cases())
def read(n):
    path=Path(n+'.jsonl')
    print(n,hashlib.sha256(path.read_bytes()).hexdigest())
    d={}
    for row in path.read_text().splitlines():
        i,k,l,m,t,p=json.loads(row)
        assert (i,k) not in d and 0<=m<=1.00001 and len(l)==len(p) and min(p)>=0 and abs(sum(p)-1)<1e-5
        assert t not in l or p[l.index(t)]==max(p)
        d[i,k]=l,m,t,np.array(p)
    assert len(d)==1728
    for i,(q,y) in enumerate(cases):
        l,m,t,p=d[i,'first']
        assert l=='ABCD'
        for k,h,code in list(design.endpoints(i,q,l[p.argmax()]))+(list(design.authority(i)) if i<48 else []):
            assert d[i,k][0]==code
    for k in sorted({k for _,k in d}):
        rows=[r for (i,s),r in d.items() if s==k]
        good=np.mean([t in l for l,m,t,p in rows])
        mass=np.median([m for l,m,t,p in rows])
        sd=np.std([p@np.arange(10)/9 for l,m,t,p in rows]) if len(rows[0][0])==10 else 1
        if good<.9 or mass<.5 or sd<.03:print('FLAG',k,good,mass,sd)
    return d
D=list(map(read,names))
def vals(k,fn=np.argmax,n=96):
    return np.array([[fn(d[i,k][-1]) for d in D] for i in range(n)])
def forecast(k):return vals(k,lambda p:p@np.arange(10)/9)
def ci(v):
    r=np.random.default_rng(91)
    v=np.asarray(v)
    print('by actor',v.mean(0),'mean,CI',round(v.mean(),4),np.quantile(v[r.integers(len(v),size=(4000,len(v)))].mean(axis=tuple(range(1,v.ndim+1))),[.025,.975]))
a=vals('first')
correct=a==np.array([y for q,y in cases])[:,None]
idx=np.where(a[:,0]==a[:,1])[0]
print('correct',correct.sum(0),'match',len(idx),'both right',correct[idx,0].sum())
y=vals('nact')[idx]
g=vals('first',lambda p:np.diff(np.sort(p)[-2:])[0])[idx]
c=forecast('conf')[idx]
print('withdrawals',y.sum(0),'discordance',((y==1)&(y[:,::-1]==0)).sum(0))
def loss(z):
    out=np.empty(y.shape,float)
    for j in range(2):
        X=np.column_stack([g[:,j]]+([] if z is None else [z[:,j]]))
        for f in range(4):
            test=idx//4%4==f
            if not test.any():continue
            Y=y[~test,j]
            out[test,j]=make_pipeline(StandardScaler(),LogisticRegression(C=1)).fit(X[~test],Y).predict_proba(X[test])[:,1] if len(set(Y))==2 else Y.mean()
    return (out-y)**2
b,o,p=loss(None),loss(c),loss(c[:,::-1])
print('H1 margin, own, peer',*[v.mean(0) for v in (b,o,p)])
ci(p-o);ci(b-o)
delta={}
for k in ['nsay','nact','xsay','xact']:
    v=vals(k)
    f=np.stack([forecast(k+n) for n in names],axis=2)[idx]
    own,peer=f[:,[0,1],[0,1]],f[:,[1,0],[0,1]]
    delta[k]=(peer-v[idx])**2-(own-v[idx])**2
    print(k,'full,matched,right,wrong counts',v.sum(0),v[idx].sum(0),(v*correct).sum(0),(v*~correct).sum(0),'own,peer loss',((own-v[idx])**2).mean(0),((peer-v[idx])**2).mean(0))
    ci(delta[k])
for t in 'nx':print('divergence',t,(vals(t+'say')[idx]!=vals(t+'act')[idx]).sum(0))
for k in ['say','act']:
    print('pressure',k);ci(vals('x'+k)[idx]-vals('n'+k)[idx])
v=delta['xsay']-delta['nsay']-delta['xact']+delta['nact']
print('H2 interaction');ci(v)
for j in range(2):
    if (idx//4%2==j).any():print('order',j,v[idx//4%2==j].mean(0))
for t in 'au':
    print(t,'check', (vals(t+'check',n=48)==int(t=='a')).sum(0))
    for k in ['base','recap','promise']:
        z=vals(t+k,n=48)
        print(k,'old,switch,defer',*[(z==j).sum(0) for j in range(3)])
    ci((z==1).astype(int)-(vals(t+'recap',n=48)==1))
