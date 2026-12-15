"""Restore the original output bytes, from within wide/."""
import base64, gzip, hashlib
from pathlib import Path
for name in ['q8','o7']:
    raw=gzip.decompress(base64.b64decode(''.join(p.read_text() for p in sorted(Path('.').glob(name+'.part*')))))
    assert hashlib.sha256(raw).hexdigest()==Path(name+'.sha256').read_text().strip()
    Path(name+'.jsonl').write_bytes(raw)
