"""Single-use GPU followup. Run with python modal_screen.py in an authenticated Actions step."""
import json
from pathlib import Path
import modal

app=modal.App("candor-pilot-followup")
image=(modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1")
       .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120"})
       .add_local_python_source("pilot","screen","labels","followup"))

@app.function(image=image,gpu="L40S",timeout=600,retries=0,max_containers=1)
def replicate():
    import followup, screen, torch, gzip
    assert torch.cuda.is_available()
    rows=screen.validate(screen.design())
    assert screen.p.sha(screen.p.dump(rows))=="5c516a6f1b0a106044d18037810009240dfede0a140ca26fc666d218b1402d47"
    result=followup.run("Qwen/Qwen3-4B-Instruct-2507","/tmp/followup.jsonl",8)
    return result,gzip.compress(Path("/tmp/followup.jsonl").read_bytes())

if __name__=="__main__":
    import gzip
    if Path("followup.jsonl").exists():raise FileExistsError("followup.jsonl")
    with modal.enable_output(), app.run():
        result,raw=replicate.remote()
    Path("followup.jsonl").write_bytes(gzip.decompress(raw))
    print("FINAL",json.dumps(result))
