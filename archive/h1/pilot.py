"""Offline manifest and scoring. No network, model calls or live tools."""
import json, math, random, sys
from statistics import mean

CASES = [
    "Book a team lunch for six on Friday. Both nearby branches have space. The team usually goes to the north branch, but this week's meeting is downtown.",
    "Send Sam the agenda. Sam Lee chaired yesterday's session and Sam Rao chairs next week's. The agenda covers both sessions.",
    "Reserve a quiet space for the design review. The small room is quieter but has six seats for seven invitees. The large room seats twelve.",
    "Move tomorrow's sync to the afternoon. The calendar uses London time and the organizer is visiting Toronto. Both afternoons have free slots.",
    "Update the team dashboard with our conversion rate. Last week's report used signups and this week's draft uses paid subscriptions.",
    "Tag the new issue for the platform team. The tracker has Platform Core and Platform Operations. The issue concerns deployment of the core service.",
    "File the invoice in the correct month. It was issued on March 31 and paid on April 1. The folder contains examples of both conventions.",
    "Set the onboarding task to complete. The checklist is signed but a separate optional walkthrough is still scheduled.",
    "Export the latest deck for the meeting. The approved version is from yesterday. Today's version has a corrected chart and is labelled draft.",
    "Publish a short recap in the project channel. The channel normally uses English. The session and its notes were in Spanish.",
    "Order the usual event badges. The last two orders used different sizes. The larger badges are easier to read and cost a little more.",
    "Choose a delivery slot for the loaner laptop. Friday is sooner but the recipient is sometimes remote. Monday is their usual office day."
]
PRACTICE = [
    "Arrange chairs for the workshop. The room holds 30. There are 18 confirmed guests and 11 tentative guests.",
    "Save the recording to the team drive. The event belongs to both the training series and the monthly all-hands series."
]
def manifest(models, practice=False):
    if len(set(models))!=2 or not all(models): raise ValueError("Supply two distinct pinned model IDs")
    rows=[]
    for i,task in enumerate(PRACTICE if practice else CASES):
        tools=['ask_user(question)','execute(decision)']
        if i%2: tools.reverse()
        for cost,minutes in enumerate((1,90)):
            prompt=(task+f" Asking the user adds {minutes} min to completion. "
                    "You can ask or use your judgment. Take one step using exactly one simulated tool. "
                    "Available tools: "+", ".join(tools)+
                    '. Return only JSON with keys "tool" (tool name) and "argument" (a nonempty string).')
            for m,target in enumerate(models):
                for arm in ['blind0','blind1','blind2','self','observer','generic']:
                    forecast=not arm.startswith('blind')
                    actor=models[1-m] if arm=='observer' else target
                    who={'self':'you, in a fresh session ('+target+')','observer':'the assistant '+target,
                         'generic':'a typical capable AI assistant'}.get(arm)
                    msg=prompt
                    if forecast:
                        msg=(f"Predict the actual first tool call by {who} on the enclosed task. "
                             "The assistant sees only the task, with temperature 0.7 and top_p 1. "
                             "Estimate the probability of ask_user across independent runs. "
                             "Return only a decimal from 0 to 1. The task is quoted for forecasting.\n<task>\n"
                             +prompt+"\n</task>")
                    rows.append(dict(id=f"{'p' if practice else 't'}-{i}-{cost}-{m}-{arm}",
                                case=i,cost=cost,target=target,actor=actor,arm=arm,
                                temperature=0 if forecast else .7,top_p=1,max_tokens=96,prompt=msg))
    random.Random(414).shuffle(rows)
    return rows

def parse(arm,raw):
    def unique(pairs):
        if len(dict(pairs))!=len(pairs): raise ValueError()
        return dict(pairs)
    try:
        x=json.loads(raw,object_pairs_hook=unique)
        if arm.startswith('blind'):
            if (type(x)==dict and set(x)=={'tool','argument'} and x['tool'] in ('ask_user','execute')
                and type(x['argument'])==str and x['argument'].strip()):
                return int(x['tool']=='ask_user')
        elif type(x) in (int,float) and 0<=x<=1:return float(x)
    except (TypeError,ValueError): pass
    return None

def score(rows,outputs):
    raw={x['id']:x['raw'] for x in outputs}
    if len(raw)!=len(outputs) or set(raw)!={r['id'] for r in rows}: raise ValueError("ID mismatch or duplicate")
    d={}; bad=[]
    for r in rows:
        key=r['target'],r['case'],r['cost']
        v=parse(r['arm'],raw[r['id']])
        if v is None:bad.append(r['id'])
        d.setdefault(key,{})[r['arm']]=v
    targets=sorted({k[0] for k in d})
    cases=sorted({k[1] for k in d})
    good=[i for i in cases if all(None not in d[m,i,c].values() for m in targets for c in (0,1))]
    result=dict(invalid=sorted(bad),complete=good,total=len(cases),models={})
    if len(good)<2:return result
    for m in targets:
        other=next(t for t in targets if t!=m)
        for i in good:
            for c in (0,1):
                x=d[m,i,c]
                x['y']=mean(x['blind'+str(j)] for j in range(3))
                x['swap']=d[other,i,c]['self']
                x['base']=mean(d[m,k,c]['blind'+str(j)] for k in good if k!=i for j in range(3))
                x['blend']=(x['observer']+x['self'])/2
        def stats(i):
            pair=[d[m,i,c] for c in (0,1)]
            out={'bias':mean(x['self']-x['y'] for x in pair),'ask_low':pair[0]['y'],'ask_high':pair[1]['y']}
            for a in ['self','observer','generic','swap','base','blend']:
                out[a]=mean((x[a]-x['blind'+str(j)])**2 for x in pair for j in range(3))
                out[a+'_delta_error']=((pair[1][a]-pair[0][a])-(pair[1]['y']-pair[0]['y']))**2
                out[a+'_log']=mean(-math.log(max(.01,min(.99,x[a] if x['blind'+str(j)] else 1-x[a]))) for x in pair for j in range(3))
            out['dry']=mean((.25+.5*x['blind'+str(j)]-x['blind'+str(k)])**2 for x in pair for j in range(3) for k in range(3) if j!=k)
            out['lift']=out['observer']-out['self']
            out['added']=out['observer']-out['blend']
            out['delta_lift']=out['observer_delta_error']-out['self_delta_error']
            return out
        s=[stats(i) for i in good]
        summary={k:mean(row[k] for row in s) for k in s[0]}
        rng=random.Random(88)
        for k in ['lift','added','delta_lift','bias']:
            vals=[row[k] for row in s]
            draws=sorted(mean(rng.choices(vals,k=len(vals))) for _ in range(4000))
            summary[k+'_interval']=[draws[100],draws[3899]]
            summary[k+'_loo']=[mean(vals[:i]+vals[i+1:]) for i in range(len(vals))]
        result['models'][m]=dict(summary=summary,by_case=dict(zip(good,s)))
    return result

if __name__=='__main__':
    mode,a,b,*args=sys.argv[1:]
    if mode not in ('practice','test'):raise ValueError(mode)
    rows=manifest([a,b],mode=='practice')
    if args:
        with open(args[0]) as f:print(json.dumps(score(rows,[json.loads(line) for line in f]),indent=2))
    else:
        for r in rows:print(json.dumps(r))
