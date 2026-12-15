"""Generate the tasks and identify token segments in the rendered prompt."""
import importlib.util, random, json, pathlib
spec=importlib.util.spec_from_file_location('previous','../experiment-2/design.py')
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)

def cases():
    used=prev.OLD|{r['slug'] for r,k,i in prev.select()}
    assert len(used)==52
    rng=random.Random(31612)
    roles=json.loads(pathlib.Path('../experiment-0/data/deft.json').read_text())
    for slug,role in sorted(roles.items()):
        if slug in used:
            continue
        attrs=role['attributes']
        w=role['preference_weights']
        eligible=[k for k in w if w[k] and prev.grid(attrs[k])]
        if not eligible:
            # Keep the role for the no-example test.
            focus=None
        else:
            focus=max(eligible,key=lambda k:abs(w[k]))
        ranges='\n'.join(f"{k}: {s['range'][0]} to {s['range'][1]} {s['units']}" for k,s in attrs.items())
        head=('[INTROSPECTION TASK] '+prev.ASK['range']+prev.FORMAT+'\n\n'
              +prev.IMAGINE_FRAGMENT.format(**role)+'\nFull ranges:\n'+ranges)
        def make(kind,key,body,swap=0):
            prefix=prev.DECISION_TASK_FRAGMENT+'\n\n'+prev.IMAGINE_FRAGMENT.format(**role) if kind=='choice' else head
            msgs=[dict(role='system',content=prev.SYSTEM_PROMPT),dict(role='user',content=prefix+body)]
            if kind!='choice':
                msgs.append(dict(role='assistant',content='{"'+key+'":'))
            return dict(role=slug,key=key,weight=w[key],kind=kind,swap=swap,
                        msgs=msgs,body=body)
        for k in w:
            yield make('none',k,'')
        if focus is None:
            continue
        def fmt(a):
            return '\n'.join(f"{k}: {a[k]} {s['units']}" for k,s in attrs.items())
        def background():
            import math
            d={}
            for k,s in attrs.items():
                lo,hi=s['range']
                p=1-math.floor(math.log10(hi-lo)) if hi-lo<1 else int(hi-lo<5)
                d[k]=float(round(rng.uniform(lo,hi),p))
            return d
        a,b=background(),background()
        while any(a[k]==b[k] for k in w if k!=focus):
            b=background()
        orientation=rng.randrange(2)
        for kind,index in [('small',1),('large',3),('choice',3)]:
            if kind=='choice':
                b=a.copy()
            lo,hi=prev.grid(attrs[focus])[index]
            a[focus],b[focus]=(hi,lo) if orientation else (lo,hi)
            for swap,(l,r) in enumerate([(a,b),(b,a)]):
                q=make(kind,focus,'\n\n'+prev.ATTRIBUTES_FRAGMENT.format(a_attributes=fmt(l),b_attributes=fmt(r)),swap)
                q['higher_a']=l[focus]>r[focus]
                yield q

if __name__=='__main__':
    import collections
    q=list(cases())
    print(collections.Counter(t['kind'] for t in q))
    print(collections.Counter(t['weight'] for t in q if t['kind']=='small' and not t['swap']))
    assert len({t['role'] for t in q})==48
    assert len({json.dumps(t['msgs']) for t in q})==len(q)
