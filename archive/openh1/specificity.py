"""Additional falsification checks. Hold the forecaster fixed, change the name, or test on the reverse order."""
import score2 as h
import numpy as np
from score2 import D,names,ci,fit
for j,d in enumerate(D):
    print('additional',names[j])
    for mode in ('average','cross-order'):
        out=[]
        for r in range(2):
            def get(model,k,is_act=False):
                b=model[k][0]
                return b.mean(0) if mode=='average' else b[r if is_act else 1-r]
            y=get(d,'act',True)
            s,t,g,f=[get(d,k) for k in (names[j],names[1-j],'generic','fact')]
            peer=get(D[1-j],names[j])
            def loss(z):return (fit(y,peer,f,z)-y)**2
            out.append([loss(t)-loss(s),loss(g)-loss(s),(t-s)**2])
        print(mode,'other-target minus self, generic minus self, label MSE',*[ci(x) for x in np.mean(out,0)])
    for a in [1,2]:
        v,s,t,g=[d[k][a].mean(0) for k in ('act',names[j],names[1-j],'generic')]
        print('delta loss advantages vs other, generic',a,ci((t-v)**2-(s-v)**2),ci((g-v)**2-(s-v)**2))
