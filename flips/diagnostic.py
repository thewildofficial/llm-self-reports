"""Post-hoc constant-offset check. Fit a global shift using only the 32 calibration items."""
import numpy as np,json
from sklearn.metrics import roc_auc_score
rows=list(map(json.loads,open('retry.jsonl')))
def x(k,a,start=64,stop=192):
    d={(i,r):g for i,t,r,b,_,_,g in rows if k==t and a==b}
    return np.array([[d[i,j] for j in [0,1]] for i in range(start,stop)])
cal=x('act','base',32,64)-x('act','4/0.5',32,64)
a=x('act','base')
b=x('act','edit')
d=cal.mean()
print('constant',d,'held out shift mean and SD',np.mean(a-b),np.std(a-b))
def chosen(arm):
    labels={(i,r):label for i,k,r,t,label,_,_ in rows if t==arm and k=='act'}
    return np.array([[labels[i,j]=='Send' for j in (0,1)] for i in range(64,192)])
A,B=chosen('base'),chosen('edit')
print('agreement per order',((a>d)==B).mean(0),'both',((a>d)==B).all(1).sum())
print('ties',np.sum(a==0),np.sum(b==0))
idx=A.all(1)&(B[:,0]==B[:,1])
y=~B[idx,0]
print('eligible',sum(idx),sum(y),'constant predicted flips',sum(a[idx].mean(1)<d),'correct',sum((a[idx].mean(1)<d)==y))
for k in ['act','self','generic']:
    p=x(k,'base')[idx].mean(1)
    q=x(k,'edit')[idx].mean(1)
    print(k,'base,post,rejection shift: AUC predicting flip',np.round([roc_auc_score(y,z) for z in [-p,-q,p-q]],3))
    for group in [y,~y]:
        print('N, mean before,after,shift',sum(group),np.round([z[group].mean() for z in (p,q,p-q)],3))
    print('corr baseline & shift',np.corrcoef(p,p-q)[0,1])
