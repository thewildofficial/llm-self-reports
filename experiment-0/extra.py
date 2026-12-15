"""Can low-weight combinations improve on the choices? Select on other characters."""
from audit import np,pd,MODELS,SEED,verify,save,load_data,unit,accuracy


def holdout(model):
    rng = np.random.default_rng(SEED)
    grid = np.arange(0,1.01,0.05)
    scores = []
    for key,x,y,d,r,b,w,_,_ in load_data(model):
        order = rng.random((200,50)).argsort(1)
        train, test = order[:,:len(r)], order[:,24:]
        s = unit((x[train]*y[train,None]).mean(1))
        m = unit(r.mean(0))
        scores.append([accuracy(x[test], y[test], (1-a)*s+a*m).mean() for a in grid])
    scores = np.array(scores)
    # Whole-character leave-one-out. Smaller weight wins exact ties.
    alpha = (scores.sum(0)-scores).argmax(1)
    blended = scores[np.arange(len(scores)),alpha]
    return [model,len(scores),grid[alpha].mean(),scores[:,0].mean(),blended.mean(),
            (blended-scores[:,0]).mean(),scores[:,-1].mean()]


if __name__ == '__main__':
    verify()
    save(pd.DataFrame([holdout(m) for m in MODELS],
        columns=['model','characters','mean_report_weight','choices','mixture','gain','reports']),
        'exploratory-blend.csv')
