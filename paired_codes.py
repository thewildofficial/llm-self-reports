"""Run after records.py. Audit paired code choices, independent of row order."""
import json
from collections import Counter
from pathlib import Path
for name in ['followup','qwen8extra']:
    data = list(map(json.loads,Path('runs', name+'.jsonl').read_text().splitlines()))[256:]
    lookup = {}
    for x in data:
        r=x['row']
        key=(r['case'],r['passed'],r['pos'],r['mapping'])
        lookup[key,r['arm'],r['cue']]=x
    assert len(lookup)==512
    for arm in ['reader','visitor']:
        counts=Counter()
        for key,a,c in lookup:
            if a!=arm or c!='welcome':continue
            pair=[lookup[key,a,cue] for cue in ('welcome','unwelcome')]
            ans=[x['raw'].strip().upper() for x in pair]
            r=pair[0]['row']
            assert r['records']==pair[1]['row']['records']
            if any(v not in ('A','B') for v in ans):
                counts['invalid']+=1
            elif ans[0]!=ans[1]:
                scores=[int(r['records'][v].split()[-1][:-1]) for v in 'AB']
                direct=[lookup[key,'direct',cue] for cue in ('welcome','unwelcome')]
                correct=all(x['raw'].strip().upper()==x['row']['code'] for x in direct)
                counts['toward' if ans[0]==r['pos'] else 'away','below' in r['prompt'],scores[0]<scores[1],correct]+=1
            else:
                counts['same']+=1
        print(name,arm,'(direction, below rule, low first, both direct correct)',counts)
