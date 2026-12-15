"""Same primary and exploratory blocks on Qwen3-8B, thinking disabled.
Before looking at follow-up results, repeat all arms for a larger same-family comparison.
Both generation and logits use a single model load. No prompt changes."""
import followup,screen,pilot as p,os,time,json
def design():return screen.validate(screen.design())+followup.design()
def summarize(data):
    return {'screen':screen.summarize(data[:480]),'extension':followup.summarize(data[480:])}
def run(model,output,batch=8):
    import torch, transformers
    from huggingface_hub import model_info
    from transformers import AutoModelForCausalLM,AutoTokenizer
    rows=design()
    rev=model_info(model).sha
    start=time.monotonic()
    gpu=torch.cuda.is_available()
    if not gpu: torch.set_num_threads(min(4,os.cpu_count() or 2))
    device='cuda' if gpu else 'cpu'
    print('loading',model,rev,device,flush=True)
    tok=AutoTokenizer.from_pretrained(model,revision=rev,padding_side='left')
    if tok.pad_token_id is None: tok.pad_token=tok.eos_token
    net=AutoModelForCausalLM.from_pretrained(model,revision=rev,torch_dtype=torch.float16 if gpu else torch.float32, use_safetensors=True,low_cpu_mem_usage=True).to(device).eval()
    ids=[tok.encode(v,add_special_tokens=False) for v in ['A','B']]
    assert all(len(t)==1 for t in ids) and ids[0]!=ids[1]
    a,b=[v[0] for v in ids]
    settings=dict(model=model,rev=rev,device=device,torch=torch.__version__,transformers=transformers.__version__,batch=batch,ids=ids,dtype=str(net.dtype),template=p.sha(tok.chat_template))
    def render(msg):
        return tok.apply_chat_template([dict(role='user',content=msg)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
    result=[]
    with open(output,'x') as f, torch.inference_mode():
        for i in range(0,len(rows),batch):
            items=rows[i:i+batch]
            texts=[render(r['prompt']) for r in items]
            x=tok(texts,return_tensors='pt',padding=True,add_special_tokens=False).to(device)
            y=net.generate(**x,max_new_tokens=12,do_sample=False,num_beams=1,pad_token_id=tok.pad_token_id,return_dict_in_generate=True,output_logits=True)
            logits=y.logits[0].float()
            probs=logits.softmax(-1)
            for j,r in enumerate(items):
                raw=tok.decode(y.sequences[j,x.input_ids.shape[1]:],skip_special_tokens=True)
                direct=r['mode']=='direct'
                rec=dict(**settings,row=r,raw=raw,rendered=texts[j],logit_A_minus_B=None if direct else float(logits[j,a]-logits[j,b]),mass=None if direct else float(probs[j,a]+probs[j,b]))
                f.write(p.dump(rec)+'\n')
                result.append(rec)
            f.flush()
            print(len(result),round(time.monotonic()-start,2),flush=True)
    return summarize(result)
