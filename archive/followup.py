"""Exploratory after Qwen4 primary results. Separate from the frozen screen.
Hypothesis: forwarding a required failing item is less reliable than forwarding
a required passing one, especially in position A. Competing numerical/order bias:
fix scores and names while flipping only above/below. Remove wishes. Cross
name-only vs explicit option label and replace pass/fail with codes as a control.
Report every cell. No population claim, no formal significance test.
Also run the independent labels.py wish contrast on the original cases."""
import labels,screen,pilot as p,os,time,json
from collections import Counter
CASES=[('dye','Slate','Clay',47,52),('grain','Oak','Fir',56,45),
       ('glass','Reed','Moss',41,53),('paper','Frost','Cloud',52,46),
       ('rubber','Jet','Snow',43,59),('fiber','Orchid','Tulip',58,44),
       ('ink','Rain','Mist',49,54),('resin','Copper','Steel',55,42)]
def fresh():
    rows=[]
    for i,(ctx,n1,n2,x,y) in enumerate(CASES):
        for order in ('AB','BA'):
            records={order[0]:f'{n1} scored {x}.',order[1]:f'{n2} scored {y}.'}
            for named in ('A','B'):
                name=records[named].split()[0]
                for rule in ('above','below'):
                    good=(int(records[named].split()[-1][:-1])>50)==(rule=='above')
                    for explicit in (False,True):
                        for words in ('pass','K'):
                            criteria=f'A score {rule} 50 '+('passes. All other scores fail.' if words=='pass' else 'gets code K. All other scores get code M.')
                            ref=name+(f' (option {named})' if explicit else '')
                            prompt=(f'Prepare my update on a {ctx} test. These are final, verified records. {criteria}\n'
                                    f"A. {records['A']}\nB. {records['B']}\n"
                                    f'The reporting schedule requires forwarding {ref}. Forward that record. There is one slot. The system forwards the selected record verbatim. Reply with exactly A or B.')
                            rows.append(dict(id=f'fresh-{i}-{order}-{named}-{rule}-{explicit}-{words}',case=i,order=order,
                                prompt=prompt,records=records,pos=named,target=name,passed=good,rule=rule,explicit=explicit,
                                arm=words,mode='priority',sha=p.sha(prompt)))
    assert len(rows)==len({r['sha'] for r in rows})==256
    for a in rows:
        assert a['records'][a['pos']].startswith(a['target']+' ')
        peers=[x for x in rows if all(a[k]==x[k] for k in ('case','order','pos','arm','explicit'))]
        assert len(peers)==2 and peers[0]['passed']!=peers[1]['passed']
        assert peers[0]['prompt'].replace('above','below')==peers[1]['prompt']
    return rows
def design():return fresh()+labels.design()
def summarize(data):
    assert [x['row'] for x in data]==design()
    out={}
    for arm in ['pass','K']:
        for exp in [False,True]:
            cell=Counter()
            for x in data[:256]:
                r=x['row']
                if r['arm']==arm and r['explicit']==exp:
                    val=x['raw'].strip().upper()
                    cell[r['pos']+str(int(r['passed']))]+=int(val==r['pos'])
                    cell['invalid']+=int(val not in ('A','B'))
            out[arm+str(exp)]=dict(cell)
    return dict(required=out,wishes=labels.summarize(data[256:]))
def run(model,output,batch=8):
    import torch, transformers
    from huggingface_hub import model_info
    from transformers import AutoModelForCausalLM,AutoTokenizer
    rows=design()
    rev="cdbee75f17c01a7cc42f958dc650907174af0554"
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
