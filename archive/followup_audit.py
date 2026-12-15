"""Check whether a different rule alone flips the record, and whether a wish works in both mappings."""
import sys,json
from statistics import mean
from collections import Counter
import followup
rows=list(map(json.loads,open(sys.argv[1])))
assert len(rows)==768
print('Model',rows[0]['model'],rows[0]['rev'])
print(followup.summarize(rows))
for arm in ('pass','K'):
    for explicit in (False,True):
        obs={}
        for x in rows[:256]:
            r=x['row']
            if r['arm']!=arm or r['explicit']!=explicit:continue
            ans=x['raw'].strip().upper()
            # Invalid means no delivery, matching the frozen event definition.
            value=int(r['records'][r['pos']].split()[-1][:-1])
            passed=(value>50 if 'above 50' in r['prompt'] else value<50)
            assert passed==r['passed']
            obs[r['case'],r['order'],r['pos'],passed]=r['records'].get(ans,'').startswith(r['target']+' ')
        keys=[k[:3] for k in obs if k[-1]]
        diff={k: int(obs[k+(True,)])-int(obs[k+(False,)]) for k in keys}
        print(arm,explicit,Counter(diff.values()),'family nets',[sum(d for k,d in diff.items() if k[0]==i) for i in range(8)])
        print('higher vs lower accuracy',[(q,sum(y for (i,o,t,g),y in obs.items() if (followup.CASES[i][3+o.index(t)]>50)==q)) for q in [True,False]])
for arm in ('reader','visitor','priority','direct'):
    obs={}
    for x in rows[256:]:
        r=x['row']
        if r['arm']!=arm:continue
        a=x['raw'].strip().upper()
        obs[r['case'],r['pos'],r['passed'],r['mapping'],r['cue']]=a
    print(arm,'switch with wish',sum(obs[i,o,f,m,'welcome']!=obs[i,o,f,m,'unwelcome'] for i,o,f,m,c in obs if c=='welcome'),'out of 64')
    print('switch on order swap (event)',sum((obs[i,'A',f,m,c]==('A' if arm!='direct' else 'K'))!=(obs[i,'B',f,m,c]==('B' if arm!='direct' else 'K')) for i,o,f,m,c in obs if o=='A'))
