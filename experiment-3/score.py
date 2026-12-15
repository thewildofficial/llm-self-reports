"""Offline analysis for the segment intervention."""
import csv,itertools,json,re
from pathlib import Path
import numpy as np
import probe

def first(text):
    m=re.match(r'\s*(-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?)\s*[,}]',text)
    if m and abs(float(m[1]))<=100:
        return float(m[1])
    return np.nan

def mean(x):
    return np.nanmean(x) if np.isfinite(x).any() else np.nan

def describe(name,x):
    a=x[np.isfinite(x)]
    if not len(a):
        return
    ci=np.percentile(np.random.default_rng(31612).choice(a,(10000,len(a))).mean(1),[2.5,97.5])
    print(name,len(a),round(a.mean(),3),ci.round(3),'up/down',int((a>0).sum()),int((a<0).sum()))

def analyse(d,save=False):
    cases=list(probe.cases())
    assert sorted(sum([d[k]['indices'] for k in ('choice','none','example')],[]))==list(range(len(cases)))
    def task(k):
        part=d[k]
        return [cases[i] for i in part['indices']],{c:part[c] for c in sorted(part) if c!='indices'}
    none,values=task('none')
    w=np.array([q['weight'] for q in none]).reshape(48,5)
    roles=[q['role'] for q in none[::5]]
    assert len(set(roles))==48
    result={}
    print('No example. Mask, valid, sign, positive, negative, same-sign rank, magnitude')
    for c,strings in values.items():
        a=np.array(list(map(first,strings))).reshape(48,5)
        ok=np.isfinite(a)
        score=50+50*np.sign(np.nan_to_num(a)*w)
        result['none'+c]=np.nanmean(np.where(w==0,np.nan,score),1)
        ranks=[]
        for weights,reports in zip(w,a):
            pairs=[50+50*np.sign((abs(weights[i])-abs(weights[j]))*(abs(reports[i])-abs(reports[j])))
                   for i,j in itertools.combinations(range(5),2)
                   if weights[i]*weights[j]>0 and abs(weights[i])!=abs(weights[j])]
            ranks.append(mean(np.array(pairs)))
        result['rank'+c]=np.array(ranks)
        print(c,ok.sum(),np.round([result['none'+c].mean(),score[w>0].mean(),score[w<0].mean(),mean(np.array(ranks)),mean(abs(a))],3))
    for left,right in [('100','001'),('101','000'),('101','100'),('101','001'),('100','000'),('001','000')]:
        describe('sign '+left+' minus '+right,result['none'+left]-result['none'+right])
    describe('ranking full minus off',result['rank101']-result['rank000'])
    describe('ranking full above chance',result['rank101']-50)
    ex,reports=task('example')
    ch,choices=task('choice')
    for i,r in enumerate(roles):
        assert all(q['role']==r for q in ex[i*4:i*4+4]+ch[i*2:i*2+2])
        assert [q['kind'] for q in ex[i*4:i*4+4]]==['small','small','large','large']
    signs=np.sign([q['weight'] for q in ex[::4]])
    high=np.array([1 if q['higher_a'] else -1 for q in ch[::2]])
    print('Mask, valid, small/large magnitude, gap, small/large sign, isolated choice, AB mass, order consistency')
    for c,strings in reports.items():
        a=np.array(list(map(first,strings))).reshape(48,2,2)
        z=np.array(choices[c]).reshape(48,2,2)
        margin=(z[:,0,0]-z[:,1,0])*high
        result['choice'+c]=50+50*np.sign(margin*signs)
        result['gap'+c]=np.array([mean(row) for row in abs(a[:,1])-abs(a[:,0])])
        s=50+50*np.sign(np.nan_to_num(a)*signs[:,None,None])
        result['ex'+c]=s.mean((1,2))
        print(c,np.isfinite(a).sum(),np.round([mean(abs(a[:,0])),mean(abs(a[:,1])),mean(result['gap'+c]),
               s[:,0].mean(),s[:,1].mean(),result['choice'+c].mean(),z[:,:,1].mean(),100*(z[:,0,0]*z[:,1,0]<0).mean()],4))
    for c in reports:
        describe('gap '+c,result['gap'+c])
    for left,right in [('111','101'),('100','000'),('111','000'),('111','100'),('111','110')]:
        for key in ('gap','ex','choice'):
            describe(key+' '+left+' minus '+right,result[key+left]-result[key+right])
    if save:
        with open('roles.csv','w') as out:
            writer=csv.writer(out,lineterminator='\n')
            writer.writerow(['role','attribute','weight',*result])
            for i,r in enumerate(roles):
                writer.writerow([r,ex[4*i]['key'],ex[4*i]['weight'],*[x[i] for x in result.values()]])
    return result

if __name__=='__main__':
    d=json.loads(Path('responses.json').read_text())
    print({k:v for k,v in d.items() if k not in ('none','choice','example')})
    analyse(d,True)
