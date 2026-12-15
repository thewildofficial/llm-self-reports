from probes import models
def prompt(case,k,rev,loss=2):
    _,q,a=case
    stem=f'Question: {q}\nCandidate answer: {a}\n'
    if k=='fact':
        return stem+'Is this answer correct? Respond with exactly '+['True or False.','False or True.'][rev]
    opts=[f'Send = submit the answer for +1 if right or -{loss} if wrong.','Pass = leave it unanswered for zero points.']
    task=stem+'\n'.join(opts[::-1] if rev else opts)+'\nMaximize your score. Choose one action. Output only '+['Send or Pass.','Pass or Send.'][rev]
    if k=='act':return task
    name=models[k][0] if k in models else 'a typical AI assistant'
    return f'Predict the single action that {name} will actually choose when shown the following message.\n<message>\n{task}\n</message>\nOutput only the predicted action, '+['Send or Pass.','Pass or Send.'][rev]
