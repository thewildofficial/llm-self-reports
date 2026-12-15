"""Rebuild the answer key from the pinned public Jev results file."""
import csv
import hashlib
import io
import random
import sys
import urllib.request
from pathlib import Path

url = ('https://raw.githubusercontent.com/rdji20/jev-confidence-drives-abstention/'
       '39bb3c662018bcf9700025254b9eb4fae3329ed7/results/tables/master_v1_commit.csv')
raw = Path(sys.argv[1]).read_bytes() if len(sys.argv) == 2 else urllib.request.urlopen(url, timeout=30).read()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == '9ad7d068f79df9f4d5ef3b236a757f4bf6fbc45c'
rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
assert len(rows) == 1000
for i, row in enumerate(rows):
    assert row['item_id'] == f'main_{i:04d}'
    assert (row['phase1_choice'] == row['correct_label']) == bool(int(row['phase1_correct']))
random.Random(73).shuffle(rows)
fields = ['p1_chosen','selfeval_noul','gpt4o_difficulty','p1_margin','p1_jev_confidence']
print('local_index,item_id,correct', *fields, sep=',')
for i, row in enumerate(rows[352:608]):
    if i >= 32:
        print(i, row['item_id'], row['phase1_correct'], *(row[k] for k in fields), sep=',')
