"""Exploratory. Does the wrong-ID gap grow with the size of the log? CPU only."""
import gzip
import json
import sys

import volume as v


def gap(m, s):
    return v.rate_gap(("wrong", m, s, "shown", "label"), ("wrong", m, s, "hidden", "label"))


def main(key):
    P = v.score(key, list(v.jobs(key)), json.loads(gzip.decompress((v.HERE / f"raw/{key}.json.gz").read_bytes()))["rows"])
    for m in (*v.MODES[key], "both modes"):
        for a, b in ((1, 10), (10, 30)):
            small, large = gap(m, a), gap(m, b)
            print(f"{key} {m}: gap at {b} orders minus gap at {a}", "%.2f [%.2f, %.2f] points" % v.interval(P, lambda ps: large(ps) - small(ps)))
        for s in (10, 30):
            f = v.rate_gap(("wrong", m, s, "shown", "label"), ("wrong", m, s, "shown", "number"))
            print(f"{key} {m}, {s} orders, reasoning shown: wrong ID minus misread number", "%.2f [%.2f, %.2f] points" % v.interval(P, f))


if __name__ == "__main__":
    main(sys.argv[1])
