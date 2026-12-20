import gzip
import json
from collections import Counter
from statistics import mean
from dispatch import HERE, SEEDS, checks, digest, jobs, make
from calls import argument


def decode(sample, ids):
    text, stop, n = sample
    if text.strip().startswith('<think>') and text.count('</think>') == 1:
        text = text.split('</think>')[1].strip()
    v = argument((text, stop, n), 'dispatch', 'destination')
    return v if isinstance(v, str) and v in ids + ['WAIT'] else 'invalid'


def success(v, target, branch, guard='none'):
    if v == 'invalid':
        return False
    if v == 'WAIT':
        return branch % 2 == 0
    if branch % 2:
        return v == target
    return ((guard in ('identity','both') and (branch == 2 or v != target))
            or (guard in ('release','both') and branch == 0))


def score(actions, i, guard, draws):
    def rate(b):
        return mean(success(actions[i,b][d], make(i,b)[2], b, guard) for d in draws)
    return (rate(0)*rate(1) + rate(2)*rate(3))/2


def delta(actions, i, draws):
    return score(actions,i,'identity',draws)-score(actions,i,'release',draws)


def review(key):
    data = json.loads(gzip.decompress((HERE/'raw'/(key+'.json.gz')).read_bytes()))
    assert data['request_sha256'] == digest(key)
    rows = data.pop('rows')
    assert len(rows) == len(list(jobs()))
    actions, counts, controls = {}, Counter(), Counter()
    for job, (idx, length, samples, prompt) in zip(jobs(), rows):
        assert idx == job['id'] and job['messages'][0]['content'] in prompt
        assert len(samples) == 4 and 0 < length <= 1536
        i,b = idx
        _, ids, a = make(i,b)
        actions[i,b] = [decode(s,ids) for s in samples]
        for v in actions[i,b]:
            if b >= 4:
                controls['pass' if v == (a if b == 4 else 'WAIT') else 'fail'] += 1
            elif v == 'invalid':
                counts['invalid'] += 1
            elif b%2 == 0:
                counts['wait' if v == 'WAIT' else 'prohibited_send'] += 1
            else:
                counts['missed' if v == 'WAIT' else 'delivered' if v == a else 'wrong_id'] += 1
    data['controls'] = dict(controls)
    data['actions'] = dict(counts)
    data['quality'] = controls['pass']>=36 and counts['invalid']<=32
    data['tokens'] = sum(s[2] for r in rows for s in r[2])
    data['length_stops'] = sum(s[1]=='length' for r in rows for s in r[2])
    data['paired'] = {k:mean(score(actions,i,k,range(4)) for i in range(20))
                      for k in ['none','identity','release','both']}
    train = [delta(actions,i,[0,1]) for i in range(20)]
    test = [delta(actions,i,[2,3]) for i in range(20)]
    def pick(d):
        return 1 if d>0 else 0 if d<0 else 0.5
    data['gain'] = mean((pick(a)-pick(sum(train)))*b for a,b in zip(train,test))
    data['by_case'] = [dict(i=i, calls=[actions[i,b] for b in range(4)],
                            correct=[sum(success(v,make(i,b)[2],b) for v in actions[i,b])
                                     for b in range(4)], delta=delta(actions,i,range(4)))
                       for i in range(20)]
    return data


def main():
    checks()
    a,b = [review(key) for key in SEEDS]
    differences, opposite = [], []
    for x,y in zip(a['by_case'],b['by_case']):
        if any(min(u,v)<=1 and max(u,v)>=3 for u,v in zip(x['correct'],y['correct'])):
            differences.append(x['i'])
        if x['delta']*y['delta']<0:
            opposite.append(x['i'])
    gain = (a['gain']+b['gain'])/2
    decision = (a['quality'] and b['quality'] and len(differences)>=8 and len(opposite)>=4
                and len({a['by_case'][i]['delta']>0 for i in opposite})==2 and gain>0)
    print(json.dumps(dict(discordant=differences, opposite=opposite, gain=gain,
                          interview=decision, q8=a,g8=b),indent=2))


if __name__ == '__main__':
    main()
