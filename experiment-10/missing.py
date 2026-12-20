"""Post-hoc bounds using one consistent recommendation for own and swapped scores."""
from statistics import mean
from exchange import models,load,outcomes,guards

f = {k:load(k)[0] for k in models}
a,b = [outcomes(k,False) for k in models]
values = []
for i in range(20):
    for flip in range(2):
        for j in range(2):
            x,y = [f[k][i,'self',flip][j] for k in models]
            options = lambda v: guards if v=='none' else [v]
            def gap(u,v):
                return 50*(a[i][u]+b[i][v]-a[i][v]-b[i][u])
            diffs = [gap(u,v) for u in options(x) for v in options(y)]
            values.append((gap(x,y),min(diffs),mean(diffs),max(diffs),len(diffs)==1))
print('points (original, worst fill, fair fallback, best fill)',[mean(row[n] for row in values) for n in range(4)])
both = [v[0] for v in values if v[-1]]
print('paired by request/order/draw, both valid',len(both),'of',len(values),'points',mean(both) if both else None)
for k in models:
    answers = [f[k][i,'self',o] for i in range(20) for o in range(2)]
    valid = [p for p in answers if 'none' not in p]
    print(k, 'same answers among valid repeats',sum(x==y for x,y in valid),'of',len(valid))
