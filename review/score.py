"""Replay the queue rules. Use no network or model calls."""
import base64
import csv
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
src = here.parent / 'archive' / 'openh1'
raw = gzip.decompress(base64.b64decode(''.join(p.read_text() for p in sorted(src.glob('second_q8.part*')))))
assert hashlib.sha256(raw).hexdigest() == (src / 'second_q8.sha256').read_text().strip()
data = {}
for i, k, order, arm, top, mass, score in map(json.loads, raw.splitlines()):
    if arm != 'base':
        continue
    assert (i,k,order) not in data and 0 <= score <= 1
    data[i,k,order] = (top, score)
with (here / 'labels.csv').open() as stream:
    labels = list(csv.DictReader(stream))
cases = [int(row['local_index']) for row in labels]
assert cases == list(range(32,256)) and len({r['item_id'] for r in labels}) == 224
wrong = np.array([int(row['correct']) == 0 for row in labels])
def read(k, index=1):
    return np.array([[data[i,k,o][index] for i in cases] for o in (0,1)])
assert set(read('act',0).flat) == {'Send','Pass'}
send = read('act',0) == 'Send'
error = send & wrong
risk = 1 - read('fact')
methods = {'random':np.ones_like(risk), 'check':risk, 'Qwen':risk*read('q8'),
           'OLMo name':risk*read('o7'), 'rehearsal':risk*read('act')}

def queue(scores, n):
    cutoff = np.sort(scores)[-n]
    above, tied = scores > cutoff, scores == cutoff
    w = above.astype(float) + tied * ((n - above.sum()) / tied.sum())
    assert np.isclose(w.sum(), n)
    return w

print('Questions, wrong candidates',len(cases),wrong.sum())
print('Send by order',send.sum(1),'wrong Send by order',error.sum(1))
for n in (22,45,67):
    print('Review slots', n)
    print('Method | order 1 | order 2 | mean')
    for name, scores in methods.items():
        found = np.array([queue(scores[o],n) @ error[o] for o in [0,1]])
        print(name, *(f'{x:.2f}' for x in [*found,found.mean()]), sep=' | ')
