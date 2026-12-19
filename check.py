"""Check the saved experiments offline. This script writes only to a temporary copy."""
import base64
import gzip
import hashlib
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

def same_line(actual, saved, *, correlations=False):
    if actual == saved:
        return True
    # BLAS reduction order changes the last bit across CPU architectures.
    prefix = 'corr baseline & shift '
    if correlations and actual.startswith(prefix) and saved.startswith(prefix):
        try:
            return math.isclose(float(actual[len(prefix):]), float(saved[len(prefix):]),
                                rel_tol=0, abs_tol=1e-14)
        except ValueError:
            return False
    return False


def run(folder, *args, expected=None, correlations=False):
    process = subprocess.run([sys.executable, *args], cwd=folder, text=True,
                             capture_output=True, check=False)
    if process.returncode:
        sys.exit(process.stderr or process.stdout)
    if expected:
        actual = process.stdout.splitlines()
        saved = (folder / expected).read_text().splitlines()
        if len(actual) != len(saved):
            sys.exit(f"Output length differs from {expected}.")
        for i, (a, b) in enumerate(zip(actual, saved), 1):
            if not same_line(a, b, correlations=correlations):
                sys.exit(f"{expected} line {i}: expected {b!r}, got {a!r}.")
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
    run(folder,'diagnostic.py',expected='diagnostic.txt',correlations=True)
    review = Path(__file__).resolve().parent / 'review'
    run(review, 'score.py', expected='results.txt')
    run(review, 'audit.py', expected='audit.txt')
