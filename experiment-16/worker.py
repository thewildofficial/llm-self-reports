"""Paid collection only with --collect STAGE MODEL. The handle cache prevents paying twice."""
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))
from engine import generate, image

app = modal.App("reports-other-settings-16")
image = image.add_local_python_source("engine")


@app.function(image=image, gpu="L40S", max_containers=1, retries=0, timeout=3000)
def small(key, compressed):
    return generate(key, compressed)


@app.function(image=image, gpu="H200", max_containers=1, retries=0, timeout=1800)
def big(key, compressed):
    return generate(key, compressed)


if __name__ == "__main__":
    from collect import collect
    import settings
    if len(sys.argv) == 4 and sys.argv[1] == "--collect":
        stage, key = sys.argv[2:]
        import transfer
        rows = getattr(settings if stage == "pilot" else transfer, stage)()
        if stage != "audit":
            assert settings.digest(rows, settings.SEEDS[stage][key]) in (HERE / "plan.md").read_text() + (HERE / "plan-2.md").read_text()
        (HERE / "raw" / stage).mkdir(parents=True, exist_ok=True)
        collect(rows, (key,), HERE / "raw" / stage, settings.SEEDS[stage], {"q8": small, "q32": big}, project=app,
                cache_group=f"settings16-{stage}-{key}")
