"""Check the calibration path and give analyze.py the selected block."""
import hashlib,json,task,subprocess,sys,tempfile
from pathlib import Path
raw=Path('retry.jsonl').read_bytes()
rows=list(map(json.loads,raw.splitlines()))
print('retry',len(rows),hashlib.sha256(raw).hexdigest())
def actions(s):
    return {(i,r):t for i,k,r,a,t,m,g in rows if i<64 and a==s}
base=actions('base')
assert len(base)==64
original=[r for r in map(json.loads,Path('first.jsonl').read_text().splitlines()) if r[3]=='base']
assert original==[r for r in rows if r[0]<64 and r[3]=='base']
sel=None
for site in ['3','4','5']:
    for a in ['0.5','1','2','4']:
        z=actions(site+'/'+a)
        assert len(z)==64
        n=task.flips(base,z)
        print('site',site,'dose',a,'flips',n,'usable',task.usable(z))
        if task.usable(z) and task.usable(base) and 4<=n<=16:
            sel=site
            break
    if sel:break
if not sel:
    assert len(rows)==64+3*384 and max(r[0] for r in rows)<64
    print('calibration failed')
    sys.exit()
print('selected',sel,a,flush=True)
with tempfile.NamedTemporaryFile('w') as tmp:
    for r in rows:
        if r[0]<64 and r[3]!='base':
            if not r[3].startswith(sel+'/'):continue
            r[3]=r[3].split('/')[1]
        print(json.dumps(r),file=tmp)
    tmp.flush()
    subprocess.run([sys.executable,'analyze.py',tmp.name],check=True)
