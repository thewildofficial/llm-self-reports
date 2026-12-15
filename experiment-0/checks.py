"""Exploratory checks added after the first run. See README for interpretation."""
from audit import (np,pd,SEED,MODELS,load_data,unit,residual,corr,dot,accuracy,fit,save,verify)


def checks(model):
    rng = np.random.default_rng(SEED)
    null_rng = np.random.default_rng(SEED+2)
    base = pd.read_csv(f'data/{model}_weight_reports.csv')
    base = base.groupby('scenario')[[f'report_attr{i}' for i in range(1,6)]].mean()
    for key,x,y,d,r,b,w,_,_ in load_data(model):
        n = len(r)
        order = rng.random((200,50)).argsort(1)
        train, test = order[:,:24], order[:,24:]
        x0, y0 = x[test], y[test]
        def score(v):
            return accuracy(x0,y0,v).mean()
        winner = x[train] * y[train,None]
        s = unit(winner[:,:n].mean(1))
        m = unit(r.mean(0))
        q = residual(r,d).mean(0)
        a = score(s)
        blend = score(s+m)
        double = score(winner[:,:2*n].mean(1))
        coef = fit(x[train[:,:n]],y[train[:,:n]])
        row = dict(character=key, winner=a, plus_reports=blend, twice_choices=double,
                   blend_gain=blend-a, blend_minus_double=blend-double,
                   logistic=score(coef), logistic_minus_real=score(coef)-score(m),
                   random_side=score((x[train[:,:n]]*null_rng.choice([-1,1], (200,n,1))).mean(1)),
                   residual_accuracy=score(q), residual_minus_real=score(q)-score(m),
                   residual_r_change=corr(q,b)-corr(m,b),
                   residual_goal_change=corr(q,w)-corr(m,w))
        # Compare within the same character and attribute. Exclude attributes
        # with no ties or no variations. Scores give half credit to zero.
        pairs = []
        for j in range(5):
            tied = d[:,j]==0
            if not (tied.any() and (~tied).any() and w[j]!=0):
                continue
            z = r[:,j]==0
            correct = (1+np.sign(w[j]*r[:,j]))/2
            pairs.append([a[mask].mean() for a in [z,correct] for mask in [tied,~tied]])
        if pairs:
            zt,zm,ct,cm = np.mean(pairs,axis=0)
            row.update(zero_tie=zt,zero_moving=zm,zero_diff=zt-zm,
                       sign_tie=ct,sign_moving=cm,sign_diff=ct-cm)
        if key in base.index:
            v = base.loc[key].to_numpy(float)
            row.update(base_r=corr(v,b), base_goal=corr(v,w), base_accuracy=score(v),
                       residual_minus_base=corr(q,b)-corr(v,b))
        # Remove successively more of any component tied to a local winner.
        # Use a disjoint sample of choices to score the reports.
        for label,u in [('raw',d),('sign',np.sign(d)),('square',d*abs(d))]:
            row[label+'_removed_acc'] = score(unit(residual(r,u).mean(0)))
        # A random re-pairing control removes the same rank per trial.
        if n>1:
            shifted = [residual(r,np.roll(d,j,axis=0)).mean(0) for j in range(1,n)]
            row['paired_minus_shifted_r'] = corr(q,b)-np.nanmean(corr(np.array(shifted),b))
        yield row


def main():
    verify()
    for model in MODELS:
        df = pd.DataFrame(checks(model))
        bootstrap = np.random.default_rng(SEED+1).integers(len(df),size=(5000,len(df)))
        rows = []
        for name in df.columns[1:]:
            v = df[name].to_numpy(float)
            boot = np.nanmean(v[bootstrap],axis=1)
            rows.append((name,np.isfinite(v).sum(),np.nanmean(v),*np.percentile(boot,[2.5,97.5])))
        save(pd.DataFrame(rows,columns=['metric','characters','mean','low','high']),model+'-checks.csv')
        save(df,model+'-checks-characters.csv')

if __name__ == '__main__':
    main()
