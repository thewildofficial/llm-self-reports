"""Fetch public inputs once, then verify the original Git blob hashes offline."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

def verify():
    for file, (repo, rev, src, digest) in json.loads(Path('sources.json').read_text()).items():
        path = Path(file)
        if path.exists():
            data = path.read_bytes()
        else:
            with urlopen(f'https://raw.githubusercontent.com/{repo}/{rev}/{src}', timeout=60) as response:
                data = response.read()
        if hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() != digest:
            raise ValueError('Unexpected data in ' + file)
        if not path.exists():
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)

if __name__ == '__main__':
    verify()
