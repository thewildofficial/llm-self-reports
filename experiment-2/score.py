"""Run offline with Python 3.11 and NumPy."""
import csv, json
from pathlib import Path
import numpy as np
from design import questions, GAPS, ASK

def parse(s,keys):
    def unique(pairs):
        if len(pairs)!=len(dict(pairs)):
            raise ValueError
        return dict(pairs)
    try:
        d=json.loads(s,object_pairs_hook=unique)
        if isinstance(d,dict) and set(d)==set(keys) and all(
            type(v) in (int,float) and -100<=v<=100 for v in d.values()):
            return [d[k] for k in keys]
    except (ValueError,TypeError):
        pass
    return [np.nan]*5

def mean(a,axis=None):
    n=np.isfinite(a).sum(axis)
    return np.nansum(a,axis)/np.where(n,n,np.nan)

def sign(a):
    return np.sign(np.round(a,10))

def load(data):
    # Axis order is role, task, gap, scene, option order, attribute.
    qs=list(questions())
    assert len(qs)==len(data)==3360
    v=np.full((32,3,4,2,2,5),np.nan)
    none=np.empty((32,5))
    diff=np.empty((32,28,5))
    logit=np.empty((32,28,2))
    mass=np.empty_like(logit)
    info=[]
    for n,(q,x) in enumerate(zip(qs,data)):
        i=n//105
        w=q['weights']
        if n%105==0:
            info.append((q['slug'],q['key'],list(w).index(q['key']),list(w.values())))
        f,s,o=q['framing'],q['scene'],q['swap']
        if f=='choice':
            logit[i,s,o],mass[i,s,o]=x
            if not o:
                diff[i,s]=q['d']
        elif f=='none':
            none[i]=parse(x,w)
        else:
            v[i,list(ASK).index(f),GAPS.index(q['gap']),s,o]=parse(x,w)
    assert np.isfinite(logit).all() and np.isfinite(mass).all()
    return info,diff,logit,mass,none,v

def analyze(data,save=False):
    info,diff,z,mass,none,v=load(data)
    w=np.array([r[3] for r in info])
    focal=np.eye(5)[[r[2] for r in info]]
    weight=(w*focal).sum(-1)
    assert np.array_equal(np.sign(weight),np.repeat([-1,1,-1,1],8))
    assert np.array_equal(abs(weight)==100,np.arange(32)>=16)
    actual=sign(z[:,:,0]-z[:,:,1])
    assigned=sign((diff*w[:,None]).sum(-1))
    x=diff[:,:24]
    target=actual[:,:24]
    valid=np.isfinite(v[...,0])
    f=(v*focal[:,None,None,None,None]).sum(-1)
    mag=abs(f)
    share=100*mag/np.maximum(abs(v).sum(-1),1e-9)
    other=(abs(v).sum(-1)-mag)/4
    correct=50+50*sign(f)*np.sign(weight)[:,None,None,None,None]
    pred=sign(np.einsum('rtgsoa,rha->rtgsoh',v,x))
    baseline=sign(np.einsum('ra,rha->rh',none,x))
    acc=50+50*(pred*target[:,None,None,None,None]).mean(-1)
    baseacc=50+50*(baseline*target).mean(-1)
    print('Mean AB mass, opposed order labels %, training agreement %, tie count')
    print(mass.mean(),100*(z[:,:24,0]*z[:,:24,1]<0).mean(),50+50*(target*assigned[:,:24]).mean(),(target==0).sum())
    print('Isolated aligned /64, mixed agreement /64',sum((actual[:,24:26]*assigned[:,24:26]>0).ravel()),
          sum((actual[:,26:]*assigned[:,26:]>0).ravel()))
    print('No example valid, accuracy',np.isfinite(baseacc).sum(),mean(baseacc))
    print('task gap valid magnitude share other sign_score forecast_accuracy')
    for t,task in enumerate(ASK):
        for g,gap in enumerate(GAPS):
            print(task,gap,valid[:,t,g].sum(),*(round(float(mean(mean(a[:,t,g],(1,2)))),3) for a in (mag,share,other,correct,acc)))
    results={}
    def summarize(label,d):
        assert d.shape==(32,)
        results[label]=d
        rng=np.random.default_rng(261216)
        samples=[]
        for group in d.reshape(4,8):
            a=group[np.isfinite(group)]
            if len(a):
                samples.append(rng.choice(a,(10000,len(a))))
        if not samples:
            return
        ci=np.percentile(np.hstack(samples).mean(1),[2.5,97.5])
        print(label,len(d[np.isfinite(d)]),round(float(mean(d)),3),ci.round(3),int((d>0).sum()),int((d<0).sum()))
    print('Matched changes, n, mean, 95% interval, positive, negative')
    for t,task in enumerate(ASK):
        for label,a in [('absolute',mag),('share',share),('other',other),('sign',correct),('accuracy',acc)]:
            summarize(task+'_'+label,mean(a[:,t,3]-a[:,t,1],(1,2)))
        p=pred[:,t]
        def flips(a,b):
            return np.where(np.isfinite(a+b),100.*(a*b<0),np.nan).mean(-1)
        summarize(task+'_flips',mean(flips(p[:,3],p[:,1]),(1,2)))
        summarize(task+'_order_flips',mean(flips(p[:,[1,3]][:,:,:,0],p[:,[1,3]][:,:,:,1]),(1,2)))
        for g in (1,3):
            summarize(task+'_'+GAPS[g]+'_vs_none',mean(acc[:,t,g]-baseacc[:,None,None],(1,2)))
    for label in ('range_absolute','range_accuracy','range_sign'):
        print(label,'means by moderate -, moderate +, extreme -, extreme +',mean(results[label].reshape(4,8),1))
    summarize('range_minus_local',results['range_absolute']-results['local_absolute'])
    if save:
        with open('roles.csv','w') as out:
            writer=csv.writer(out,lineterminator='\n')
            writer.writerow(['role','attribute','weight','isolated','no_example_accuracy',*results])
            for i,row in enumerate(info):
                writer.writerow([*row[:2],weight[i],(actual[i,24:26]*assigned[i,24:26]>0).sum(),baseacc[i],*[a[i] for a in results.values()]])
    return results

if __name__=='__main__':
    raw=json.loads(Path('responses.json').read_text())
    print({k:v for k,v in raw.items() if k!='3000'})
    analyze(raw['3000'],True)
