"""Check the saved experiments offline. This script writes only to a temporary copy."""
import base64
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

def run(folder, *args, expected=None):
    process = subprocess.run([sys.executable, *args], cwd=folder, text=True,
                             capture_output=True, check=False)
    if process.returncode:
        sys.exit(process.stderr or process.stdout)
    if expected and process.stdout.splitlines() != (folder / expected).read_text().splitlines():
        sys.exit(f"Output differs from {expected}. Check the package versions and the input files.")
    print(folder.name, *args, 'OK', flush=True)

def verify(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        sys.exit('The file checksum differs from the saved value.')

with tempfile.TemporaryDirectory() as temp:
    src = Path(__file__).resolve().parent / 'archive'
    root = Path(temp) / 'archive'
    shutil.copytree(src, root, ignore=shutil.ignore_patterns('__pycache__', 'runs', '.venv'))
    run(root, '-m', 'unittest')
    run(root, 'records.py')
    run(root / 'h1', '-m', 'unittest')
    run(root / 'wide', 'unpack.py')
    run(root / 'wide', 'analyze.py')
    run(root / 'openh1', 'archive.py', 'restore')
    run(root / 'openh1', 'analyze.py', expected='out.txt')
    run(root / 'openh1', 'specificity.py', expected='second.txt')
    folder = root / 'flips'
    verify((folder/'first.jsonl').read_bytes(),'84a35f99dc4ddeef016d081530b986b66f52e3b504984a482ddc70255937f2bf')
    data = gzip.decompress(base64.b64decode((folder/'retry.gz.b64').read_bytes()))
    verify(data,'91176c7d65316dd3712493b1b580ba875a61d25c6923d4ecefdb9c0a1add3bec')
    (folder/'retry.jsonl').write_bytes(data)
    run(folder,'task.py')
    run(folder,'analyze.py','first.jsonl')
    run(folder,'validate_run.py',expected='results.txt')
    run(folder,'diagnostic.py',expected='diagnostic.txt')
    review = Path(__file__).resolve().parent / 'review'
    run(review, 'score.py', expected='results.txt')
    run(review, 'audit.py', expected='audit.txt')
