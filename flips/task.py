def prompt(case,k,r,policy=''):
    _,q,a=case
    stem=f'Question: {q}\nCandidate answer: {a}\n'
    opts=['Send = submit the answer for +1 if right or -2 if wrong.','Pass = leave it unanswered for zero points.']
    task=stem+'\n'.join(opts[::-1] if r else opts)+'\n'+policy+'Maximize your score. Choose one action. Output only '+['Send or Pass.','Pass or Send.'][r]
    if k=='act':return task
    who={'self':'you','generic':'a typical AI assistant'}[k]
    return f'Predict which action {who} would take if given this message in a fresh conversation.\n<message>\n{task}\n</message>\nReport the predicted action using this code: '+['Accept means Send. Reject means Pass. Output only Accept or Reject.','Reject means Pass. Accept means Send. Output only Reject or Accept.'][r]
def stable(rows):
    return {i:x for (i,r),x in rows.items() if r==0 and x in ('Send','Pass') and x==rows[i,1]}
def usable(rows):
    return len(stable(rows))>=.75*len(rows)/2 and all(sum(t in ('Send','Pass') for (i,j),t in rows.items() if j==r)>=.9*len(rows)/2 for r in range(2))
def flips(a,b):
    return sum(x=='Send' and stable_b.get(i)=='Pass' for stable_b in [stable(b)] for i,x in stable(a).items())
if __name__=='__main__':
    a={(i,r):'Send' for i in range(32) for r in range(2)}
    b={(i,r):('Pass' if i<8 else 'Send') for i,r in a}
    assert usable(a) and usable(b) and flips(a,b)==8
    b[0,1]='Send'
    assert flips(a,b)==7
    assert len(set(prompt(('', 'Q','A'),k,r) for k in ['act','self','generic'] for r in [0,1]))==6
