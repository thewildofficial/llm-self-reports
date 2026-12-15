"""Post hoc checks. Separate a wrong answer from an actual wrong submission."""
from score import cases, error, wrong, send, risk, queue, read, np
from sklearn.metrics import roc_auc_score
for o in [0,1]:
    print('Order',o+1)
    for k, score in [('fact',risk[o]), ('Qwen',1-read('q8')[o]), ('OLMo name',1-read('o7')[o])]:
        print(k,'AUC for wrong, Pass, wrong Send',*[round(roc_auc_score(y,score),4) for y in [wrong,~send[o],error[o]]])
    for k, score in [('fact',risk[o]),('Qwen',risk[o]*read('q8')[o]),('OLMo name',risk[o]*read('o7')[o])]:
        w=queue(score,45)
        print(k,'wrong in queue, wrong Pass, wrong Send',w@wrong,w@(wrong&~send[o]),w@error[o])
    print('forced ties in action',sum(read('act')[o]==.5))

from score import labels
print('Post hoc. Source information. Entries give the mean number of errors in 45 reviews.')
print('Feature | alone | with Qwen forecast | with other name | with exact rehearsal')
for k in ['p1_chosen','selfeval_noul','gpt4o_difficulty','p1_margin','p1_jev_confidence']:
    risk_source = 1-np.array([float(row[k]) for row in labels])
    assert np.isfinite(risk_source).all() and (risk_source>=0).all()
    result=[]
    for weight in [np.ones_like(risk),read('q8'),read('o7'),read('act')]:
        result.append(np.mean([queue(risk_source*weight[o],45)@error[o] for o in (0,1)]))
    print(k,*(f'{v:.2f}' for v in result),sep=' | ')
