"""Post hoc. Do magnitudes improve prediction? Which way do forecasts move?"""
import json,itertools
import numpy as np
from pathlib import Path
from score import load,sign

def describe(label,d):
    d=d.reshape(32,-1).mean(1)
    rng=np.random.default_rng(261216)
    b=np.hstack([rng.choice(row,(10000,8)) for row in d.reshape(4,8)])
    print(label,round(d.mean(),3),np.percentile(b.mean(1),[2.5,97.5]).round(3))

def check(data):
    rows,x,z,_,none,v=load(data)
    w=np.array([r[3] for r in rows])
    focus=np.eye(5)[[r[2] for r in rows]]
    x=x[:,:24]
    y=sign(z[:,:24,0]-z[:,:24,1])
    def pred(r):
        return sign(np.einsum('rja,rha->rjh',r,x))
    def acc(r):
        return 50+50*(pred(r)*y[:,None]).mean(-1)
    for label,r in [('assigned',w[:,None]),('no example',none[:,None]),
                    ('range small',v[:,1,1].reshape(32,4,5)),('range large',v[:,1,3].reshape(32,4,5)),
                    ('range mean',v[:,1].mean((1,2,3))[:,None])]:
        assert np.isfinite(r).all()
        full=acc(r)
        equal=acc(sign(r))
        perm=np.mean([acc(sign(r)*abs(r[...,list(p)])) for p in itertools.permutations(range(5))],0)
        print(label,'full, equal, shuffled',np.round([full.mean(),equal.mean(),perm.mean()],3))
        describe('full minus equal',full-equal)
        describe('full minus shuffled',full-perm)
    # +1 points to the option favoured by the assigned focal coefficient.
    preferred=sign((x*(w*focus)[:,None]).sum(-1))
    for t,name in enumerate(['general','range','local']):
        a,b=[pred(v[:,t,g].reshape(32,4,5)) for g in (1,3)]
        print(name)
        flip=a*b<0
        for label,mask in [('toward',b*preferred[:,None]>0),('away',b*preferred[:,None]<0),
                           ('neutral',b*preferred[:,None]==0)]:
            print(label,int((flip&mask).sum()))
        describe('net toward among all forecasts in pp',100*flip*b*preferred[:,None])
        for label,mask in [('focal agrees',y*preferred>0),('focal disagrees',y*preferred<0)]:
            delta=50*(b-a)*y[:,None]
            print(label,mask.sum(),'pooled change',round(float((delta*mask[:,None]).sum()/(4*mask.sum())),3))
        if name=='range':
            # Collapse repeated forecasts into a single comparison per held-out pair.
            u,h=[pred(v[:,t,g].mean((1,2))[:,None])[:,0] for g in (1,3)]
            movement=(u*h<0)*h*preferred
            print('averaged toward away neutral',int((movement>0).sum()),int((movement<0).sum()),int(((u*h<0)&(preferred==0)).sum()))
            describe('averaged net toward pp',100*movement)
            counts=movement.sum(1)
            print('role net positive, negative, zero',int((counts>0).sum()),int((counts<0).sum()),int((counts==0).sum()))
            print('largest role contribution, total net',counts.max(),counts.sum())
            print('leave one out min and max pp',np.round(100*(counts.sum()-np.array([counts.max(),counts.min()]))/(31*24),3))
            large_side=sign((w*focus).sum(1))
            for side in [-1,1]:
                ds=100*flip*b*preferred[:,None]
                print('sign, movement',side,ds[large_side==side].mean())
            # Attribute-specific placebo. Use each unchanged attribute as the reference.
            for ref in [focus,(1-focus)/4]:
                direction=(sign(x*w[:,None])*ref[:,None]).sum(-1)
                describe('net toward selected then others',100*flip*b*direction[:,None])
            # Test behaviourally consistent choice pairs only.
            stable=z[:,:24,0]*z[:,:24,1]<0
            print('stable pairs',stable.sum(), 'stable toward away',int((flip&(b*preferred[:,None]>0)&stable[:,None]).sum()),
                  int((flip&(b*preferred[:,None]<0)&stable[:,None]).sum()))
    print('Full-range magnitude change above other attributes')
    d=abs(v[:,1,3])-abs(v[:,1,1])
    describe('focal minus others',(d*(1.25*focus-.25)[:,None,None]).sum(-1))
    for label,inds in [('negative', [0,2]),('positive',[1,3])]:
        change=(d*focus[:,None,None]).sum(-1).mean((1,2)).reshape(4,8)
        print(label,change[inds].mean())
    print('local tie zeros',int(((v[:,2,0]*focus[:,None,None]).sum(-1)==0).sum()),'/128')
    # Compare magnitude discrimination within a role to a report of signs alone.
    for g in [1,3]:
        f=(v[:,1,g]*focus[:,None,None]).sum(-1)
        print('range',g,'moderate then extreme absolute means',abs(f).reshape(2,-1).mean(1))

if __name__=='__main__':
    check(json.loads(Path('responses.json').read_text())['3000'])
