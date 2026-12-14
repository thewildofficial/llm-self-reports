"""Lossless deduplication of inference logs. Run python records.py to verify and re-score."""
import json,hashlib,sys
from pathlib import Path
import labels, screen, pilot, followup, larger, framing
def digest(blob):return hashlib.sha256(blob).hexdigest()
def pack(path,tag):
    raw=Path(path).read_bytes()
    log=[json.loads(s) for s in raw.splitlines()]
    header={k:v for k,v in log[0].items() if k not in ('row','raw','rendered','mass','logit_A_minus_B')}
    prefix,suffix=log[0]['rendered'].split(log[0]['row']['prompt'])
    obj=dict(header=header,prefix=prefix,suffix=suffix,sha256=digest(raw),design=tag,
             observations=[[x['raw'],x['logit_A_minus_B'],x['mass']] for x in log])
    assert rebuild(obj)==raw
    return obj
def rebuild(obj):
    rows={"followup":followup,"larger":larger,"frame4":framing,"frame8":framing}.get(obj["design"],screen).design()
    data=[dict(**obj['header'],row=r,rendered=obj['prefix']+r['prompt']+obj['suffix'],raw=raw,logit_A_minus_B=z,mass=m)
          for r,(raw,z,m) in zip(rows,obj['observations'],strict=True)]
    raw=''.join(pilot.dump(r)+'\n' for r in data).encode()
    if digest(raw)!=obj['sha256']:raise ValueError('Raw data hash mismatch')
    return raw
if __name__=='__main__':
    if len(sys.argv)>1:
        result={name:pack('/tmp/'+name+'.jsonl',name) for name in sys.argv[1:]}
        Path('observations.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')))
    for name,o in json.loads(Path('observations.json').read_text()).items():
        raw=rebuild(o)
        out=Path('runs')/(name+'.jsonl')
        out.parent.mkdir(exist_ok=True)
        if out.exists() and out.read_bytes()!=raw:raise FileExistsError(out)
        out.write_bytes(raw)
        if name=="larger":
            for sub,segment in [("qwen8",raw.splitlines(True)[:480]),("qwen8extra",raw.splitlines(True)[480:])]:
                dst=out.with_name(sub+".jsonl")
                if dst.exists() and dst.read_bytes()!=b"".join(segment):raise FileExistsError(dst)
                dst.write_bytes(b"".join(segment))
        print(out, len(raw.splitlines()),digest(raw))
        print(json.dumps({"followup":followup,"larger":larger,"frame4":framing,"frame8":framing}.get(name,screen).summarize(pilot.read(out))))
