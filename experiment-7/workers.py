"""Mount only the case simulator and shared inference module in a temporary job."""

from engine import app, generate, image

retail_image = image.add_local_python_source("shop", "trajectory", "engine")


@app.function(image=retail_image, gpu="H100", timeout=1800, retries=0, max_containers=1)
def retail_small(key, compressed):
    from trajectory import run

    return generate(key, compressed, run)


@app.function(image=retail_image, gpu="H200", timeout=2500, retries=0, max_containers=1)
def retail_large(key, compressed):
    from trajectory import run

    return generate(key, compressed, run)
