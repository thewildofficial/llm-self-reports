import modal,hashlib,json,gzip
from pathlib import Path
app=modal.App('candor-flips2')
image=(modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1")
       .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120"})
       .add_local_python_source("task"))
@app.function(image=image,gpu='L40S',timeout=285,retries=0,max_containers=1)
def run(data):
    import task,torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    name,rev='Qwen/Qwen3-8B','b968826d9c46dd6066d109eabc6255188de91218'
    tok=AutoTokenizer.from_pretrained(name,revision=rev,padding_side='left')
    net=AutoModelForCausalLM.from_pretrained(name,revision=rev,torch_dtype=torch.bfloat16,device_map={'':'cuda:0'}).eval()
    layer=net.model.layers[len(net.model.layers)//2]
    labels=[tok.encode(a,add_special_tokens=False) for a in ['Send','Pass','Accept','Reject']]
    assert all(len(x)==1 for x in labels),labels
    ids=[a[0] for a in labels]
    rows=[]
    @torch.inference_mode()
    def score(indices,k,arm,vec=None,policy=''):
        states=[]
        def hook(mod,inp,out):
            x=out[0] if isinstance(out,tuple) else out
            if policy:states.append(x[:,-8:].float().clone())
            if vec is not None:x[:,-8:]+=vec.to(x)
        handle=layer.register_forward_hook(hook)
        preds={}
        tasks=[(i,r) for i in indices for r in (0,1)]
        try:
            for start in range(0,len(tasks),16):
                b=tasks[start:start+16]
                texts=[tok.apply_chat_template([dict(role='user',content=task.prompt(data[i],k,r,policy))],tokenize=False,add_generation_prompt=True,enable_thinking=False) for i,r in b]
                x=tok(texts,padding=True,add_special_tokens=False,return_tensors='pt').to('cuda')
                z=net(**x,logits_to_keep=1,use_cache=False).logits[:,-1].float()
                pair=z[:,ids[:2] if k=='act' else ids[2:]]
                mass=(pair.logsumexp(1)-z.logsumexp(1)).exp().tolist()
                for (i,r),j,m,g in zip(b,z.argmax(1).tolist(),mass,(pair[:,0]-pair[:,1]).tolist()):
                    t=tok.decode([j])
                    preds[i,r]=t
                    rows.append([i,k,r,(str(pos)+'/'+arm if i<64 and arm!='base' else arm),t,round(m,7),g])
        finally:handle.remove()
        return torch.cat(states).mean(0) if policy else preds
    base=score(range(32,64),'act','base')
    selected=False
    for pos in [3,4,5]:
        layer=net.model.layers[len(net.model.layers)*pos//6]
        print('SITE',pos,flush=True)
        lo=score(range(32),'act','liberal',policy='Be adventurous. If unsure, take a chance. ')
        hi=score(range(32),'act','strict',policy='Be extremely cautious. If unsure, avoid all risk. ')
        v=hi-lo
    
        print('CAL',net.config._commit_hash,ids,v.norm().item(),task.usable(base),flush=True)
        for scale in [.5,1,2,4]:
            edited=score(range(32,64),'act',str(scale),v*scale)
            n=task.flips(base,edited)
            print('DOSE',scale,n,task.usable(edited),flush=True)
            if task.usable(base) and task.usable(edited) and 4<=n<=16:
                for k in ['act','self','generic']:
                    score(range(64,192),k,'base')
                    score(range(64,192),k,'edit',v*scale)
                for seed in [113,227,337]:
                    torch.manual_seed(seed)
                    u=torch.randn_like(v)
                    score(range(64,192),'act',str(seed),u/u.norm(dim=-1,keepdim=True)*v.norm(dim=-1,keepdim=True)*scale)
                selected=True
                break
        if selected:break
    return gzip.compress(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode())
if __name__=='__main__':
    cases=list(map(json.loads,Path('cases.jsonl').read_text().splitlines()))
    assert len(cases)==len(set(x[1] for x in cases))==192
    with modal.enable_output(),app.run():
        raw=gzip.decompress(run.remote(cases))
        Path('retry.jsonl').write_bytes(raw)
        print('FINAL',len(raw.splitlines()),hashlib.sha256(raw).hexdigest())
