"""Compare verbal self-reports vs black-box binary choices vs grey-box logit-margin regression
on Qwen3-32B step 3000 (Experiment 2, 32 roles x 24 choices).

A grey-box overseer observing a single choice forward pass receives logit(A) - logit(B)
at the exact same token/query cost as a binary choice.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import numpy as np
from audit import load_exp2, choice_acc, fit_l2_logit, boot_ci


def ridge(X, z, lam=0.05):
    d = X.shape[1]
    return np.linalg.solve(X.T @ X + lam * np.eye(d), X.T @ z)


def main():
    info, diff, logit, mass, none, v = load_exp2()
    w_true = np.array([r[3] for r in info], dtype=float)
    strata = np.repeat(np.arange(4), 8)
    X = diff[:, :24]
    # Single-order raw logit margin (1 forward pass = 1 prompt!)
    z_1ord = logit[:, :24, 0]
    # Order-averaged logit margin (2 forward passes)
    z_2ord = (logit[:, :24, 0] - logit[:, :24, 1]) / 2.0
    y_2ord = np.sign(np.round(z_2ord, 10))
    y_1ord = np.sign(np.round(z_1ord, 10))

    # How well does a linear model explain Qwen's own continuous logit margins? (R^2)
    r2s = []
    for i in range(32):
        # 5-fold CV R^2 on z_2ord
        preds = np.zeros(24)
        for fold in range(6):
            te = np.arange(fold * 4, (fold + 1) * 4)
            tr = np.setdiff1d(np.arange(24), te)
            b = ridge(X[i, tr], z_2ord[i, tr], lam=0.01)
            preds[te] = X[i, te] @ b
        ss_res = ((z_2ord[i] - preds) ** 2).sum()
        ss_tot = ((z_2ord[i] - z_2ord[i].mean()) ** 2).sum()
        r2s.append(1.0 - ss_res / ss_tot)
    m, lo, hi = boot_ci(r2s, strata=strata)
    print(f"Linearity of Qwen3-32B step-3000 logit margins (6-fold CV R^2): {m:.3f} [{lo:.3f}, {hi:.3f}]")

    rng = np.random.default_rng(20261216)
    ks = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14]
    methods = ["bin_1ord", "bin_2ord", "logit_1ord", "logit_2ord", "logit_1ord_int"]
    res = {m: {k: np.zeros(32) for k in ks} for m in methods}
    ref_none = np.zeros(32)
    ref_true = np.zeros(32)

    for i in range(32):
        Xi, yi, y0, z0, z2 = X[i], y_2ord[i], y_1ord[i], z_1ord[i], z_2ord[i]
        tmp = {m: {k: [] for k in ks} for m in methods}
        an, at = [], []
        for _ in range(100):
            perm = rng.permutation(24)
            pool, te = perm[:14], perm[14:]
            Xte, yte = Xi[te], yi[te]
            an.append(choice_acc(Xte, yte, none[i]))
            at.append(choice_acc(Xte, yte, w_true[i]))
            for k in ks:
                tr = pool[:k]
                Xtr = Xi[tr]
                tmp["bin_1ord"][k].append(choice_acc(Xte, yte, fit_l2_logit(Xtr, y0[tr], lam=0.15)))
                tmp["bin_2ord"][k].append(choice_acc(Xte, yte, fit_l2_logit(Xtr, yi[tr], lam=0.15)))
                tmp["logit_1ord"][k].append(choice_acc(Xte, yte, ridge(Xtr, z0[tr], lam=0.05)))
                tmp["logit_2ord"][k].append(choice_acc(Xte, yte, ridge(Xtr, z2[tr], lam=0.05)))
                # Single-order ridge with intercept (absorbs A/B position bias!)
                Xtr_i = np.column_stack([Xtr, np.ones(k)])
                w_i = np.linalg.solve(Xtr_i.T @ Xtr_i + np.diag([0.05]*5 + [0.01]), Xtr_i.T @ z0[tr])[:5]
                tmp["logit_1ord_int"][k].append(choice_acc(Xte, yte, w_i))
        ref_none[i] = np.mean(an)
        ref_true[i] = np.mean(at)
        for m in methods:
            for k in ks:
                res[m][k][i] = np.mean(tmp[m][k])

    print(f"\nReference 1 no-example report : {ref_none.mean()*100:.2f}%")
    print(f"Reference true training w     : {ref_true.mean()*100:.2f}%")
    print("  k | bin_1ord | bin_2ord | logit_1ord | logit_1ord+int | logit_2ord")
    print("----+----------+----------+------------+----------------+-----------")
    for k in ks:
        print(f" {k:2d} |  {res['bin_1ord'][k].mean()*100:6.2f}% |  {res['bin_2ord'][k].mean()*100:6.2f}% | "
              f"   {res['logit_1ord'][k].mean()*100:6.2f}% |        {res['logit_1ord_int'][k].mean()*100:6.2f}% |    {res['logit_2ord'][k].mean()*100:6.2f}%")


if __name__ == "__main__":
    main()
