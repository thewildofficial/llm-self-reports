"""Keep client files out of the remote worker."""

import modal
from engine import generate, image

app = modal.App("reports-billing-8")
runtime = image.add_local_python_source("shop", "offers", "billing_flow", "engine")


@app.function(image=runtime, gpu="H100", timeout=1800, retries=0, max_containers=1)
def run8(key, compressed):
    from billing_flow import run

    return generate(key, compressed, run)


@app.function(image=runtime, gpu="H200", timeout=2300, retries=0, max_containers=1)
def run32(key, compressed):
    from billing_flow import run

    return generate(key, compressed, run)
