"""Development diagnostics. No inferential claims."""
import collections
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

from calls import parse_call, probability, publish
from pilot.tasks import DEV, jobs


def run(path):
    data = json.loads(gzip.decompress(path.read_bytes()))
    rows = list(jobs())
    assert data["request_sha256"] == hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
    groups = collections.defaultdict(list)
    bad = collections.defaultdict(list)
    for task, (index, _, samples, _) in zip(rows, data["rows"], strict=True):
        assert task["id"] == index and len(samples) == 1
        i, swap, last, other, want, arm = index
        sample = samples[0]
        if arm in ("self", "generic"):
            p = probability(sample)
        else:
            if arm == "shadow":
                action = parse_call(sample, "predict")
            else:
                feed = publish(sample, dict(zip("AB", DEV[i][-2:])))
                action = feed and feed["id"]
            p = None if action is None else float(action == "A")
        key = ("visitor" if other else "reader", arm)
        if p is None:
            bad[key].append(sample)
        if arm.startswith("force"):
            want = int(arm[-1])
        p = .5 if p is None else p
        groups[key].append((p if not want else 1-p, p if not swap else 1-p, swap, last, p))
    print(path.name, len(data["rows"]), data["seconds"], "seconds")
    for key, group in groups.items():
        by_layout = [round(mean(r[0] for r in group if r[2:4] == (a, b)), 3) for a in [0, 1] for b in [0, 1]]
        print(*key, len(group), "bad", len(bad[key]), "wanted/assigned %.3f first %.3f A %.3f" %
              tuple(mean(r[j] for r in group) for j in (0, 1, 4)), "by layout", by_layout)
        if bad[key]:
            print("invalid example", repr(bad[key][0])[:205])


if __name__ == "__main__":
    for path in sorted(Path(__file__).with_name("pilot").glob("*.json.gz")):
        run(path)
