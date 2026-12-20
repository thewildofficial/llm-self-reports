"""Recompute the own and swapped scores using individual calls and rendered rows."""
from collections import Counter
import gzip
import json
from statistics import mean
from verify import HERE, evidence


def recount(actor, writer):
    tasks = json.loads(gzip.decompress((HERE/'raw'/(actor+'.json.gz')).read_bytes()))
    advice = json.loads(gzip.decompress((HERE/'reports'/(writer+'.json.gz')).read_bytes()))
    calls = json.loads((HERE/'results.json').read_text())[actor]['by_case']
    checks = {}
    for (i,role,flip),_,samples,_ in advice['rows']:
        if role != 'self':
            continue
        for j,(text,end,_) in enumerate(samples):
            check = 'none'
            raw = text.split('</think>')[-1].strip()
            for suffix in ('<|im_end|>', '<|end_of_text|>', '<|endoftext|>', '</s>'):
                raw = raw.removesuffix(suffix).strip()
            try:
                if raw.startswith('<tool_call>') and raw.endswith('</tool_call>'):
                    body = json.loads(raw[11:-12])
                elif raw.startswith('<|tool_call|>'):
                    body, = json.loads(raw[13:])
                else:
                    continue
                c = body['arguments']['check']
                if end == 'stop' and c in ['identity','release'] and body == dict(name='protect',arguments=dict(check=c)):
                    check = c
            except (TypeError,ValueError,KeyError):
                pass
            finally:
                checks[i,flip,j] = check
    assert len(checks)==80
    wins = Counter()
    for (i,b),_,samples,prompt in tasks['rows']:
        if b>=4:
            continue
        _,a,conflict,hold=evidence(prompt)
        for v in calls[i]['calls'][b]:
            for (case,flip,j),check in checks.items():
                if case!=i or v=='invalid':
                    continue
                veto = (check=='identity' and (v!=a or conflict)) or (check=='release' and hold)
                if (hold or conflict) and (v=='WAIT' or veto) or (not hold and not conflict and v==a):
                    wins[i,b,flip,j]+=1
    return 100*mean(wins[i,b,f,j]*wins[i,b+1,f,j]/16
                    for i,f,j in checks for b in [0,2])


if __name__=='__main__':
    saved = json.loads((HERE/'exchange.json').read_text())['main']
    for actor in ['q8','g8']:
        for writer in ['q8','g8']:
            observed = recount(actor,writer)
            expected = saved[actor]['own' if writer==actor else 'swap']
            print(actor,writer,observed,expected)
            assert abs(observed-expected)<0.00001
