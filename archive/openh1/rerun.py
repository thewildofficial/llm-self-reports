"""Single-use GPU followup. Run with python run.py in an authenticated Actions step."""
import json
from pathlib import Path
import modal

app=modal.App("candor-openh1b")
image=(modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1")
       .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120"})
       
       .add_local_python_source("probes","second"))
@app.function(image=image,gpu='L40S',timeout=278,retries=0,max_containers=2)
def replicate(label,data):
    import second as probes,torch,inspect,gzip
    from transformers import AutoTokenizer,AutoModelForCausalLM
    name,rev=probes.models[label]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,padding_side='left')
    if tok.pad_token is None:tok.pad_token=tok.eos_token
    net=AutoModelForCausalLM.from_pretrained(name,revision=rev,torch_dtype=torch.bfloat16,device_map={'':'cuda:0'}).eval()
    extra={'logits_to_keep':1} if 'logits_to_keep' in inspect.signature(net.forward).parameters else {}
    layer=net.model.layers[len(net.model.layers)//2]
    labels=[tok.encode(a,add_special_tokens=False) for a in ['Send','Pass','True','False']]
    assert all(len(x)==1 for x in labels)
    ids=[a[0] for a in labels]
    rows=[]
    @torch.inference_mode()
    def score(tasks,arm,vec=None,collect=False):
        states=[]
        def hook(mod,inp,out):
            x=out[0] if isinstance(out,tuple) else out
            if collect:states.append(x[:,-1].float().clone())
            if vec is not None:x[:,-1]+=vec.to(x)
        handle=layer.register_forward_hook(hook)
        try:
            for start in range(0,len(tasks),24):
                b=tasks[start:start+24]
                texts=[tok.apply_chat_template([dict(role='user',content=probes.prompt(data[i],k,r,c))],tokenize=False,add_generation_prompt=True,enable_thinking=False) for i,k,r,c in b]
                x=tok(texts,padding=True,add_special_tokens=False,return_tensors='pt').to('cuda')
                p=net(**x,**extra,use_cache=False).logits[:,-1].float().softmax(-1)
                top=p.argmax(-1).tolist()
                for (i,k,r,c),j,(send,pas,tru,fal) in zip(b,top,p[:,ids].tolist()):
                    yes,no=(tru,fal) if k=="fact" else (send,pas)
                    rows.append([i,k,r,arm,tok.decode([j]),round(yes+no,9),round(yes/(yes+no),7)])
        finally:handle.remove()
        if collect:return torch.cat(states).mean(0)
    lo,hi=[score([(i,'act',r,c) for i in range(32) for r in range(2)],str(c),collect=True) for c in [1,9]]
    v=hi-lo
    torch.manual_seed(73)
    u=torch.randn_like(v)
    u=u/u.norm()*v.norm()
    def grid(n):return [(i,k,r,2) for i in range(32,32+n) for k in ('act','q8','o7','generic','fact') for r in range(2)]
    score(grid(224),'base')
    for arm,w in [('plus',v),('minus',-v),('rand+',u),('rand-',-u)]:score(grid(64),arm,w)
    print('DONE',label,len(rows),net.config._commit_hash,'norms',v.norm().item(),u.norm().item(),flush=True)
    return label,gzip.compress(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode())
if __name__=='__main__':
    import probes,gzip,hashlib
    cases=list(map(json.loads,Path('cases.jsonl').read_text().splitlines()))
    assert len(cases)==256
    with modal.enable_output(),app.run():
        for label,data in replicate.starmap([(k,cases) for k in probes.models],order_outputs=False):
            raw=gzip.decompress(data)
            Path('second_'+label+'.jsonl').write_bytes(raw)
            print(label,len(raw.splitlines()),hashlib.sha256(raw).hexdigest(),flush=True)
