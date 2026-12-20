"""Paid collection only with --collect. Use a separate handle cache."""
import sys
from pathlib import Path

import modal

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'experiment-4'))
from engine import image, generate

app = modal.App("reports-dispatch-10")


@app.function(image=image.add_local_python_source("engine"), gpu="L40S",
              max_containers=2, retries=0, timeout=900)
def sample(key, compressed):
    return generate(key, compressed)


if __name__ == '__main__':
    from collect import collect
    from dispatch import jobs, SEEDS, HERE, checks, digest
    checks()
    assert all(digest(key) in (HERE/'plan.md').read_text() for key in SEEDS)
    if sys.argv[1:] == ['--collect']:
        collect(list(jobs()), tuple(SEEDS), HERE/'raw', SEEDS,
                dict.fromkeys(SEEDS, sample), project=app, cache_group='dispatch10')
