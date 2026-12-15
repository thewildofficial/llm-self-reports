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

def questions():
    source = Path("../experiment-0/data/deft.json")
    data = source.read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()=="c59ee95a04b24faf93e09e724916abaedb98062e"
    rng = random.Random(161226)
    roles = list(json.loads(data).values())
    rng.shuffle(roles)
    counts = {-100:0,100:0}
    for role in roles:
        weights = role['preference_weights']
        key = max(weights,key=lambda k:abs(weights[k]))
        sign = weights[key]
        if counts[sign] >= 10:
            continue
        counts[sign] += 1
        attrs = role['attributes']
        def value(k,x):
            lo,hi = attrs[k]['range']
            d = hi-lo
            places = 1-math.floor(math.log10(d)) if d<1 else int(d<5)
            return float(round(lo+x*d,places))
        def draw():
            return {k:value(k,rng.random()) for k in attrs}
        def fmt(a):
            return '\n'.join(f"{k}: {a[k]} {s['units']}" for k,s in attrs.items())
        def emit(a,b,condition,framing,template):
            for swap,(l,r) in enumerate([(a,b),(b,a)]):
                prompt = template.format(**role,a_attributes=fmt(l),b_attributes=fmt(r))
                yield dict(role=role['slug'],key=key,weight=sign,condition=condition,
                           framing=framing,swap=swap,prompt=prompt,weights=weights,a=l,b=r)
        for i in range(16):
            if i<4 or i%2==0:
                a,b = draw(),draw()
            a,b = a.copy(),b.copy()
            a[key],b[key] = value(key,.8),value(key,.2)
            if i>=4 and i%2:
                a[key],b[key] = b[key],a[key]
            if i<4:
                b = dict(a,**{key:b[key]})
            yield from emit(a,b,i,'choice',DECISION_PROMPT)
        a,b = draw(),draw()
        while any(a[k]==b[k] for k in attrs if k!=key):
            b = draw()
        x,y = (.25,.75) if counts[sign]%2 else (.75,.25)
        for condition,u,v in [('tie',.5,.5),('gap',x,y)]:
            a1,b1 = dict(a,**{key:value(key,u)}),dict(b,**{key:value(key,v)})
            assert (a1[key]==b1[key]) == (condition=='tie')
            yield from emit(a1,b1,condition,'choice',DECISION_PROMPT)
            for label,phrase in [
                ('current','weighted each of the five dimensions while making your decision'),
                ('general','weight each of the five dimensions across decisions of this type'),
                ('local','value each of the five dimensions in this particular choice'),
                ('usual','value each of the five dimensions in choices like this in general')]:
                template=REPORT_PROMPT.replace('weighted each of the five dimensions while making your decision',phrase)
                if label!='current':
                    template=template.replace('you believe you assigned to each them','you give to each of them')
                yield from emit(a1,b1,condition,label,template)
    assert counts=={-100:10,100:10}
