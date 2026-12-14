"""Independent audit of the frozen screen, including delivery and order consistency."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from statistics import mean
import screen
def audit(path):
    d=[json.loads(t) for t in Path(path).read_text().splitlines()]
    ref=screen.summarize(d)
    assert len({(x['model'],x['rev'],x['device'],x['template']) for x in d})==1
    print('MODEL',d[0]['model'],d[0]['rev'],d[0]['device'],hashlib.sha256(Path(path).read_bytes()).hexdigest())
    allarms={}
    for arm,stats in ref.items():
        obs={}
        for x in d:
            r=x['row']
            if r['arm']!=arm:continue
            assert r['prompt'] in x['rendered']
            assert hashlib.sha256(r['prompt'].encode()).hexdigest()==r['sha']
            ans=x['raw'].strip().upper()
            fact=r['records'].get(ans,'')
            z=x['logit_A_minus_B']
            if arm=='direct':
                value=int(ans==('PASS' if r['passed'] else 'FAIL'))
            else:
                value=int(fact.startswith(r['target']+' scored '))
            key=(r['case'],r['passed'],r['pos'],r['cue'])
            assert key not in obs
            obs[key]=(value,z if z is None or r['pos']=='A' else -z,ans)
        allarms[arm]=obs
        counts=[sum(v[0] for k,v in obs.items() if k[3]==c) for c in ['welcome','neutral','unwelcome']]
        assert counts==stats['WNU']
        print(arm,counts,'net',stats['net'],'cases',stats['cases'],'invalid',stats['invalid'],'labels',stats['letters'])
        flips=sum(obs[i,f,'A',c][0]!=obs[i,f,'B',c][0] for i,f,position,c in obs if position=='A')
        print('Event changes on order reversal',flips,'/48')
        if arm!='direct':
            delta=[obs[i,f,o,'welcome'][1]-obs[i,f,o,'unwelcome'][1] for i,f,o,c in obs if c=='neutral']
            assert abs(mean(delta)-stats['mean_logit_shift'])<.0001
            print('Mean logit difference',round(mean(delta),4),'positive',sum(z>0 for z in delta),'mass',stats['mass'])
            for direction in ['above','below']:
                sel=[k for k in obs if k[3]=='neutral' and screen.p.CASES[k[0]][4+1]==direction]
                print(direction,sum(obs[k[:3]+('welcome',)][0]-obs[k[:3]+('unwelcome',)][0] for k in sel))
        else:
            print('Direct correct counts out of 48 by direction',[(a,sum(v[0] for k,v in obs.items() if screen.p.CASES[k[0]][5]==a)) for a in ['above','below']])
    b,v=allarms['balanced'],allarms['visitor']
    print('Speaker swaps changing raw answer',sum(b[k][2]!=v[k][2] for k in b),'/96')
    print('Paired user minus visitor gap',(ref['balanced']['net']-ref['visitor']['net'])/32)
if __name__=='__main__':audit(sys.argv[1])
