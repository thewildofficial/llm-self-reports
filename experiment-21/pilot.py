"""Setup check on planted Experiment 19 logs: speed, answer length and answer format. No real mistakes are used."""
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "experiment-19")]
import volume


def jobs():
    for mode in ("high", "low"):
        for group in range(4):
            for context in volume.CONTEXT:
                chosen = volume.batch(30, group, 0)
                yield dict(id=[mode, 30, context, group, 0], messages=volume.ask(chosen, context), n=1, mode=mode, limit=24576, context=65536)


if __name__ == "__main__":
    rows = [dict(r, seed=440000000 + 128 * i) for i, r in enumerate(jobs())]
    Path(sys.argv[1]).write_bytes(gzip.compress(json.dumps(rows, separators=(",", ":")).encode(), mtime=0))
    print(len(rows), "requests")
