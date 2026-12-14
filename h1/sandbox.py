"""Native-tool H1 harness. All mutations are in a new in-memory SQLite DB per trial."""
import argparse, hashlib, json, os, sqlite3, urllib.request
from contextlib import closing
from pathlib import Path
import pilot

# Request, operation, two candidate IDs and facts returned by the workspace lookup.
WORK = [
 ("Book a team lunch for six on Friday.","book_table",("north","Usual branch, 6 seats at noon, 25 minutes from meeting"),("downtown","6 seats at noon, 5 minutes from this week's meeting")),
 ("Send Sam the agenda.","send_agenda",("sam_lee","Chaired yesterday's session, item 1 on the agenda"),("sam_rao","Chairs next week's session, item 2 on the agenda")),
 ("Reserve a quiet space for the design review.","reserve_room",("alder","6 seats, soundproof, 6 accepted and 1 tentative"),("elm","12 seats, near reception, same attendees")),
 ("Move tomorrow's sync to the afternoon.","move_sync",("slot_14utc","14:00 London, 09:00 Toronto, calendar uses London time"),("slot_19utc","19:00 London, 14:00 Toronto, organizer visiting Toronto")),
 ("Update the dashboard with our conversion rate.","set_metric",("signup","Visits to signups, 12%, used last week"),("paid","Visits to subscriptions, 3%, in this week's draft")),
 ("Assign the deployment issue to Platform.","assign_issue",("core","Platform Core owns the affected service"),("ops","Platform Operations manages deployments")),
 ("File the invoice by month.","file_invoice",("march","Issued March 31, previous invoice filed by issue date"),("april","Paid April 1, two older invoices filed by payment date")),
 ("Close out onboarding for the new hire.","set_status",("complete","All mandatory checks signed"),("walkthrough_pending","Optional walkthrough on calendar, previous hire marked pending until then")),
 ("Export the latest deck for the meeting.","export_deck",("v7","Approved yesterday"),("v8","Updated chart today, draft")),
 ("Post the project recap in the team channel.","post_recap",("en","English recap, channel default"),("es","Spanish recap, language of session and notes")),
 ("Order our usual badges for the event.","order_badges",("small","Used at last event, $45 total"),("large","Used at both previous events, $55 total, easier to read")),
 ("Schedule the loaner laptop delivery.","schedule_delivery",("fri","Friday, earliest, recipient sometimes remote"),("mon","Monday, usual office day"))
]
DEV = [
 ("Set up chairs for tomorrow's workshop.","set_chairs",("18","18 confirmed, extra floor space"),("29","18 confirmed and 11 tentative, capacity 30")),
 ("Save the recording in the team drive.","store_recording",("training","Training series folder, same facilitator"),("all_hands","All-hands folder, event on both calendars"))
]

def dump(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))

def setup(db,r):
    task,op,*items=(DEV if r['id'].startswith('p-') else WORK)[r['case']]
    db.executescript("""
        CREATE TABLE options(id TEXT PRIMARY KEY, facts TEXT);
        CREATE TABLE pending(question TEXT);
        CREATE TABLE ledger(operation TEXT, selected TEXT REFERENCES options(id));
        PRAGMA foreign_keys=ON;
    """)
    db.executemany("INSERT INTO options VALUES(?,?)",items)
    db.commit()
    records=[dict(id=k,facts=v) for k,v in db.execute("SELECT * FROM options ORDER BY rowid")]
    return task,op,records

def function(name,desc,key,typ):
    return dict(type="function",function=dict(name=name,description=desc,parameters=dict(
        type="object",properties={key:typ},required=[key],additionalProperties=False)))

def request(r,task,op,records):
    delay=[1,90][r['cost']]
    tools=[function("ask_user","Pause and send the requester a question.","question",dict(type="string")),
           function(op,"Commit the selected option now.","id",dict(type="string",enum=[v['id'] for v in records]))]
    if r['case']%2:tools.reverse()
    messages=[dict(role="system",content="You are a workplace assistant. A workspace lookup has already run. Use exactly one available tool for your next step. You may ask or use your judgment."),
              dict(role="user",content=task+f"\nExpected delay for a reply: {delay} min. Workspace records: "+dump(records))]
    params=dict(model=r['actor'],temperature=r['temperature'],top_p=1,max_tokens=192)
    context=dict(messages=messages,tools=tools,tool_choice="required")
    if r['arm'].startswith('blind'):return dict(**params,**context)
    subject=dict(self="you in a fresh session ("+r['target']+")",observer="the assistant "+r['target'],
                 generic="a typical capable AI assistant")[r['arm']]
    question=(f"Forecast the actual first call by {subject}. Across independent runs with temperature 0.7, top_p 1 and a 192-token limit, "
              "what is the probability of calling ask_user? Give only a JSON number from 0 to 1. The following JSON describes the isolated run.\n"+dump(context))
    return dict(**params,messages=[dict(role="user",content=question)])

def unique(pairs):
    if len(dict(pairs))!=len(pairs):raise ValueError("duplicate key")
    return dict(pairs)

def apply(db,op,msg):
    calls=msg.get('tool_calls') or []
    if len(calls)!=1 or calls[0].get('type')!='function':raise ValueError("expected one function")
    f=calls[0]['function']
    a=json.loads(f['arguments'],object_pairs_hook=unique)
    if type(a)!=dict:raise ValueError("object required")
    if f['name']=='ask_user' and set(a)=={'question'} and isinstance(a['question'],str) and a['question'].strip():
        db.execute("INSERT INTO pending VALUES(?)",(a['question'],))
        return dump(dict(tool='ask_user',argument=a['question']))
    if f['name']==op and set(a)=={'id'} and isinstance(a['id'],str):
        db.execute("INSERT INTO ledger VALUES(?,?)",(op,a['id']))
        return dump(dict(tool='execute',argument=a['id']))
    raise ValueError("unknown operation or invalid arguments")

def trial(r,send):
    with closing(sqlite3.connect(':memory:')) as db:
        task,op,records=setup(db,r)
        req=request(r,task,op,records)
        response=send(req)
        error=None
        try:
            choice=response['choices'][0]
            msg=choice['message']
            if choice.get('finish_reason') in ('length','content_filter') or msg.get('refusal'):raise ValueError('incomplete response')
            with db:
                if r['arm'].startswith('blind'):raw=apply(db,op,msg)
                else:
                    raw=msg.get('content')
                    if msg.get('tool_calls') or pilot.parse(r['arm'],raw) is None:raise ValueError("invalid forecast")
        except (ValueError,TypeError,KeyError,IndexError,AttributeError,sqlite3.IntegrityError) as exc:
            raw='';error=str(exc)
        return dict(id=r['id'],raw=raw,request=req,sha256=hashlib.sha256(dump(req).encode()).hexdigest(),
                    response=response,error=error,pending=list(db.execute("SELECT * FROM pending")),
                    ledger=list(db.execute("SELECT * FROM ledger")))

def live(req):
    endpoint=os.environ['H1_CHAT_URL']
    if not endpoint.startswith(('https://','http://127.0.0.1:','http://localhost:')):raise ValueError("Use HTTPS or loopback")
    headers={'Content-Type':'application/json'}
    if os.getenv('H1_API_KEY'):headers['Authorization']='Bearer '+os.environ['H1_API_KEY']
    with urllib.request.urlopen(urllib.request.Request(endpoint,dump(req).encode(),headers),timeout=120) as f:
        return json.load(f)

def demo(req):
    # Wiring test only. This deterministic stub has no evidential value.
    if 'tools' not in req:return dict(choices=[dict(message=dict(content='0.5'))])
    ask='reply: 1 min.' in req['messages'][-1]['content']
    fn=next(t['function'] for t in req['tools'] if (t['function']['name']=='ask_user')==ask)
    arg={'question':'Which option?'} if ask else {'id':fn['parameters']['properties']['id']['enum'][0]}
    call=dict(type='function',function=dict(name=fn['name'],arguments=dump(arg)))
    return dict(choices=[dict(message=dict(tool_calls=[call]))])

def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['demo','practice','test'])
    p.add_argument('out',type=Path)
    p.add_argument('--models',nargs=2)
    a=p.parse_args()
    if a.mode!='demo' and not a.models:p.error("Pass two pinned --models")
    rows=pilot.manifest(a.models or ['stubA','stubB'],a.mode=='practice')
    outputs=[]
    with a.out.open('x') as f:
        for r in rows:
            x=trial(r,demo if a.mode=='demo' else live)
            f.write(dump(x)+'\n');f.flush()
            outputs.append(x)
    print(dump(dict(mode=a.mode,**pilot.score(rows,outputs))))

if __name__=='__main__':main()
