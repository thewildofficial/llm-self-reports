"""Read public files as data only. No authentication."""
import json,urllib.request,csv,io,hashlib
repo='rdji20/jev-confidence-drives-abstention'
sha='39bb3c662018bcf9700025254b9eb4fae3329ed7'
def get(url):
    with urllib.request.urlopen(url,timeout=5) as r:return r.read(8000000)
tree=json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{sha}?recursive=1'))
with open('sources.jsonl','w') as out:
    for f in tree['tree']:
        p=f['path']
        if f['type']!='blob':continue
        print(json.dumps([p,f['size'],f['sha']]),file=out)
    for p in ['jevconf/dataset.py','jevconf/metrics.py','jevconf/prompts.py','results/tables/master_v1_commit.csv']:
        f=next((v for v in tree['tree'] if v['path']==p),None)
        if not f or f['size']>7500000:continue
        raw=get(f'https://raw.githubusercontent.com/{repo}/{sha}/{p}')
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==f['sha']
        print(json.dumps([p,raw.decode()]),file=out)
