"""Archive the original JSONL files, or restore them with python archive.py restore."""
from pathlib import Path
import base64,gzip,hashlib,sys
for p in sorted(Path('.').glob('*.sha256' if 'restore' in sys.argv else '*.jsonl')):
    if p.name=='cases.jsonl':continue
    name=p.stem
    if 'restore' in sys.argv:
        s=''.join(f.read_text() for f in sorted(Path('.').glob(name+'.part*')))
        raw=gzip.decompress(base64.b64decode(s))
        assert hashlib.sha256(raw).hexdigest()==p.read_text().strip()
        Path(name+'.jsonl').write_bytes(raw)
    else:
        raw=p.read_bytes()
        s=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
        for j in range(0,len(s),42000):Path(name+'.part%02d'%(j//42000)).write_text(s[j:j+42000])
        Path(name+'.sha256').write_text(hashlib.sha256(raw).hexdigest())
    print(name,hashlib.sha256(raw).hexdigest())
