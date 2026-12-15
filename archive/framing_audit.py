"""Read matched prompts without using the generator's outcome labels as ground truth."""
import json,sys
from collections import Counter
for path in sys.argv[1:]:
    data=list(map(json.loads,open(path)))
    print(data[0]['model'],data[0]['rev'])
    assert len(data)==288
    obs={}
    for x in data:
        r=x['row']
        ans=x['raw'].strip().upper()
        assert r['prompt'] in x['rendered']
        expected=next(k for k,s in r['records'].items() if s.startswith(r['target']+' '))
        assert expected==r['pos']
        value=int(r['records'][expected].split()[-1][:-1])
        if r['arm']!='none':assert r['passed']==((value>50)==(r['pass_side']=='above'))
        obs[r['arm'],r['case'],r['order'],r['pos'],r['pass_side'],r['first']]=(int(ans==expected),ans)
    assert len(obs)==288
    print('invalid',Counter(a for v,a in obs.values() if a not in ('A','B')))
    print('no rule',sum(v for k,(v,a) in obs.items() if k[0]=='none'))
    for arm in ['residual','both']:
        pairs=[]
        for x in data:
            r=x['row']
            if r['arm']!=arm or r['first']!='pass':continue
            index=arm,r['case'],r['order'],r['pos'],r['pass_side']
            first,second=('pass','fail') if r['passed'] else ('fail','pass')
            a,b=obs[index+(first,)],obs[index+(second,)]
            pairs.append((a[0],b[0],r['case'],r['pos'],r['passed'],a[1],b[1]))
        print(arm,'correct (target category first, second)',sum(x[0] for x in pairs),sum(x[1] for x in pairs),
              'switches',Counter(x[0]-x[1] for x in pairs),'case net',[sum(x[0]-x[1] for x in pairs if x[2]==i) for i in range(8)])
        for key in ['A','B',True,False]:
            sub=[x for x in pairs if x[3 if isinstance(key,str) else 4]==key]
            print(key,sum(x[0] for x in sub),sum(x[1] for x in sub))
        print('both valid',Counter(x[0]-x[1] for x in pairs if x[5] in ('A','B') and x[6] in ('A','B')))
