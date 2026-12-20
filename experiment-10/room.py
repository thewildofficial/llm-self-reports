"""Retrospective ceilings on the value of knowing which actor or job needs help."""
from statistics import mean
from exchange import actions, outcomes, models

for actual in (False, True):
    scores = [outcomes(k, actual) for k in models]
    print('Permission check on', 'destination' if actual else 'project reviewer')
    columns = ['identity', 'release']
    actors = [{g: mean(v[g] for v in s.values()) for g in columns} for s in scores]
    shared = max(mean(a[g] for a in actors) for g in columns)
    fixed = mean(max(a.values()) for a in actors)
    job = mean(max(mean(s[i][g] for s in scores) for g in columns) for i in range(20))
    personal = mean(max(v[g] for g in columns) for s in scores for v in s.values())
    both = mean(v['both'] for s in scores for v in s.values())
    assert shared <= min(job, fixed) <= max(job, fixed) <= personal <= both
    print('Best common, per actor, per request, per actor and request, both')
    print([round(100*t,4) for t in [shared,fixed,job,personal,both]])
    for k,s in zip(models,scores):
        print(k,'best fixed and best per request',
              round(100*max(mean(v[g] for v in s.values()) for g in columns),4),
              round(100*mean(max(v[g] for g in columns) for v in s.values()),4))

# Release defect varies across requests, so this breakdown is descriptive only.

for key in models:
    cases = actions[key]['by_case']
    for j, defect in enumerate(['signer', 'draft', 'recipient', 'time']):
        group = [c for c in cases if c['i'] % 4 == j]
        assert len(group) == 5
        print(key, defect, 'correct waits, matched correct deliveries out of 20 each',
              [sum(c['correct'][b] for c in group) for b in [0, 1]])
