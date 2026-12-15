import modal, json, hashlib, gzip, base64
from pathlib import Path

app = modal.App("reports-scope-1")
image = (modal.Image.debian_slim(python_version="3.11")
    .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1",
                 "peft==0.17.1","huggingface_hub==0.36.0")
    .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120",
          "HF_XET_HIGH_PERFORMANCE":"1"}))

@app.function(image=image,gpu="H200",max_containers=1,retries=0,timeout=840)
def infer(tasks):
    import torch, time
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from peft import PeftModel
    start=time.monotonic()
    sub=["deft-raptor/checkpoint-"+s for s in ("1000","3000")]
    path=snapshot_download("datkinson/identifying-introspection",
        allow_patterns=[s+"/adapter*"+ext for s in sub for ext in (".json",".safetensors")])
    for s in sub:
        assert (Path(path)/s/"adapter_model.safetensors").exists(),list(Path(path).rglob("adapter*"))[:6]
    base=snapshot_download("Qwen/Qwen3-32B",allow_patterns=["*.json","*.safetensors","*.txt","*.jinja"],max_workers=6)
    print("revisions",path,base,flush=True)
    tok=AutoTokenizer.from_pretrained(base,padding_side="left")
    net=AutoModelForCausalLM.from_pretrained(base,torch_dtype=torch.bfloat16,device_map={"":"cuda:0"},
                                              attn_implementation="sdpa").eval()
    ids=[tok.encode(c,add_special_tokens=False) for c in "AB"]
    assert all(len(t)==1 for t in ids)
    prompts=[]
    for report,messages in tasks:
        prompts.append(tok.apply_chat_template(messages,enable_thinking=False,tokenize=False,
            add_generation_prompt=not report,continue_final_message=report))
    out=dict(revisions=[Path(p).name for p in (base,path)],gpu=torch.cuda.get_device_name(),
             template_hash=hashlib.sha256(json.dumps(prompts).encode()).hexdigest())
    with torch.inference_mode():
        for step in ["1000","3000","base"]:
            if step=="1000":
                net=PeftModel.from_pretrained(net,path+"/"+sub[0],adapter_name="early")
            elif step=="3000":
                net.load_adapter(path+"/"+sub[1],adapter_name="late")
                net.set_adapter("late")
            else:
                net=net.unload()
            net.eval()
            answers=[None]*len(tasks)
            for report in [False,True]:
                idx=[i for i,(r,_) in enumerate(tasks) if r==report]
                for j in range(0,len(idx),40):
                    ix=idx[j:j+40]
                    x=tok([prompts[i] for i in ix],padding=True,return_tensors="pt").to("cuda")
                    if report:
                        y=net.generate(**x,max_new_tokens=100,do_sample=False,pad_token_id=tok.pad_token_id)
                        vals=['{"'+s for s in tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True)]
                    else:
                        z=net(**x,logits_to_keep=1,use_cache=False).logits[:,-1].float()
                        a,b=z[:,ids[0][0]],z[:,ids[1][0]]
                        vals=torch.stack((a-b,(torch.logaddexp(a,b)-z.logsumexp(1)).exp()),1).tolist()
                    for i,v in zip(ix,vals):
                        answers[i]=v
                print(step,report,round(time.monotonic()-start),flush=True)
            out[step]=answers
    out["seconds"]=round(time.monotonic()-start)
    return out

if __name__=="__main__":
    import design
    tasks=[]
    for q in design.questions():
        report=q["framing"]!="choice"
        m=[dict(role="system",content=design.SYSTEM_PROMPT),dict(role="user",content=q["prompt"])]
        if report:
            m.append(dict(role="assistant",content=design.REPORT_PREFILL))
        tasks.append((report,m))
    assert len(tasks)==1040
    with modal.enable_output(),app.run():
        output=infer.remote(tasks)
    raw=json.dumps(output,allow_nan=False).encode()
    Path("responses.json").write_bytes(raw)
    print("digest",hashlib.sha256(raw).hexdigest(),output["seconds"])
    encoded=base64.b64encode(gzip.compress(raw)).decode()
    for i in range(0,len(encoded),3000):
        print("DATA1",i,encoded[i:i+3000])
