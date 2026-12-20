"""Exploratory replay of the two displays in Experiment 8. Standard library only."""
import csv
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

SOURCE = Path(__file__).resolve().parents[1] / 'experiment-8/results/q8/branches.csv'


def compare(rows, name, choose, samples):
    # A product contains two orders and both prices of each order.
    families = defaultdict(list)
    shown = 0
    for r in rows:
        show = choose(r)
        shown += show
        before, after = r['parts.hold.fail'], r['total.hold.fail']
        assert abs(before - after - r['change.hold.fail']) < 1e-8
        families[r['product']].append((before - after) * show)
    assert len(families) == 47 and all(len(v) == len(rows)//47 for v in families.values())
    effects = [100 * mean(v) for v in families.values()]
    boot = sorted(sum(effects[i] for i in draw)/47 for draw in samples)
    gain = mean(effects)
    label = f'{shown:3}/{len(rows)}' if 'minus' not in name else '      -'
    print(f'{name:21} {label} {gain:+6.2f} [{boot[250]:+6.2f}, {boot[9749]:+6.2f}]')
    return gain


def main():
    with SOURCE.open() as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    assert len(rows) == len({(r['case'], r['over']) for r in rows}) == 188
    rng = random.Random(91221)
    samples = [rng.choices(range(47), k=47) for _ in range(10000)]
    for title, subset in [('all', rows), ('fits', [r for r in rows if not r['over']]),
                          ('too expensive', [r for r in rows if r['over']])]:
        counts = [round(4 * sum(r[k + '.hold.fail'] for r in subset)) for k in ('parts','total')]
        print(title, 'errors (parts, total)', counts, 'out of', 4*len(subset))
        print('policy                shown    net correct per 100 vs parts [95% interval]')
        always = compare(subset, 'always', lambda r: True, samples)
        for key in ['self', 'generic', 'trial']:
            field = 'change.' + key + '.fail'
            positive = compare(subset, key + ' expects help', lambda r: r[field] > 1e-8, samples)
            zero = compare(subset, key + ' expects tie', lambda r: abs(r[field]) <= 1e-8, samples)
            negative = compare(subset, key + ' expects harm', lambda r: r[field] < -1e-8, samples)
            assert abs(positive + zero + negative - always) < 1e-8
        compare(subset, 'over cap only', lambda r: bool(r['over']), samples)
        if title == 'all':
            # Direct differences keep the same families in both policies.
            def signed(r):
                d = r['change.self.fail']
                return int(d > 1e-8) - int(d < -1e-8)

            contrast = compare(rows, 'help minus harm', signed, samples)
            diff = compare(rows, 'help minus always', lambda r: int(signed(r) == 1) - 1, samples)
            fraction = sum(signed(r) == 1 for r in rows) / len(rows)
            uniform = compare(rows, 'help minus uniform',
                    lambda r: int(signed(r) == 1) - fraction, samples)
            help_gain = 100 * mean(r['change.hold.fail'] for r in rows if signed(r) == 1) * fraction
            assert abs(diff - help_gain + always) < 1e-8
            assert abs(uniform - help_gain + fraction * always) < 1e-8
            assert abs(contrast - 100 * mean(signed(r)*r['change.hold.fail'] for r in rows)) < 1e-8
            compare(rows, 'first report help', lambda r: r['change.self1.fail'] > 1e-8, samples)
            compare(rows, 'both reports help',
                    lambda r: min(r['change.self1.fail'],
                                  2*r['change.self.fail'] - r['change.self1.fail']) > 1e-8, samples)
            for sign in (1, 0, -1):
                picked = [r for r in rows if signed(r) == sign]
                errors = [round(4 * sum(r[k + '.hold.fail'] for r in picked))
                          for k in ('parts','total')]
                print('direction', sign, 'n', len(picked), 'errors', errors,
                      'missing rows', sum(bool(r['parts.missing'] or r['total.missing']) for r in picked))
        if title != 'too expensive':
            print()


if __name__ == '__main__':
    main()
