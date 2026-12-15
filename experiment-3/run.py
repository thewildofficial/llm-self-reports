import modal, json, hashlib, gzip, base64
from pathlib import Path

app = modal.App("reports-segments-3")
image = (modal.Image.debian_slim(python_version="3.11")
    .pip_install("torch==2.7.1","transformers==4.55.4","accelerate==1.10.1",
                 "peft==0.17.1","huggingface_hub==0.36.0")
    .env({"HF_HUB_DISABLE_PROGRESS_BARS":"1","HF_HUB_DOWNLOAD_TIMEOUT":"120",
          "HF_XET_HIGH_PERFORMANCE":"1"}))

@app.function(image=image,gpu="H200",max_containers=1,retries=0,timeout=1080)
def infer(tasks):
    import torch, time
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from peft import PeftModel
    start=time.monotonic()
    sub=["deft-raptor/checkpoint-3000"]
    path=snapshot_download("datkinson/identifying-introspection",
        revision="4b71cd344b3b41bb2c248d9ebf8b8b6e43805149",allow_patterns=[s+"/adapter*"+ext for s in sub for ext in (".json",".safetensors")])
    for s in sub:
        assert (Path(path)/s/"adapter_model.safetensors").exists(),list(Path(path).rglob("adapter*"))[:6]
    base=snapshot_download("Qwen/Qwen3-32B",revision="9216db5781bf21249d130ec9da846c4624c16137",allow_patterns=["*.json","*.safetensors","*.txt","*.jinja"],max_workers=6)
    print("revisions",path,base,flush=True)
    tok=AutoTokenizer.from_pretrained(base,padding_side="left")
    net=AutoModelForCausalLM.from_pretrained(base,torch_dtype=torch.bfloat16,device_map={"":"cuda:0"},
                                              attn_implementation="sdpa").eval()
    net=PeftModel.from_pretrained(net,path+"/"+sub[0],adapter_name="late").eval()
    ids=[tok.encode(c,add_special_tokens=False) for c in "AB"]
    assert all(len(i)==1 for i in ids)
    def render(q,tok):
        choice=q['kind']=='choice'
        s=tok.apply_chat_template(q['msgs'],enable_thinking=False,tokenize=False,
                                  add_generation_prompt=choice,continue_final_message=not choice)
        u=q['msgs'][1]['content']
        end=s.index(u)+len(u)
        return s,end-len(q['body']),end
    rendered=[render(q,tok) for q in tasks]
    out=dict(revisions=[Path(p).name for p in (base,path)],gpu=torch.cuda.get_device_name(),
             prompt_hash=hashlib.sha256(json.dumps(rendered).encode()).hexdigest())
    modules=[m.lora_A['late'] for m in net.modules() if hasattr(m,'lora_A') and 'late' in m.lora_A]
    assert len(modules)>0 and not net.peft_config['late'].use_dora
    out['sites']=len(modules)
    def gate(mod,args,y):
        assert y.ndim==3
        if y.shape[1]==1:
            return y if last else torch.zeros_like(y)
        return y*mask
    checks=[]
    with torch.inference_mode():
        for kind in ('choice','none','example'):
            ix=[i for i,t in enumerate(tasks) if (t['kind'] if t['kind'] in ('choice','none') else 'example')==kind]
            out[kind]=dict(indices=ix)
            codes=['000','001','100','101'] if kind=='none' else [format(i,'03b') for i in range(8)]
            for c in codes:
                out[kind][c]=[]
            for j in range(0,len(ix),32):
                texts,l,r=zip(*(rendered[i] for i in ix[j:j+32]))
                x=tok(list(texts),return_offsets_mapping=True,padding=True,return_tensors='pt')
                offsets=x.pop('offset_mapping')[:,:,0]
                segments=(offsets>=torch.tensor(l)[:,None]).long()+(offsets>=torch.tensor(r)[:,None]).long()
                assert (segments[:,-1]==2).all()
                assert ((segments==1).any(1)==(kind!='none')).all()
                segments=segments.cuda()
                x=x.to('cuda')
                def logits():
                    return net(**x,logits_to_keep=1,use_cache=False).logits[:,-1].float()
                if not j:
                    native=logits()
                    with net.disable_adapter():
                        off=logits()
                hooks=[m.register_forward_hook(gate) for m in modules]
                try:
                    for c in codes:
                        last=c[2]=='1'
                        mask=torch.tensor([int(b) for b in c],device='cuda',dtype=torch.bool)[segments][:,:,None]
                        if not j and c in ('000','101' if kind=='none' else '111'):
                            ref=off if c=='000' else native
                            delta=(logits()-ref).abs().max().item()
                            checks.append([kind,c,delta])
                            assert delta<0.001,checks
                        if kind=='choice':
                            z=logits()
                            a,b=z[:,ids[0][0]],z[:,ids[1][0]]
                            vals=torch.stack([a-b,(torch.logaddexp(a,b)-z.logsumexp(1)).exp()],1).tolist()
                        else:
                            y=net.generate(**x,max_new_tokens=7,do_sample=False,pad_token_id=tok.pad_token_id)
                            vals=tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True)
                        out[kind][c].extend(vals)
                finally:
                    for h in hooks:
                        h.remove()
            print('DONE',kind,round(time.monotonic()-start),checks,flush=True)
    out['checks']=checks
    out['seconds']=round(time.monotonic()-start)
    out['peak']=torch.cuda.max_memory_allocated()
    return out

if __name__=='__main__':
    import probe
    tasks=list(probe.cases())
    assert len(tasks)==528
    with modal.enable_output(),app.run():
        output=infer.remote(tasks)
    raw=json.dumps(output,allow_nan=False).encode()
    Path('responses.json').write_bytes(raw)
    print('digest',hashlib.sha256(raw).hexdigest(),output['seconds'])
    encoded=base64.b64encode(gzip.compress(raw)).decode()
    for i in range(0,len(encoded),3000):
        print('DATA3',i,encoded[i:i+3000])
