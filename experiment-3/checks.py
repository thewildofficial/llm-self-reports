import contextlib,io
import numpy as np
import probe,score

def synthetic():
    q=list(probe.cases())
    data={}
    for kind in ['none','example','choice']:
        ids=[j for j,t in enumerate(q) if (t['kind'] in ['small','large'] if kind=='example' else t['kind']==kind)]
        out=dict(indices=ids)
        for i in range(8):
            if kind=='none' and i&2:
                continue
            rows=[]
            for j in ids:
                t=q[j]
                w=t['weight']
                if kind=='choice':
                    rows.append([w*(1 if t['higher_a'] else -1),1])
                elif kind=='none':
                    rows.append(str(w if i&4 else -w)+', "next')
                else:
                    rows.append(str(10+20*int(t['kind']=='large')*int(bool(i&2)))+',')
            out[format(i,'03b')]=rows
        data[kind]=out
    with contextlib.redirect_stdout(io.StringIO()):
        result=score.analyse(data)
    assert (result['choice111']==100).all()
    assert (result['none100']==100).all() and (result['none001']==0).all()
    assert (result['gap111']==20).all() and (result['gap101']==0).all()
    assert np.nanmean(result['rank101'])==100
    assert score.first(' -20, "x')==-20
    for s in ['"5",','20.','101,','01,','-10x','true,']:
        assert np.isnan(score.first(s))
    print('Passed')

if __name__=='__main__':
    synthetic()
