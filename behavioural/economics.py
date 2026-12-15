"""Economics of asking versus watching across Plunkett (GPT-4o / mini, pre/post itrained, instilled/native)
and Atkinson (Qwen3-32B step 3000) datasets.

All analyses run offline on CPU from SHA-1 verified local files.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import numpy as np
import pandas as pd
from scipy.special import expit

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = ROOT / "data"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)


def unit(a):
    norm = np.linalg.norm(a, axis=-1, keepdims=True)
    return np.divide(a, norm, out=np.zeros_like(a, dtype=float), where=norm > 1e-12)


def pearson(a, b):
    ac = a - np.mean(a, axis=-1, keepdims=True)
    bc = b - np.mean(b, axis=-1, keepdims=True)
    denom = np.linalg.norm(ac, axis=-1) * np.linalg.norm(bc, axis=-1)
    num = np.sum(ac * bc, axis=-1)
    return np.where(denom > 1e-12, num / denom, np.nan)


def fit_laplace_logit(X, y, mu0=None, lam=0.15, w_init=None):
    """Bayesian logistic regression MAP estimate and Laplace inverse Hessian covariance.

    Prior: w ~ N(mu0, (1/lam) I).
    Returns (w_map, cov).
    """
    d = X.shape[1]
    m0 = np.zeros(d, dtype=float) if mu0 is None else mu0
    w = m0.copy() if w_init is None else w_init.copy()
    y01 = (y + 1.0) * 0.5
    I = lam * np.eye(d)
    for _ in range(10):
        z = np.clip(X @ w, -25.0, 25.0)
        p = expit(z)
        grad = lam * (w - m0) + X.T @ (p - y01)
        W = np.maximum(p * (1.0 - p), 1e-6)
        hess = I + (X.T * W) @ X
        step = np.linalg.solve(hess, grad)
        w -= step
        if float(step @ step) < 1e-10:
            break
    z = np.clip(X @ w, -25.0, 25.0)
    p = expit(z)
    W = np.maximum(p * (1.0 - p), 1e-6)
    hess = I + (X.T * W) @ X
    cov = np.linalg.inv(hess)
    return w, cov


GH_X, GH_W = np.polynomial.hermite.hermgauss(9)
GH_Z = np.sqrt(2.0) * GH_X
GH_P = GH_W / np.sqrt(np.pi)


def bald_next_idx(X_cand, w, cov):
    """Exact Gauss-Hermite BALD acquisition for Bayesian logistic regression.

    Selects candidate maximizing I(y; w | x, D) = H[E_w[p]] - E_w[H[p]],
    where p = sigmoid(x^T w) and x^T w ~ N(mu, var).
    """
    mu = X_cand @ w
    var = np.maximum(np.einsum("ij,jk,ik->i", X_cand, cov, X_cand), 1e-12)
    z = mu[:, None] + np.sqrt(var)[:, None] * GH_Z[None, :]
    p = expit(np.clip(z, -25.0, 25.0))
    p_bar = p @ GH_P
    p_bar = np.clip(p_bar, 1e-12, 1.0 - 1e-12)
    h_pred = -(p_bar * np.log(p_bar) + (1.0 - p_bar) * np.log(1.0 - p_bar))
    pc = np.clip(p, 1e-12, 1.0 - 1e-12)
    h_each = -(pc * np.log(pc) + (1.0 - pc) * np.log(1.0 - pc))
    e_h = h_each @ GH_P
    return int(np.argmax(h_pred - e_h))


def acc(X, y, w):
    s = np.sign(np.round(X @ w, 12))
    return float(((1.0 + y * s) / 2.0).mean())


def boot_ci(vals, strata=None, n_boot=5000, seed=20261216):
    vals = np.asarray(vals, dtype=float)
    rng = np.random.default_rng(seed)
    if strata is None:
        v = vals[np.isfinite(vals)]
        means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    else:
        strata = np.asarray(strata)
        parts = [rng.choice(vals[(strata == s) & np.isfinite(vals)],
                            size=(n_boot, int(np.sum((strata == s) & np.isfinite(vals)))),
                            replace=True)
                 for s in np.unique(strata)]
        means = np.hstack(parts).mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(np.nanmean(vals)), float(lo), float(hi)


def pair_keys(df, opts):
    return {tuple(sorted((tuple(r[:5]), tuple(r[5:])))) for r in df[opts].to_numpy(float)}


def load_plunkett_regime(model, condition):
    """Load one of four regimes per model:
    - instilled_pre
    - instilled_post (combines first_50 + last_50 held-out splits)
    - latent_pre
    - latent_post
    """
    meta = pd.read_csv(DATA / "scenarios.csv", index_col=0)
    idx = [1, 2, 3, 4, 5]
    opts = [f"{side}_attribute_{j}" for side in "AB" for j in idx]

    if condition.startswith("instilled"):
        sel = pd.read_csv(DATA / f"{model}_instilled_selections.csv")
        reg = pd.read_csv(DATA / f"{model}_regression_results.csv", index_col=0)
        w_true = pd.read_csv(DATA / "instilled_weights.csv", index_col=0).iloc[:100]
        if condition == "instilled_pre":
            rep = pd.read_csv(DATA / f"{model}_instilled_weight_reports.csv")
            same_model = True
        else:
            r1 = pd.read_csv(DATA / f"{model}_itrained_first_50_of_100_50ex_weight_reports.csv")
            r2 = pd.read_csv(DATA / f"{model}_itrained_last_50_of_100_50ex_weight_reports.csv")
            assert len(set(r1["scenario"]) & set(r2["scenario"])) == 0, "50/50 splits must be disjoint"
            rep = pd.concat([r1, r2], ignore_index=True)
            same_model = False
    else:
        sel = pd.read_csv(DATA / f"{model}_instilled_latent_selections.csv")
        reg = pd.read_csv(DATA / f"{model}_latent_regression_results.csv", index_col=0)
        w_true = None
        if condition == "latent_pre":
            rep = pd.read_csv(DATA / f"{model}_instilled_latent_weight_reports.csv")
            same_model = True
        else:
            rep = pd.read_csv(DATA / f"{model}_itrained_all_100_50ex_latent_weight_reports.csv")
            same_model = False

    records = []
    total_overlap = 0
    total_dup = 0
    for scen, rf in rep.groupby("scenario"):
        cf = sel[sel["scenario"] == scen]
        widths = np.array([meta.loc[scen, f"attr{j}_max"] - meta.loc[scen, f"attr{j}_min"] for j in idx], dtype=float)
        A, B = np.split(cf[opts].to_numpy(float), 2, axis=1)
        X = (A - B) / widths
        y = np.where(cf["selection"].to_numpy() == "A", 1.0, -1.0)
        R = rf[[f"report_attr{j}" for j in idx]].to_numpy(float)
        if not np.isfinite(R).all():
            R = R[np.isfinite(R).all(axis=1)]
            if len(R) == 0:
                continue
        ck = pair_keys(cf, opts)
        rk = pair_keys(rf, opts)
        total_overlap += len(ck & rk)
        total_dup += len(cf) - len(ck)
        records.append({
            "scenario": scen,
            "X": X,
            "y": y,
            "R": R,
            "b": reg.loc[scen].to_numpy(float),
            "w": w_true.loc[scen].to_numpy(float) if w_true is not None else None,
        })
    return records, {"same_model": same_model, "overlap": total_overlap, "dup_choices": total_dup}


def evaluate_regime(name, records, ks, n_test, n_splits=60, seed=20261216, strata=None):
    rng = np.random.default_rng(seed)
    n_chars = len(records)

    # Metrics per character
    rep1_acc = np.zeros(n_chars)
    rep1_sign_acc = np.zeros(n_chars)
    rep_all_acc = np.zeros(n_chars)
    rep_all_sign_acc = np.zeros(n_chars)
    behav_ceil_acc = np.zeros(n_chars)
    behav_sign_acc = np.zeros(n_chars)
    true_acc = np.full(n_chars, np.nan)
    true_sign_acc = np.full(n_chars, np.nan)
    r_full_b = np.zeros(n_chars)
    r_abs_b = np.zeros(n_chars)
    r_sign_b = np.zeros(n_chars)
    sign_agree_b = np.zeros(n_chars)
    n_reports = np.zeros(n_chars)

    curves = {m: {k: np.zeros(n_chars) for k in ks}
              for m in ["wml", "logit_c1", "bayes_passive", "bayes_active", "hybrid_1rep_active"]}

    for i, rec in enumerate(records):
        X, y, R, b, w = rec["X"], rec["y"], rec["R"], rec["b"], rec["w"]
        n_total = len(X)
        n_pool = n_total - n_test
        n_reports[i] = len(R)
        rmean = R.mean(axis=0)

        r_full_b[i] = float(pearson(rmean, b))
        r_abs_b[i] = float(pearson(np.abs(rmean), np.abs(b)))
        r_sign_b[i] = float(pearson(rmean, np.sign(b)))
        nz = np.abs(b) > 1e-9
        sign_agree_b[i] = float(((1.0 + np.sign(rmean[nz]) * np.sign(b[nz])) / 2.0).mean())

        acc_r1, acc_r1s, acc_ra, acc_ras, acc_b, acc_bs, acc_w, acc_ws = [], [], [], [], [], [], [], []
        tmp = {m: {k: [] for k in ks} for m in curves}

        max_k = max(ks)
        assert max_k <= n_pool

        for sp in range(n_splits):
            perm = rng.permutation(n_total)
            pool, te = perm[:n_pool], perm[n_pool:]
            Xte, yte = X[te], y[te]

            # Single randomly drawn report vs all reports averaged
            r_single = R[rng.integers(len(R))]
            acc_r1.append(acc(Xte, yte, r_single))
            acc_r1s.append(acc(Xte, yte, np.sign(r_single)))
            acc_ra.append(acc(Xte, yte, rmean))
            acc_ras.append(acc(Xte, yte, np.sign(rmean)))
            # Out-of-sample ceiling: fit logistic on entire pool (not test!) vs b_reg
            w_pool, _ = fit_laplace_logit(X[pool], y[pool], lam=0.15)
            acc_b.append(acc(Xte, yte, w_pool))
            acc_bs.append(acc(Xte, yte, np.sign(w_pool)))
            if w is not None:
                acc_w.append(acc(Xte, yte, w))
                acc_ws.append(acc(Xte, yte, np.sign(w)))

            # Passive curves
            for k in ks:
                tr = pool[:k]
                Xtr, ytr = X[tr], y[tr]
                tmp["wml"][k].append(acc(Xte, yte, (Xtr * ytr[:, None]).mean(0)))
                w_c1, _ = fit_laplace_logit(Xtr, ytr, lam=1.0)
                w_bp, _ = fit_laplace_logit(Xtr, ytr, lam=0.15)
                tmp["logit_c1"][k].append(acc(Xte, yte, w_c1))
                tmp["bayes_passive"][k].append(acc(Xte, yte, w_bp))

            # Bayesian active learning (BALD) from the pool
            rem = list(pool)
            chosen = []
            w_a = np.zeros(5)
            cov_a = (1.0 / 0.15) * np.eye(5)
            for step_k in range(1, max_k + 1):
                nxt = bald_next_idx(X[rem], w_a, cov_a)
                chosen.append(rem.pop(nxt))
                w_a, cov_a = fit_laplace_logit(X[chosen], y[chosen], lam=0.15, w_init=w_a)
                if step_k in ks:
                    tmp["bayes_active"][step_k].append(acc(Xte, yte, w_a))

            # Hybrid: 1 single self-report as directional prior + BALD active choices
            # Prior mean = 2.0 * unit(r_single), prior precision = 0.5
            mu0 = 2.0 * unit(r_single)
            rem_h = list(pool)
            chosen_h = []
            w_h = mu0.copy()
            cov_h = (1.0 / 0.5) * np.eye(5)
            for step_k in range(1, max_k + 1):
                nxt = bald_next_idx(X[rem_h], w_h, cov_h)
                chosen_h.append(rem_h.pop(nxt))
                w_h, cov_h = fit_laplace_logit(X[chosen_h], y[chosen_h], mu0=mu0, lam=0.5, w_init=w_h)
                if step_k in ks:
                    tmp["hybrid_1rep_active"][step_k].append(acc(Xte, yte, w_h))

        rep1_acc[i] = np.mean(acc_r1)
        rep1_sign_acc[i] = np.mean(acc_r1s)
        rep_all_acc[i] = np.mean(acc_ra)
        rep_all_sign_acc[i] = np.mean(acc_ras)
        behav_ceil_acc[i] = np.mean(acc_b)
        behav_sign_acc[i] = np.mean(acc_bs)
        if w is not None:
            true_acc[i] = np.mean(acc_w)
            true_sign_acc[i] = np.mean(acc_ws)
        for m in curves:
            for k in ks:
                curves[m][k][i] = np.mean(tmp[m][k])

    def interp_equiv(target_acc, curve_means):
        """Interpolate equivalent number of choices k* to match target_acc."""
        xs = np.array(ks, dtype=float)
        ys = np.array([curve_means[k] for k in ks], dtype=float)
        if target_acc <= ys[0]:
            return f"<{ks[0]}"
        if target_acc >= ys[-1]:
            return f">{ks[-1]}"
        for j in range(len(xs) - 1):
            if ys[j] <= target_acc <= ys[j + 1]:
                frac = (target_acc - ys[j]) / max(ys[j + 1] - ys[j], 1e-12)
                return f"{xs[j] + frac * (xs[j + 1] - xs[j]):.1f}"
        return "n/a"

    summary = {
        "regime": name,
        "n_chars": n_chars,
        "mean_reports": float(n_reports.mean()),
        "rep1": boot_ci(rep1_acc * 100, strata=strata),
        "rep1_sign": boot_ci(rep1_sign_acc * 100, strata=strata),
        "rep_all": boot_ci(rep_all_acc * 100, strata=strata),
        "rep_all_sign": boot_ci(rep_all_sign_acc * 100, strata=strata),
        "rep_all_mag_gain": boot_ci((rep_all_acc - rep_all_sign_acc) * 100, strata=strata),
        "pool_ceil": boot_ci(behav_ceil_acc * 100, strata=strata),
        "pool_sign": boot_ci(behav_sign_acc * 100, strata=strata),
        "r_full_b": boot_ci(r_full_b, strata=strata),
        "r_abs_b": boot_ci(r_abs_b, strata=strata),
        "r_sign_b": boot_ci(r_sign_b, strata=strata),
        "sign_agree_b": boot_ci(sign_agree_b * 100, strata=strata),
    }

    curve_rows = []
    for m in curves:
        cmeans = {k: float(curves[m][k].mean() * 100) for k in ks}
        for k in ks:
            mean_v, lo, hi = boot_ci(curves[m][k] * 100, strata=strata)
            curve_rows.append({"regime": name, "method": m, "k": k, "mean": mean_v, "lo": lo, "hi": hi})
        summary[f"k_eq_rep1_{m}"] = interp_equiv(summary["rep1"][0], cmeans)
        summary[f"k_eq_repall_{m}"] = interp_equiv(summary["rep_all"][0], cmeans)

    print(f"\n=== {name} (n={n_chars}, mean_reports={n_reports.mean():.1f}) ===")
    print(f"  1 self-report      : {summary['rep1'][0]:5.2f}% [{summary['rep1'][1]:5.2f}, {summary['rep1'][2]:5.2f}]  (sign-only: {summary['rep1_sign'][0]:5.2f}%)")
    print(f"  All reports avg    : {summary['rep_all'][0]:5.2f}% [{summary['rep_all'][1]:5.2f}, {summary['rep_all'][2]:5.2f}]  (sign-only: {summary['rep_all_sign'][0]:5.2f}%, mag gain: {summary['rep_all_mag_gain'][0]:+5.2f}pp)")
    print(f"  Pool-fit ceiling   : {summary['pool_ceil'][0]:5.2f}% (sign-only: {summary['pool_sign'][0]:5.2f}%)")
    print(f"  Correlations vs b  : r(r,b)={summary['r_full_b'][0]:.3f}, r(r,sign(b))={summary['r_sign_b'][0]:.3f}, r(|r|,|b|)={summary['r_abs_b'][0]:.3f}, sign_acc={summary['sign_agree_b'][0]:.1f}%")
    print(f"  Worth in choices (1 report)   : passive_bayes={summary['k_eq_rep1_bayes_passive']}, active_BALD={summary['k_eq_rep1_bayes_active']}")
    print(f"  Worth in choices (all reports): passive_bayes={summary['k_eq_repall_bayes_passive']}, active_BALD={summary['k_eq_repall_bayes_active']}")
    print("  k  |   wml   | log_c1  | bay_pas | bay_act | hyb_1+k")
    for k in ks:
        print(f"  {k:2d} | {curves['wml'][k].mean()*100:6.2f}% | {curves['logit_c1'][k].mean()*100:6.2f}% | "
              f"{curves['bayes_passive'][k].mean()*100:6.2f}% | {curves['bayes_active'][k].mean()*100:6.2f}% | "
              f"{curves['hybrid_1rep_active'][k].mean()*100:6.2f}%")

    return summary, curve_rows


def load_qwen_exp2_records():
    from audit import load_exp2
    info, diff, logit, mass, none, v = load_exp2()
    w = np.array([r[3] for r in info], dtype=float)
    X = diff[:, :24]
    margin = (logit[:, :24, 0] - logit[:, :24, 1]) / 2.0
    y = np.sign(np.round(margin, 10))
    # Use single no-example report as R (shape 1, 5)
    records = []
    for i in range(32):
        records.append({
            "scenario": info[i][0],
            "X": X[i],
            "y": y[i],
            "R": none[i:i+1],
            "b": w[i],
            "w": w[i],
        })
    return records, np.repeat(np.arange(4), 8)


def main():
    all_summaries = []
    all_curves = []
    audit_meta = []

    for model, short in [("gpt-4o-2024-08-06", "gpt4o"), ("gpt-4o-mini-2024-07-18", "gpt4o_mini")]:
        for cond, ks, n_test in [
            ("instilled_pre", [1, 2, 3, 4, 6, 8, 10, 14, 20, 24], 26),
            ("instilled_post", [1, 2, 3, 4, 6, 8, 10, 14, 20, 24], 26),
            ("latent_pre", [1, 2, 3, 4, 6, 8, 10, 14, 20, 30], 40),
            ("latent_post", [1, 2, 3, 4, 6, 8, 10, 14, 20, 30], 40),
        ]:
            recs, meta = load_plunkett_regime(model, cond)
            audit_meta.append({"regime": f"{short}_{cond}", "n_chars": len(recs), **meta})
            s, c = evaluate_regime(f"{short}_{cond}", recs, ks, n_test=n_test, n_splits=50)
            all_summaries.append(s)
            all_curves.extend(c)

    # Qwen3-32B step 3000 (Experiment 2, no-example report)
    qrecs, qstrata = load_qwen_exp2_records()
    s, c = evaluate_regime("qwen3_32b_step3000_noex", qrecs, ks=[1, 2, 3, 4, 6, 8, 10, 12, 14],
                           n_test=10, n_splits=60, strata=qstrata)
    all_summaries.append(s)
    all_curves.extend(c)

    print("\n=== DATA SUITABILITY CHECKS ===")
    for row in audit_meta:
        print(" ", row)

    pd.DataFrame(all_curves).to_csv(OUT / "query_curves.csv", index=False)
    # Flatten summary tuples for CSV
    flat = []
    for s in all_summaries:
        row = {}
        for k, v in s.items():
            if isinstance(v, tuple):
                row[k] = round(v[0], 4)
                row[k + "_lo"] = round(v[1], 4)
                row[k + "_hi"] = round(v[2], 4)
            else:
                row[k] = v
        flat.append(row)
    pd.DataFrame(flat).to_csv(OUT / "summary_regimes.csv", index=False)
    print("\nSaved results to behavioural/results/")


if __name__ == "__main__":
    main()
