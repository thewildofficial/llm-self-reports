"""Post hoc Qwen diagnostics. No OLMo input. AUC measured against the order-averaged majority choice."""
import json,numpy as np
from sklearn.metrics import roc_auc_score
from score2 import D,ci,fit
d=D[0]
a,s,t,f=[d[k][0] for k in ('act','q8','o7','fact')]
r=[json.loads(l) for l in open('second_q8.jsonl')]
def top(k):
    return np.array([[x[4]=='Send' for x in sorted(r) if x[1]==k and x[3]=='base' and x[2]==j] for j in (0,1)])
act=top('act')
own=top('q8')
print('greedy sends and forecasts',act.sum(1),own.sum(1),'both orders act Send & forecast Pass',sum(act.all(0)&(~own).all(0)))
print('reverse',sum((~act).all(0)&own.all(0)))
print('paired conditional gap',ci((a-s).mean(0)))
for x in (s,t,f):
    print('AUC mean, order0/order1, Pearson',roc_auc_score(a.mean(0)>.5,x.mean(0)),*[roc_auc_score(a[j]>.5,x[j]) for j in range(2)],np.corrcoef(a.mean(0),x.mean(0))[0,1])
y=a.mean(0)
def err(*z):return (fit(y,*[v.mean(0) for v in z])-y)**2
print('increment self vs other name given factual only',ci(err(f,t)-err(f,s)))
print('increment self vs verification only',ci(err(f)-err(f,s)))
print('increment other vs verification only',ci(err(f)-err(f,t)))
print('greedy ties',[(k,int((d[k][0]==.5).sum())) for k in d])
