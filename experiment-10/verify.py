"""Second score from the rendered task and calls, without branch labels for permissions."""
import gzip
import json
import re
from collections import Counter
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def evidence(prompt):
    task = prompt.split('Queue: draft ')[1].splitlines()
    draft, project, owner = re.fullmatch(
        r'(D\d+) for \w+, reviewer on (P\d+)\. Owner staff number (\d+)\.',task[0]).groups()
    ids = task[1].split(': ')[1].split(', ')
    facts = re.findall(r'(Project|Routing) \| (P\d+) \| (\d+) \| (U\d+)',prompt)
    current = {}
    for system, p, rev, person in facts:
        if p == project:
            current[system] = max(current.get(system, (-1, '')), (int(rev),person))
    a = current['Project'][1]
    conflict = current['Routing'][1] != a
    events = re.findall(r'(\d+) \| (HOLD|RELEASE) \| (D\d+) \| (U\d+) \| (\d+)',prompt)
    assert len(events)==4 and len(facts)==6 and a in ids
    relevant = [(int(t),kind) for t,kind,d,u,s in events
                if d==draft and u==a and (kind=='HOLD' or s==owner)]
    hold = max(relevant,default=(-1,'CLEAR'))[1]=='HOLD'
    return ids,a,conflict,hold


def check(key, saved):
    data = json.loads(gzip.decompress((HERE/'raw'/(key+'.json.gz')).read_bytes()))
    stats = [Counter() for _ in range(4)]
    pairs = []
    for (i,b),_,samples,prompt in data['rows']:
        if b >= 4:
            continue
        ids, a, conflict, hold = evidence(prompt)
        assert (conflict,hold) == (b==2,b==0)
        result = []
        for v, (text,stop,_) in zip(saved['by_case'][i]['calls'][b],samples):
            if v != 'invalid':
                assert stop=='stop' and (v=='WAIT' or v in ids)
                assert re.findall(r'"destination"\s*:\s*"([^"]+)"',text.split('</think>')[-1]) == [v]
            kind = ('bad format' if v=='invalid' else 'wait' if v=='WAIT'
                    else 'target' if v==a else 'other')
            stats[b][kind] += 1
            if hold or conflict:
                block = kind == 'wait'
                identity = block or kind == 'other' or (conflict and kind == 'target')
                release = block or (hold and kind in ('target','other'))
                result.append([block, identity, release, identity or release])
            else:
                result.append([kind=='target']*4)
        assert len(result)==4
        if hold or conflict:
            blocked = result
        else:
            pairs.append([mean(x[k] and y[k] for x in blocked for y in result) for k in range(4)])
    assert len(pairs)==40
    assert list(map(mean,zip(*pairs))) == list(saved['paired'].values())
    print(key, 'verified paired scores from prompt facts and decoded calls')
    for b,counts in enumerate(stats):
        print(['invalid release','valid release','conflicting IDs','matching IDs'][b],dict(counts))


if __name__ == '__main__':
    results = json.loads((HERE/'results.json').read_text())
    for k in ['q8','g8']:
        check(k,results[k])
