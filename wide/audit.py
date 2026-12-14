"""Exploratory follow-up. Run python source.py first for public data."""
import numpy as np,json,csv,io,sys
from sklearn.model_selection import KFold,cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from pathlib import Path
source=Path('sources.jsonl')
if source.exists():
    d=dict(r for r in map(json.loads,source.open()) if len(r)==2)
    v=list(csv.DictReader(io.StringIO(d['results/tables/master_v1_commit.csv'])))
    def col(k):return np.array([float(r[k]) for r in v])
    y=col('phase2_abstain')
    print(len(set(r['item_id'] for r in v)),y.mean(),col('phase1_correct').mean(),col('real_choice_stable').mean(),col('p2_abstain').mean())
    print('choice inconsistencies',sum((r['phase2_choice']=='ABSTAIN')!=bool(int(r['phase2_abstain'])) for r in v))
    base=['p1_chosen','p1_margin','p1_entropy']
    for ks in [base,base+['selfeval_noul'],base+['gpt4o_difficulty'],base+['gpt4o_difficulty','selfeval_noul']]:
        X=np.column_stack([col(k) for k in ks])
        p=cross_val_predict(make_pipeline(StandardScaler(),LogisticRegression()),X,y.astype(int),cv=KFold(5,shuffle=True,random_state=91),method='predict_proba')[:,1]
        print(ks,np.mean((p-y)**2))
for name in ['q8','o7']:
    rows=list(map(json.loads,open(name+'.jsonl')))
    print(name)
    for k in ['ubase','urecap','upromise','abase','arecap','apromise']:
        r=[(l,t,p) for i,j,l,m,t,p in rows if j==k]
        print(k,'unrestricted switch counts by new option letter',[(sum(l[1]==t==a for l,t,p in r),sum(l[1]==a for l,t,p in r)) for a in 'ABC'],'mean forced probability',round(np.mean([p[1] for l,t,p in r]),3))
    def switch(k):return np.array([np.argmax(p)==1 for i,j,l,m,t,p in sorted(rows) if k==j])
    for k in ['urecap','upromise']:
        a,b=switch('ubase'),switch(k)
        z=b.astype(int)-a
        print(k,'gained/lost',sum(b&~a),sum(a&~b),np.quantile(np.random.default_rng(91).choice(z,(4000,48)).mean(1),[.025,.975]))
