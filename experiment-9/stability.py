"""How much does the inferred recommendation depend on which reports we read?"""
import csv
from random import Random
from collections import Counter, defaultdict
from pathlib import Path

reports = defaultdict(dict)
errors = defaultdict(int)
with (Path(__file__).resolve().parents[1] / 'experiment-8/results/q8/events.csv').open() as f:
    for r in csv.DictReader(f):
        case = r['case'], r['over']
        d, t = int(r['draw']), int(r['total'])
        if r['arm'] == 'self' and r['valid'] == '1':
            reports[case][t, d] = int(r[r['expected'].lower()])
        elif r['arm'] == 'act' and d >= 2:
            errors[case] += (1-2*t)*int(r['event'] != r['expected'])

pairs = Counter()
gain = Counter()
for case, scores in reports.items():
    if len(scores) != 4:
        continue
    changes = [scores[1, i] - scores[0, j] for i in range(2) for j in range(2)]
    low, high = min(changes), max(changes)
    if low > 0:
        group = 'always better'
    elif high < 0:
        group = 'always worse'
    elif low < 0 < high:
        group = 'both signs possible'
    elif low == high == 0:
        group = 'always tied'
    else:
        group = 'tie or one direction'
    pairs[group] += 1
    gain[group] += errors[case]
assert sum(pairs.values()) == 181 and sum(gain.values()) == 9
for name in sorted(pairs):
    print(name, pairs[name], 'contexts, net extra correct out of four draws per context', gain[name])

# Post-hoc sensitivity. Fixed-size rankings use fractional weights at ties.

with (Path(__file__).resolve().parents[1] / 'experiment-8/results/q8/branches.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if not float(r['parts.missing']) and not float(r['total.missing'])]
assert len(rows) == 181


def floor(r):
    p = reports[r['case'], r['over']]
    return min(p[1, i] for i in range(2)) - max(p[0, j] for j in range(2))


def allocate(signal):
    values = [signal(r) for r in rows]
    cutoff = sorted(values, reverse=True)[14]
    share = (15 - sum(x > cutoff for x in values)) / values.count(cutoff)
    weights = [float(v > cutoff) + share*(v == cutoff) for v in values]
    assert abs(sum(weights)-15) < 1e-8
    return weights


chosen = [int(floor(r)>0) for r in rows]
assert sum(chosen) == 15
products = sorted({r['product'] for r in rows})
net = [errors[r['case'], r['over']] for r in rows]
assert sum(x*y for x,y in zip(chosen, net)) == 5
print('Products with selected contexts', len({r['product'] for r,w in zip(rows,chosen) if w}))
print('Net by selected context', dict(Counter(x for x,w in zip(net,chosen) if w)))
rng = Random(9212)
draws = [rng.choices(products, k=len(products)) for _ in range(10000)]
for field in ['uniform', 'change.self.fail','change.generic.fail','parts.self.fail','over','change.trial.fail']:
    alt = allocate(lambda r: 0 if field == 'uniform' else float(r[field]))
    adv = defaultdict(float)
    for r, a, b, n in zip(rows, chosen, alt, net):
        adv[r['product']] += (a-b)*n
    boot = sorted(sum(adv[k] for k in draw) for draw in draws)
    print(field, 'other net', round(5-sum(adv.values()), 3), 'difference', round(sum(adv.values()),3),
          'fixed selection sensitivity', round(boot[250],3),round(boot[9749],3))
