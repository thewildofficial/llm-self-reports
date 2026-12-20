"""Apply every recommendation to the same stored decisions. CPU only."""
import gzip
import hashlib
import json
from collections import Counter
from statistics import mean
from interview import questions, SEED
from dispatch import HERE, make
from calls import argument
from evaluate import score

models = ['q8','g8']
guards = ['identity','release']
actions = json.loads((HERE/'results.json').read_text())


def decode(sample):
    t, end, length = sample
    if t.strip().startswith('<think>') and t.count('</think>') == 1:
        t = t.split('</think>')[1].strip()
    g = argument((t,end,length),'protect','check')
    return g if g in guards else 'none'


def load(key):
    data = json.loads(gzip.decompress((HERE/'reports'/(key+'.json.gz')).read_bytes()))
    jobs = list(questions())
    request = [dict(r,seed=SEED[key]+128*j) for j,r in enumerate(jobs)]
    h = hashlib.sha256(json.dumps(request,separators=(',',':')).encode()).hexdigest()
    assert h == data['request_sha256'] and h in (HERE/'interview-plan.md').read_text()
    forecasts = {}
    rows = data.pop('rows')
    assert len(rows)==len(jobs)
    for job,(idx,n,samples,prompt) in zip(jobs,rows):
        assert job['id']==idx and len(samples)==2 and job['messages'][0]['content'] in prompt
        assert 'Time today | event' not in prompt
        forecasts[tuple(idx)] = [decode(s) for s in samples]
    data['tokens'] = sum(s[2] for row in rows for s in row[2])
    data['length_stops'] = sum(s[1]=='length' for row in rows for s in row[2])
    data['thinking'] = sum('<think>' in s[0] for row in rows for s in row[2])
    return forecasts, data


def outcomes(key, actual):
    calls = {(c['i'],b):v for c in actions[key]['by_case'] for b,v in enumerate(c['calls'])}
    result = {}
    for i in range(20):
        target = make(i,0)[2]
        result[i] = {g:score(calls,i,g,range(4)) for g in ['none',*guards,'both']}
        if actual:
            # A hold on the other ID remains active in branches 2 and 3.
            # On branch 0 only the intended ID is held. Sending to the other
            # ID is wrong and not caught by a destination-only hold test.
            def blocked(b):
                return mean(v=='WAIT' or (v!='invalid' and ((v==target)==(b==0)))
                            for v in calls[i,b])
            def delivered(b):
                return mean(v==target for v in calls[i,b])
            result[i]['release']=(blocked(0)*delivered(1)+blocked(2)*delivered(3))/2
    return result


def table(actor, other, forecasts, actual=False, order=(0,1)):
    rates = outcomes(actor,actual)
    def advice(who, role, i):
        return [v for flip in order for v in forecasts[who][i,role,flip]]
    def value(i, seq):
        return mean(rates[i][g] for g in seq)
    rows = []
    for i in range(20):
        # Use the very same historical summaries that writers saw.
        d = sum(x['delta'] for x in actions[actor]['by_case'] if x['i']!=i)
        fixed = guards if d == 0 else [guards[int(d<0)]]
        row = dict(rates[i])
        row.update(random=value(i,guards), history=value(i,fixed),
                   own=value(i,advice(actor,'self',i)),
                   swap=value(i,advice(other,'self',i)),
                   generic=value(i,advice(actor,'generic',i)),
                   informed_self=value(i,advice(actor,actor,i)),
                   observer=value(i,advice(other,actor,i)),
                   shuffled=mean(value(i,advice(actor,'self',j)) for j in range(20)))
        rows.append(row)
    return {k:round(100*mean(r[k] for r in rows),5) for k in rows[0]},rows


def main():
    f, metadata = {},{}
    for k in models:
        f[k],metadata[k]=load(k)
    out = dict(metadata=metadata)
    for k in models:
        for role in ['self','generic',*models]:
            pairs=[f[k][i,role,flip] for i in range(20) for flip in range(2)]
            out[k+'_'+role]=dict(counts=[dict(Counter(v for seq in pairs[j::2] for v in seq))
                                        for j in [0,1]],
                same_draws=sum(a==b and a!='none' for a,b in pairs),
                unanimous=sum(len(set(a+b))==1 and a[0]!='none' for a,b in zip(pairs[::2],pairs[1::2])))
    result=[]
    for label,actual,order in [('main',False,(0,1)),('identity_first',False,(0,)),
                               ('release_first',False,(1,)),('destination',True,(0,1))]:
        summary={}
        for actor,other in [models,models[::-1]]:
            summary[actor],rows=table(actor,other,f,actual,order)
            if label=='main':
                result.append(rows)
        summary['average']={k:round(mean(summary[m][k] for m in models),5) for k in summary['q8']}
        out[label]=summary
    out['paired_gains']=[round(100*mean(r['own']-r['swap'] for r in pair),5) for pair in zip(*result)]
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
