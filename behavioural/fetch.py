"""Fetch public inputs into behavioural/data/ and verify Git blob SHA-1 hashes."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def verify():
    sources = json.loads((ROOT / "sources.json").read_text())
    for rel, (repo, rev, src, digest) in sources.items():
        path = ROOT / rel
        if path.exists():
            data = path.read_bytes()
        else:
            url = f"https://raw.githubusercontent.com/{repo}/{rev}/{src}"
            with urlopen(url, timeout=60) as response:
                data = response.read()
        actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if actual != digest:
            raise ValueError(f"Hash mismatch for {rel}: expected {digest}, got {actual}")
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print(f"Verified {len(sources)} files.")


if __name__ == "__main__":
    verify()
