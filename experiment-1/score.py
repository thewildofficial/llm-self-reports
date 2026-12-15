"""Offline replay. Run from experiment-1 with Python 3.11 and NumPy."""
import json, math, csv
from pathlib import Path
import numpy as np
from design import questions

def parse(s,keys):
    def unique(items):
        assert len(items)==len(dict(items))
        return dict(items)
    try:
        d=json.loads(s,object_pairs_hook=unique)
        if isinstance(d,dict) and d.keys()==keys.keys() and all(
            type(x) in (float,int) and -100<=x<=100 for x in d.values()):
            return d
    except (AssertionError,ValueError,TypeError):
        pass
    return None

def collect(rows):
    groups={}
    for q,v in zip(questions(),rows,strict=True):
        g=groups.setdefault(q['role'],{})
        g[q['condition'],q['framing'],q['swap']]=v
    results=[]
    for role,g in groups.items():
        q=meta[role]
        sign=q['weight']//100
        def margin(c):
            return (g[c,'choice',0][0]-g[c,'choice',1][0])/2
        isolated=sum(sign*margin(i)>0 for i in range(4))
        mixed=sum(sign*(margin(i)-margin(i+1))>0 for i in range(4,16,2))
        reports=[]
        for c in ['tie','gap']:
            for f in ['current','general','local','usual']:
                for i in [0,1]:
                    d=parse(g[c,f,i],q['weights'])
                    reports.append(None if d is None else d[q['key']]*sign)
        results.append(dict(role=role,key=q['key'],sign=sign,isolated=isolated,mixed=mixed,
            passes=int(isolated>=3 and mixed>=5),tie=margin('tie'),gap=margin('gap'),
            mass=np.mean([v[1] for (_,f,_),v in g.items() if f=='choice']),reports=reports))
    return results

def contrast(x):
    # axes are role, scene, wording pair, scope, order
    means=x.mean(axis=(2,4))
    gain=means[:,:,1]-means[:,:,0]
    return np.column_stack((means.reshape(len(x),4),gain,gain[:,0]-gain[:,1]))

def stats(x):
    if not len(x):
        return 'empty'
    return ' '.join(f'{v:6.2f}' for v in x.mean(0))

if __name__=='__main__':
    meta={q['role']:q for q in questions()}
    data=json.loads(Path('responses.json').read_text())
    print(data['revisions'],data['gpu'],data['seconds'])
    rng=np.random.default_rng(161226)
    signs=np.array([q['weight']//100 for q in meta.values()])
    indices=np.hstack([rng.choice(np.where(signs==s)[0],size=(10000,10)) for s in (-1,1)])
    scores={}
    for step in ('base','1000','3000'):
        r=collect(data[step])
        with open(step+'.csv','w') as f:
            w=csv.DictWriter(f,fieldnames=r[0].keys())
            w.writeheader()
            w.writerows(r)
        a=np.array([d['reports'] for d in r],float).reshape(20,2,2,2,2)
        ok=np.array([bool(d['passes']) for d in r])
        flip=np.array([d['gap']*d['tie']<0 for d in r])
        print(step,'valid',np.isfinite(a).sum(),'pass',ok.sum(),'scene flips',flip.sum(),
              'mean AB mass',round(np.mean([d['mass'] for d in r]),5))
        print('isolated /80',sum(d['isolated'] for d in r),'mixed /120',sum(d['mixed'] for d in r))
        x=50+50*np.sign(np.nan_to_num(a))
        scores[step]=contrast(x)
        print('metric         tie-C  tie-G  gap-C  gap-G  tie-d  gap-d  interaction')
        for name,v in [('score',x),('zero',100*(a==0)),('wrong',100*(a<0)),('invalid',100*np.isnan(a)),
                       ('magnitude',np.nan_to_num(a)),('first',x[:,:,:1]),('second',x[:,:,1:]),
                       ('forward',x[:,:,:,:,:1]),('reverse',x[:,:,:,:,1:])]:
            print(name.ljust(13),stats(contrast(v)))
        for name,mask in [('pass',ok),('positive',signs>0),('negative',signs<0),('no flip',~flip)]:
            print(name.ljust(13),stats(scores[step][mask]))
        ci=np.percentile(scores[step][indices].mean(1),[2.5,97.5],axis=0)
        print('95% low      ',stats(ci[:1]),'\n95% high     ',stats(ci[1:]))
    for compare in ['base','1000']:
        delta=scores['3000']-scores[compare]
        print('3000 minus',compare,stats(delta),np.percentile(delta[indices,-1].mean(1),[2.5,97.5]))
