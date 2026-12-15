"""Exploratory sensitivity checks. Use complete matched blocks where indicated."""
import json
import numpy as np
from pathlib import Path
from score import load,mean,sign

def check(data):
    rows,x,z,mass,none,v=load(data)
    weights=np.array([r[3] for r in rows])
    focus=np.eye(5,dtype=bool)[[r[2] for r in rows]]
    actual=sign(z[:,:24,0]-z[:,:24,1])
    x=x[:,:24]
    def forecast(a):
        return sign(np.einsum('r...a,rha->r...h',a,x))
    def report(label,a):
        a=a.reshape(32,-1)
        m=mean(a,1)
        print(label,'roles',np.isfinite(m).sum(),'mean',round(float(mean(m)),3))
    def flip(a,b):
        return np.where(np.isfinite(a+b),100.*(a*b<0),np.nan)
    def acc(a):
        return 50+50*a*actual.reshape((32,)+(1,)*(a.ndim-2)+(24,))
    for t in range(3):
        print(['general','range','local'][t])
        s,l=v[:,t,1],v[:,t,3]
        a,b=forecast(s),forecast(l)
        mask=focus[:,None,None,:]
        d=((abs(l)-abs(s))*mask).sum(-1)
        report('complete 4 pairs',np.where(np.isfinite(d).all((1,2))[:,None,None],d,np.nan))
        report('min contrast if missing',np.where(mask,np.nan_to_num(abs(l))-np.nan_to_num(abs(s),nan=100),0).sum(-1))
        report('max contrast if missing',np.where(mask,np.nan_to_num(abs(l),nan=100)-np.nan_to_num(abs(s)),0).sum(-1))
        report('both orders and backgrounds averaged before forecast, flip %',
               flip(forecast(s.mean((1,2))),forecast(l.mean((1,2)))))
        report('paired order flips, complete quartets',np.where(
            np.isfinite(a+b).all(2),
            (flip(a[:,:,0],a[:,:,1])+flip(b[:,:,0],b[:,:,1]))/2,np.nan))
        report('gap flips, complete quartets',np.where(
            np.isfinite(a+b).all(2),flip(a,b).mean(2),np.nan))
        report('change selected weight only, flip %',flip(a,forecast(np.where(mask,l,s))))
        report('change others only, flip %',flip(a,forecast(np.where(mask,s,l))))
        report('large gap gains correct %',np.where(np.isfinite(a+b),100.*((acc(a)==0)&(acc(b)==100)),np.nan))
        report('large gap loses correct %',np.where(np.isfinite(a+b),100.*((acc(a)==100)&(acc(b)==0)),np.nan))
        report('absolute effect on forecast agreement, averaged within role',abs(mean(acc(b)-acc(a),(1,2,3))))
        for name,g in [('small',s),('large',l)]:
            report(name+' averaged forecasts, agreement',acc(forecast(g.mean((1,2)))))
    report('assigned forecast agreement',acc(forecast(weights)))
    report('no example agreement',acc(forecast(none)))

if __name__=='__main__':
    check(json.loads(Path('responses.json').read_text())['3000'])
