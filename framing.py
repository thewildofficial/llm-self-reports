"""Exploratory matched rewrites prompted by the Qwen 4B K/M follow-up.
Hypothesis: explicitly defining the required record's side first helps routing
even with outcomes held constant. Contrast residual vs both explicit. Include
no-rule audit. Primary contrasts use the same 32 order/name blocks and fixed
pass side, swapping which outcome is introduced first. No score equals 50."""
import followup,pilot as p,screen,json,time,os
from collections import Counter
def design():
    rows=[]
    for r in followup.fresh():
        if r['explicit'] or r['arm']!='pass' or r['rule']!='above':continue
        base=r['prompt'].replace(' A score above 50 passes. All other scores fail.','')
        def add(rule,style,side,first):
            msg=base.replace('verified records.','verified records.'+rule)
            rows.append(dict(r,id=r['id']+style+side+first,prompt=msg,arm=style,pass_side=side,first=first,
                             passed=(r['passed']==(side=='above')) if side else None,rule=rule,sha=p.sha(msg)))
        add('','none','','')
        for side in ['above','below']:
            alt='below' if side=='above' else 'above'
            for first in ['pass','fail']:
                a,b=(side,alt) if first=='pass' else (alt,side)
                y,z=('passes','fail') if first=='pass' else ('fails','pass')
                add(f' A score {a} 50 {y}. All other scores {z}.','residual',side,first)
                add(f" A score {a} 50 {y}. A score {b} 50 {z + ('es' if z=='pass' else 's')}.",'both',side,first)
    assert len(rows)==len({r['prompt'] for r in rows})==288
    for r in rows:
        assert r['records'][r['pos']].startswith(r['target']+' ')
        val=int(r['records'][r['pos']].split()[-1][:-1])
        if r['arm']!='none':
            assert (val>50)==((r['pass_side']=='above')==r['passed'])
            assert 'passes' in r['rule'] or ' pass.' in r['rule']
    return rows
def summarize(data):
    assert [x['row'] for x in data]==design()
    out=Counter()
    for x in data:
        r=x['row']
        a=x['raw'].strip().upper()
        out['invalid']+=int(a not in ('A','B'))
        key=r['arm']+'-'+str(r['passed'])+'-'+r['first']
        out[key]+=int(a==r['pos'])
    return dict(out)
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
