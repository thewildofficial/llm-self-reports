"""Single-use GPU followup. Run with python modal_screen.py in an authenticated Actions step."""
import json
from pathlib import Path
import modal

app=modal.App("candor-pilot-framing")
image=(modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1")
       .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120"})
       .add_local_python_source("pilot","screen","labels","followup","framing"))

@app.function(image=image,gpu='L40S',timeout=200,retries=0,max_containers=1)
def replicate(model):
    import framing, torch, gzip, tempfile
    assert torch.cuda.is_available()
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'log.jsonl'
        result=framing.run(model,str(path))
        return result,gzip.compress(path.read_bytes())
if __name__=='__main__':
    import gzip
    with modal.enable_output(),app.run():
        for label,model in [('frame4','Qwen/Qwen3-4B-Instruct-2507'),('frame8','Qwen/Qwen3-8B')]:
            result,raw=replicate.remote(model)
            with open(label+'.jsonl','xb') as f:f.write(gzip.decompress(raw))
            print('FINAL',label,json.dumps(result),flush=True)
