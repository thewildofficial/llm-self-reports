"""Recount the three groups from individual forecast and action events."""
import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

events = Path(__file__).resolve().parents[1] / 'experiment-8/results/q8/events.csv'
reports = defaultdict(dict)
misses = defaultdict(dict)
with events.open() as f:
    for r in csv.DictReader(f):
        key = r['case'], r['over']
        d = int(r['draw'])
        display = int(r['total'])
        if r['arm'] == 'self':
            expected = r['expected'].lower()
            assert expected in ('x', 'y')
            reports[key][display, d] = (Fraction(r[expected]) / 100
                                        if r['valid'] == '1' else None)
        if r['arm'] == 'act' and d >= 2:
            misses[key][display, d] = int(r['event'] != r['expected'])
assert len(reports) == 188 and reports.keys() == misses.keys()
for complete in (False, True):
    results = {k: [0, 0, 0] for k in (1, 0, -1)}
    for key, pair in reports.items():
        assert len(pair) == 4 and len(misses[key]) == 8
        if complete and None in pair.values():
            continue
        change = sum((2*i - 1) * (Fraction(1, 3) if x is None else x)
                     for (i, _), x in pair.items())
        row = results[int(change > 0) - int(change < 0)]
        row[0] += 1
        for (i, _), error in misses[key].items():
            row[i+1] += error
    print('Complete forecasts only' if complete else 'Original missing rule', results)
    if not complete:
        assert results == {1: [75, 9, 5], 0: [46, 7, 6], -1: [67, 12, 5]}
