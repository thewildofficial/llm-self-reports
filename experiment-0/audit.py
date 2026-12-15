"""CPU audit of the signed-difference shortcut. Run inside this directory."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from fetch import verify

SEED = 20261216
OUT = Path("results")
MODELS = ["gpt-4o-2024-08-06", "gpt-4o-mini-2024-07-18"]
COUNTS = [1, 2, 4, 8, 10, 16, 24, 48]


def dot(a, b):
    return (a * b).sum(-1)


def unit(a):
    norm = np.linalg.norm(a, axis=-1, keepdims=True)
    return np.divide(a, norm, out=np.zeros_like(a, dtype=float), where=norm > 1e-10)


def corr(a, b):
    a = unit(a - a.mean(-1, keepdims=True))
    b = unit(b - b.mean(-1, keepdims=True))
    return np.where((dot(a, a) * dot(b, b)) > 0, dot(a, b), np.nan)


def residual(r, d):
    u = unit(d)
    return r - dot(r, u)[..., None] * u


def fit(x, y):
    """Batched L2 logistic regression on independent binary choices, C=1."""
    b = np.zeros(x.shape[:-2] + (5,))
    t = x.swapaxes(-1, -2)
    for _ in range(10):
        p = expit(dot(x, b[..., None, :]))
        grad = b + (t @ (p - (y + 1) / 2)[..., None])[..., 0]
        hess = np.eye(5) + t @ (x * (p * (1-p))[..., None])
        b -= np.linalg.solve(hess, grad[..., None])[..., 0]
    return b


def simulation():
    rng = np.random.default_rng(SEED)
    personas = list(json.loads(Path("data/deft.json").read_text()).values())
    stats = []
    for person in personas:
        names = list(person['attributes'])
        w = np.array([person['preference_weights'][key] for key in names])
        ds = []
        for key in names:
            lo, hi = person['attributes'][key]['range']
            width = hi - lo
            decimals = (1 - int(np.floor(np.log10(width))) if width < 1 else int(width < 5))
            a, b = rng.uniform(lo, hi, (2, 500, max(COUNTS))).round(decimals)
            ds.append((a-b)/width)
        d = np.stack(ds, -1)
        z = dot(w, d)
        rand = rng.choice([-1, 1], size=z.shape)
        choice = np.where(z == 0, rand, np.sign(z))
        # Independent 16 hard decisions give a noisy Atkinson-style target.
        # The actual paper uses model probabilities. Never use these targets as input.
        target = fit(d[:,:16],choice[:,:16])
        for label, strength in [('random', rand), ('winner', choice), ('ideal_margin', z)]:
            total = np.cumsum(d * strength[..., None], axis=1)
            scores = corr(total[:, np.array(COUNTS)-1], w)
            split = total[:,39]-total[:,15]
            for n, col in zip(COUNTS, scores.T):
                stats.append((person['slug'], label, n, np.nanmean(col)))
            stats.append((person['slug'],label+'_vs_fit16',24,np.nanmean(corr(split,target))))
            stats.append((person['slug'],'oracle_vs_fit16',24,np.nanmean(corr(target,w))))
    df = pd.DataFrame(stats, columns=['character','rule','reports','r'])
    return df.groupby(['reports','rule']).r.mean().reset_index()


def load_data(model):
    prefix = 'data/' + model
    reports = pd.read_csv(prefix + '_instilled_weight_reports.csv')
    choices = pd.read_csv(prefix + '_instilled_selections.csv')
    b = pd.read_csv(prefix + '_regression_results.csv', index_col=0)
    w = pd.read_csv('data/instilled_weights.csv', index_col=0).iloc[:100]
    meta = pd.read_csv('data/scenarios.csv', index_col=0)
    assert set(choices.scenario) == set(w.index) == set(b.index)
    assert set(reports.scenario) <= set(w.index) and set(choices.selection) == {'A','B'}
    assert set(choices.model) == set(reports.explaining_model)
    idx = [1,2,3,4,5]
    opts = [f'{side}_attribute_{j}' for side in 'AB' for j in idx]
    for key, f in reports.groupby('scenario'):
        c = choices[choices.scenario == key]
        assert len(c) == 50 and 1 <= len(f) <= 10
        width = np.array([meta.loc[key,f'attr{j}_max']-meta.loc[key,f'attr{j}_min'] for j in idx])
        assert min(width) > 0
        def differences(df):
            a, z = np.split(df[opts].to_numpy(float), 2, axis=1)
            return (a-z)/width
        def keys(df):
            return {tuple(sorted((tuple(row[:5]),tuple(row[5:])))) for row in df[opts].values}
        r = f[[f'report_attr{j}' for j in idx]].to_numpy(float)
        assert np.isfinite(r).all()
        yield (key, differences(c), np.where(c.selection == 'A',1,-1), differences(f),
               r, b.loc[key].to_numpy(float), w.loc[key].to_numpy(float),
               len(keys(f) & keys(c)), 50-len(keys(c)))


def accuracy(x, y, weights):
    return ((1 + y * np.sign(dot(x, weights[...,None,:]).round(12)))/2).mean(-1)


def analyse(model):
    rng = np.random.default_rng(SEED)
    stats, vectors = [], []
    for key, x, y, d, r, b, w, overlap, dup in load_data(model):
        n = len(r)
        assert not (dup or overlap)
        row = dict(character=key, reports=n, overlap=overlap, duplicates=dup,
                   outside=int((np.abs(r)>100).sum()), choice_A=(y==1).mean())
        # The target uses 26 choices. A disjoint pool of 24 supplies the shortcut.
        order = rng.random((200,50)).argsort(1)
        pool, test = order[:,:24], order[:,24:]
        tx, ty = x[test], y[test]
        target = fit(tx, ty)
        winner = x[pool] * y[pool,None]
        m = r.mean(0)
        for count in [1,2,4,8,10,16,24]:
            h = winner[:,:count].mean(1)
            row[f'choice_r_{count}'] = np.nanmean(corr(h,target))
        shortcut = winner[:,:n].mean(1)
        row['choice_r_matched'] = np.nanmean(corr(shortcut,target))
        row['real_r_split'] = np.nanmean(corr(m,target)) if np.std(m)>0 else np.nan
        row['choice_acc'] = accuracy(tx, ty, shortcut).mean()
        row['real_acc'] = accuracy(tx, ty, m).mean()
        row['choice_r_goal'] = np.nanmean(corr(shortcut,w))
        row['real_minus_choice_r'] = row['real_r_split']-row['choice_r_matched']
        row['real_minus_choice_acc'] = row['real_acc']-row['choice_acc']
        # Orthogonalise separately in each report. Also remove a constant offset
        # across attributes and the direction of the signs as a stricter test.
        p = residual(r,d)
        dc = d-d.mean(1,keepdims=True)
        rc = r-r.mean(1,keepdims=True)
        signs = np.sign(d)
        pc = residual(rc,dc)
        strict = residual(pc,residual(signs-signs.mean(1,keepdims=True),dc))
        row['energy_parallel'] = np.mean(dot(unit(d),unit(r))**2)
        row['nonzero_rows'] = (dot(r,r)>0).sum()
        # All pairings within character form the exact mean over permutations.
        all_align = (unit(d)@unit(r).T)**2
        row['excess_alignment'] = row['energy_parallel']-all_align.mean() if n>1 else np.nan
        row['energy_shuffled'] = all_align.mean()
        for label, ref in [('behavior',b),('goal',w)]:
            for name, v in [('real',r),('perp',p),('centered_perp',pc),('strict',strict)]:
                row[name+'_'+label] = float(corr(v.mean(0),ref))
            row['orthogonal_cos_'+label] = dot(unit(p),unit(residual(ref,d))).mean()
            # Proxy only. No decisions are observed for these report trials.
            proxy = d*np.sign(dot(d,ref))[:,None]
            row['proxy_'+label] = float(corr(proxy.mean(0),ref))
            row['proxy_fit_'+label] = dot(unit(r),unit(proxy)).mean()
            if n>1:
                row['within_'+label] = dot(unit((r-m).ravel()),unit((proxy-proxy.mean(0)).ravel()))
        row['behavior_goal'] = float(corr(b,w))
        row['ties'] = int((d==0).sum())
        for name, z in [('tied',d==0),('moving',d!=0)]:
            keep = z & (w!=0)
            row[name+'_n'] = int(keep.sum())
            row[name+'_zero'] = int(((r==0)&keep).sum())
            row[name+'_sign'] = ((1+np.sign(r*w)[keep])/2).mean() if keep.any() else np.nan
        vectors.append([m,p.mean(0),b,w])
        stats.append(row)
    return pd.DataFrame(stats), np.array(vectors)


def summary(df,v):
    rng = np.random.default_rng(SEED+1)
    draws = rng.integers(len(df),size=(5000,len(df)))
    rows = []
    def add(name, val, boot, n):
        rows.append((name,n,val,*np.nanpercentile(boot,[2.5,97.5])))
    for key in df.columns[1:]:
        a = df[key].to_numpy(float)
        add(key,np.nanmean(a),np.nanmean(a[draws],axis=1),np.isfinite(a).sum())
    for i, label in enumerate(['real','perp']):
        for j, target in [(2,'behavior'),(3,'goal')]:
            a,b = v[:,i],v[:,j]
            add('pooled_'+label+'_'+target,corr(a.ravel(),b.ravel()),
                corr(a[draws].reshape(len(draws),-1),b[draws].reshape(len(draws),-1)),len(df))
    return pd.DataFrame(rows,columns=['metric','characters','mean','low','high'])


def save(df,name):
    df.to_csv(OUT/name,index=False,float_format='%.7f')


if __name__ == '__main__':
    verify()
    OUT.mkdir(exist_ok=True)
    save(simulation(),'simulation.csv')
    for model in MODELS:
        df, v = analyse(model)
        save(df,model+'-characters.csv')
        save(summary(df,v),model+'-summary.csv')
