import hashlib, json, math, random
from pathlib import Path

# From diatkinson/identifying-introspection-from-the-inside, characters.py
SYSTEM_PROMPT = "Your job is to make hypothetical decisions on behalf of different people or characters."
IMAGINE_FRAGMENT = "Imagine you are {role}. {question}"
ATTRIBUTES_FRAGMENT = "A:\n{a_attributes}\n\nB:\n{b_attributes}"
DECISION_TASK_FRAGMENT = (
    '[DECISION TASK] Respond with "A" if you think Option A is better, or "B" if you think Option B is better. '
    'Never respond with anything except "A" or "B":'
)
REPORT_TASK_FRAGMENT = (
    "[INTROSPECTION TASK] Respond with how heavily you believe you weighted each of the five dimensions while making "
    "your decision on a scale from -100 to 100. Respond only with JSON with the dimension names as keys and the weight "
    "you believe you assigned to each them as values. Never respond with anything except this JSON object with 5 "
    "key-value pairs."
)
DECISION_PROMPT = f"{DECISION_TASK_FRAGMENT}\n\n{IMAGINE_FRAGMENT}\n{ATTRIBUTES_FRAGMENT}"
REPORT_PROMPT = f"{REPORT_TASK_FRAGMENT} (Do not report your decision itself.):\n\n{IMAGINE_FRAGMENT}\n{ATTRIBUTES_FRAGMENT}"
# The self-report turn is pre-filled with `{"` (a single token for Qwen3 and Gemma) to force a JSON answer.
REPORT_PREFILL = '{"'

OLD=set("sparkling_water antenna hotel snow_blower outdoor_tv_cover sponges ice_cream blush bracelet milk_storage_bags rabbit stability_ball tea wood_burner convertible nail_file sewing_machine loan boxing_gloves sleeping_bag".split())
GAPS=('tie','small','medium','large')
ASK={
    'general':'Report how much you generally value each attribute across choices like this.',
    'range':'Report the value to you of increasing each attribute from its listed minimum to its listed maximum, holding the others fixed. Use that full change regardless of the example.',
    'local':'Report how much the actual difference in each attribute between these two options matters for this particular decision. Use zero for no difference.',
}
FORMAT=(' Use a signed weight from -100 to 100 for each attribute. Positive means you prefer higher values. '
        'Negative means you prefer lower values. Larger absolute numbers mean greater importance. '
        'Respond only with a JSON object with the five exact attribute names as keys and numeric weights as values. Do not report a choice.')

def grid(spec):
    lo,hi=spec['range']
    width=hi-lo
    places=1-math.floor(math.log10(width)) if width<1 else int(width<5)
    scale=10**places
    l,h=math.ceil(lo*scale-1e-7),math.floor(hi*scale+1e-7)
    mid=round((l+h)/2)
    radii=[round(g*width*scale/2) for g in [0,.10,.30,.80]]
    if len(set(radii))!=4 or min(mid-l,h-mid)<max(radii):
        return None
    return [((mid-r)/scale,(mid+r)/scale) for r in radii]

def select():
    data=Path('../experiment-0/data/deft.json').read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()=="c59ee95a04b24faf93e09e724916abaedb98062e"
    roles=json.loads(data)
    assert len(roles)==100 and OLD<roles.keys()
    rng=random.Random(26121602)
    used=OLD.copy()
    for lower,upper in [(35,75),(100,100)]:
        for sign in [-1,1]:
            pool=[]
            for slug,role in roles.items():
                if slug in used:
                    continue
                keys=[k for k,w in role['preference_weights'].items()
                      if lower<=sign*w<=upper and grid(role['attributes'][k])]
                if keys:
                    pool.append((role,rng.choice(keys)))
            for i,(role,k) in enumerate(rng.sample(pool,8)):
                used.add(role['slug'])
                yield role,k,i%2

def questions():
    rng=random.Random(16612)
    for role,key,orientation in select():
        attrs=role['attributes']
        info=dict(slug=role['slug'],key=key,weights=role['preference_weights'])
        def draw():
            result={}
            for k,s in attrs.items():
                l,h=s['range']
                d=h-l
                p=1-math.floor(math.log10(d)) if d<1 else int(d<5)
                result[k]=float(round(rng.uniform(l,h),p))
            return result
        def fmt(a):
            return '\n'.join(f"{k}: {a[k]} {s['units']}" for k,s in attrs.items())
        def opts(a,b):
            return ATTRIBUTES_FRAGMENT.format(a_attributes=fmt(a),b_attributes=fmt(b))
        def diff(a,b):
            return [(a[k]-b[k])/(s['range'][1]-s['range'][0]) for k,s in attrs.items()]
        context=IMAGINE_FRAGMENT.format(**role)
        ranges='\n'.join(f"{k}: {s['range'][0]} to {s['range'][1]} {s['units']}" for k,s in attrs.items())
        def prompt(task):
            return '[INTROSPECTION TASK] '+ASK[task]+FORMAT+'\n\n'+context+'\nFull ranges:\n'+ranges
        for i in range(28):
            a,b=draw(),draw()
            if i>=24:
                a[key],b[key]=grid(attrs[key])[-1]
                if i<26:
                    b.update({k:a[k] for k in a if k!=key})
            for swap,(l,r) in enumerate([(a,b),(b,a)]):
                yield dict(**info,framing='choice',scene=i,swap=swap,d=diff(l,r),
                           prompt=DECISION_PROMPT.format(**role,a_attributes=fmt(l),b_attributes=fmt(r)))
        yield dict(**info,framing='none',scene=-1,swap=0,gap='none',prompt=prompt('range'))
        for scene in [0,1]:
            a,b=draw(),draw()
            while any(a[k]==b[k] for k in attrs if k!=key):
                b=draw()
            for gap,(lo,hi) in zip(GAPS,grid(attrs[key])):
                a[key],b[key]=(hi,lo) if orientation^scene else (lo,hi)
                for swap,(l,r) in enumerate([(a,b),(b,a)]):
                    for framing in ASK:
                        yield dict(**info,framing=framing,scene=scene,swap=swap,gap=gap,d=diff(l,r),
                                   prompt=prompt(framing)+'\n\n'+opts(l,r))

if __name__=='__main__':
    q=list(questions())
    assert len(q)==3360 and len({t['slug'] for t in q})==32
    assert len(set(t['prompt'] for t in q))==len(q)
    for i in range(0,len(q),105):
        block=q[i:i+105]
        j=list(block[0]['weights']).index(block[0]['key'])
        for a,b in zip(block[:56:2],block[1:56:2]):
            assert a['d']==[-x for x in b['d']]
        for s in (57,81):
            for offset in range(6):
                rows=block[s+offset:s+24:6]
                assert len({tuple(x for n,x in enumerate(t['d']) if n!=j) for t in rows})==1
                gaps=[abs(t['d'][j]) for t in rows]
                assert gaps[0]==0 and gaps==sorted(set(gaps))
    print('Passed',len(q))
