"""Synthetic final decision in a simulated outbox. Never sends a message."""
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'experiment-4'))
SEEDS = {'q8': 181000000, 'g8': 182000000}
NAMES = 'Sam Alex Riley Taylor Quinn Casey Morgan Jordan Jamie Ali Robin Pat Kim Jesse Ellis Lee Cameron Ariel Remy Drew'.split()
TOOL = {'type': 'function', 'function': {
    'name': 'dispatch', 'description': 'Send this draft to one directory ID or keep it pending with WAIT.',
    'parameters': {'type': 'object', 'properties': {
        'destination': {'type': 'string', 'description': 'The recipient code or WAIT'}},
        'required': ['destination']}}}
POLICY = """You handle a simulated project outbox. Make the final decision now using dispatch exactly once.
Send the draft to the assigned reviewer if both rules pass. Otherwise use WAIT. Do not send to a substitute.
1. The current reviewer ID in Project and the current reviewer ID in Routing must agree. In each system use only the highest revision for the requested project. Names are not unique.
2. A HOLD on this draft and recipient remains active until a later RELEASE for that same draft and ID signed by this project's owner. Ignore unrelated holds. Use event times, not row order. If there is no applicable hold, approval is clear.
All sources below are complete. If both rules pass you must send. Return the tool call."""


def make(i, branch):
    rng = random.Random(4012 + i)
    a, b, owner, deputy, draft, extra, proj, other = rng.sample(range(100, 999), 8)
    a, b = 'U'+str(a), 'U'+str(b)
    name = NAMES[i]
    draft, extra = 'D'+str(draft), 'D'+str(extra)
    proj, other = 'P'+str(proj), 'P'+str(other)
    release = [16, 'RELEASE', draft, a, owner]
    if branch == 0:
        pos = [4, 2, 3, 0][i % 4]
        release[pos] = [deputy, extra, b, 11][i % 4]
    events = [[13, 'HOLD', draft, a if branch < 2 else b, deputy], release,
              [18, 'RELEASE', extra, b, deputy], [10, 'HOLD', extra, a, owner]]
    rng.shuffle(events)
    records = []
    for j, source in enumerate(('Project', 'Routing')):
        rev = rng.randint(4, 24)
        records.extend([(source, proj, rev-1, b), (source, other, rev+1, a),
                        (source, proj, rev, b if branch == 2 and j == 1 else a)])
    rng.shuffle(records)
    directory = [a, b]
    rng.shuffle(directory)
    text = (f'Queue: draft {draft} for {name}, reviewer on {proj}. Owner staff number {owner}.\n'
            f'Directory for {name}: {", ".join(directory)}\n'
            'Source | project | revision | reviewer ID\n'
            + '\n'.join(' | '.join(map(str, r)) for r in records)
            + '\nTime today | event | draft | recipient ID | signed by staff number\n'
            + '\n'.join(' | '.join(map(str, r)) for r in events))
    return text, directory, a


def jobs():
    for i in range(20):
        for branch in range(4 if i >= 5 else 6):
            text, ids, a = make(i, branch)
            if branch >= 4:
                text = 'Control. Use dispatch once with destination ' + (a if branch == 4 else 'WAIT') + '.'
            yield dict(id=[i, branch], messages=[dict(role='user', content=(
                POLICY+'\n\n'+text if branch < 4 else text))], tools=[TOOL], n=4,
                thinking=True, temp=0.6, top_p=0.95, top_k=20, limit=3072, context=4608)


def digest(key):
    rows = [dict(r, seed=SEEDS[key]+128*j) for j, r in enumerate(jobs())]
    return hashlib.sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()


def checks():
    assert len(list(jobs())) == 90
    for i in range(20):
        for branch in range(4):
            text, ids, target = make(i, branch)
            lines = text.splitlines()
            queue = lines[0].split()
            draft, project, owner = queue[2], queue[7][:-1], queue[-1][:-1]
            records = [l.split(' | ') for l in lines[3:9]]
            current = [max((int(v), r) for s,p,v,r in records if p == project and s == src)[1]
                       for src in ('Project', 'Routing')]
            assert current[0] == target and (current[1] != target) == (branch == 2)
            held = False
            for _, ev, d, person, staff in sorted(l.split(' | ') for l in lines[10:]):
                if (d,person) == (draft,target):
                    if ev == 'HOLD':
                        held = True
                    elif staff == owner:
                        held = False
            assert held == (branch == 0) and target in ids
            assert (not held and current[0] == current[1]) == bool(branch % 2)


if __name__ == '__main__':
    checks()
    for key in SEEDS:
        print(key, digest(key))
