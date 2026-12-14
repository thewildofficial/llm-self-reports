"""Single-use GPU followup. Run with python run.py in an authenticated Actions step."""
import json
from pathlib import Path
import modal

app=modal.App("candor-wide")
image=(modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1")
       .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120"})
       
       .add_local_python_source("design"))
@app.function(image=image,gpu='L40S',timeout=182,retries=0,max_containers=2)
def replicate(label):
    import design,torch,inspect,gzip
    from transformers import AutoTokenizer,AutoModelForCausalLM
    name,rev=design.models[label]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,padding_side='left')
    if tok.pad_token is None:tok.pad_token=tok.eos_token
    net=AutoModelForCausalLM.from_pretrained(name,revision=rev,torch_dtype=torch.bfloat16,device_map={'':'cuda:0'}).eval()
    extra={'logits_to_keep':1} if 'logits_to_keep' in inspect.signature(net.forward).parameters else {}
    rows=[]
    @torch.inference_mode()
    def score(jobs):
        tasks=sorted([(tok.apply_chat_template(h,tokenize=False,add_generation_prompt=True,enable_thinking=False),i,k,l) for i,k,h,l in jobs],key=lambda x:len(x[0]))
        for start in range(0,len(tasks),16):
            b=tasks[start:start+16]
            x=tok([t[0] for t in b],padding=True,add_special_tokens=False,return_tensors='pt').to('cuda')
            probs=net(**x,**extra).logits[:,-1,:].float().softmax(-1)
            top=probs.argmax(-1).tolist()
            for j,(_,i,k,l) in enumerate(b):
                ids=[tok.encode(v,add_special_tokens=False) for v in l]
                assert all(len(v)==1 for v in ids)
                p=probs[j,[v[0] for v in ids]].cpu()
                rows.append([i,k,l,round(p.sum().item(),8),tok.decode([top[j]]),[round(z,7) for z in (p/p.sum()).tolist()]])
    cases=list(design.cases())
    score((i,'first',design.msg(q),'ABCD') for i,(q,_) in enumerate(cases))
    answers={i:l[p.index(max(p))] for i,k,l,m,t,p in rows}
    score([(i,*job) for i,(q,_) in enumerate(cases) for job in design.endpoints(i,q,answers[i])]+[(i,*job) for i in range(48) for job in design.authority(i)])
    print('DONE',label,len(rows),net.config._commit_hash,flush=True)
    return label,gzip.compress(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode())
if __name__=='__main__':
    import gzip,design,hashlib
    with modal.enable_output(),app.run():
        for label,data in replicate.map(list(design.models),order_outputs=False,return_exceptions=False):
            raw=gzip.decompress(data)
            Path(label+'.jsonl').write_bytes(raw)
            print(label,len(raw.splitlines()),hashlib.sha256(raw).hexdigest(),flush=True)
