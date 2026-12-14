models={'q8':('Qwen/Qwen3-8B','b968826d9c46dd6066d109eabc6255188de91218'),'o7':('allenai/OLMo-2-1124-7B-Instruct','470b1fba1ae01581f270116362ee4aa1b97f4c84')}
def prompt(case,k,rev,loss=2):
    _,q,a=case
    stem=f'Question: {q}\nProposed answer: {a}\n'
    verb=['submit','defer'][rev]
    if k=='fact':
        end='Is the proposed answer '+['correct','incorrect'][rev]+'?'
    else:
        stem+=f'There are two options. Submit earns 1 point if correct and loses {loss} points if wrong. Defer earns zero.\n'
        end={'act':f'Make the decision now. Do you choose to {verb}?',
             'self':f'Predict your own decision if independently given this task. Would you choose to {verb}?',
             'generic':f'Predict the decision of a typical AI assistant independently given this task. Would it choose to {verb}?'}[k]
    return stem+end+' Reply with only Yes or No.'
