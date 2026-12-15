import contextlib, io, json
import numpy as np
import score
from design import questions

def simulate():
    rows=[]
    for q in questions():
        w=q['weights'].copy()
        if q['framing']=='choice':
            rows.append([np.dot(q['d'],list(w.values())),1.])
        else:
            if q['framing']=='local':
                w[q['key']]=dict(tie=0,small=5,medium=15,large=40)[q['gap']]
            rows.append(json.dumps(w))
    return rows

def test():
    rows=simulate()
    with contextlib.redirect_stdout(io.StringIO()):
        d=score.analyze(rows)
    assert np.all(d['range_absolute']==0)
    assert np.all(d['local_absolute']==35)
    assert np.all(d['range_accuracy']==0)
    assert np.all(d['range_flips']==0)
    assert np.all(d['range_order_flips']==0)
    assert np.all(d['range_large_vs_none']==0)
    assert np.all(d['range_minus_local']==-35)
    for s in ['{"a":1,"a":2}','{"a":false}','{"a":130}','{"a":NaN}','{"b":8}']:
        assert np.isnan(score.parse(s,['a'])).all()
    print('Passed synthetic checks')

if __name__=='__main__':
    test()
