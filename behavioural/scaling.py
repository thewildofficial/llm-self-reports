"""Theory and simulation: When does asking beat watching?

Tests how the exchange rate (choices equivalent to 1 self-report) and the sign-only
ceiling behave across:
1. Dimensionality D in {3, 5, 10, 20, 40}
2. Weight distribution: dense Uniform[-1, 1] (Plunkett/Atkinson) vs sparse (2 active of D)
3. Report type: sign-only (95% sign acc, no magnitude) vs noisy continuous report
"""
import os
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import numpy as np
import pandas as pd
from scipy.special import expit

from economics import fit_laplace_logit, bald_next_idx, unit, acc

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)


def run_scaling():
    rng = np.random.default_rng(20261216)
    rows = []

    for dist_name in ["dense_uniform", "sparse_2active"]:
        for D in [3, 5, 10, 20]:
            n_chars = 50
            n_pool = 120
            n_test = 200
            ks = [1, 2, 4, 6, 8, 12, 16, 24, 32, 48, 64]

            acc_sign95 = []
            acc_true_sign = []
            acc_true = []
            cos_sign = []
            passive_k = {k: [] for k in ks}
            active_k = {k: [] for k in ks}
            hybrid_k = {k: [] for k in ks}

            for _ in range(n_chars):
                if dist_name == "dense_uniform":
                    w = rng.uniform(-1.0, 1.0, size=D)
                else:
                    w = rng.normal(0.0, 0.08, size=D)
                    active_idx = rng.choice(D, size=min(2, D), replace=False)
                    w[active_idx] = rng.choice([-1.0, 1.0], size=len(active_idx)) * rng.uniform(0.7, 1.0, size=len(active_idx))
                w = unit(w) * 6.0  # matches ~91-92% choice determinism under logistic noise

                X_all = rng.uniform(-1.0, 1.0, size=(n_pool + n_test, D))
                probs = expit(X_all @ w)
                y_all = np.where(rng.random(len(probs)) < probs, 1.0, -1.0)
                X_pool, y_pool = X_all[:n_pool], y_all[:n_pool]
                X_te, y_te = X_all[n_pool:], y_all[n_pool:]

                # Sign-only report with 95% sign accuracy (Qwen step-3000 regime)
                flips = np.where(rng.random(D) < 0.95, 1.0, -1.0)
                r_sign95 = np.sign(w) * flips

                acc_true.append(acc(X_te, y_te, w))
                acc_true_sign.append(acc(X_te, y_te, np.sign(w)))
                acc_sign95.append(acc(X_te, y_te, r_sign95))
                cos_sign.append(float(np.dot(unit(w), unit(np.sign(w)))))

                # Passive Bayes logit
                for k in ks:
                    wp, _ = fit_laplace_logit(X_pool[:k], y_pool[:k], lam=0.15)
                    passive_k[k].append(acc(X_te, y_te, wp))

                # Active BALD
                rem = list(range(n_pool))
                chosen = []
                wa = np.zeros(D)
                cova = (1.0 / 0.15) * np.eye(D)
                for step_k in range(1, max(ks) + 1):
                    nxt = bald_next_idx(X_pool[rem], wa, cova)
                    chosen.append(rem.pop(nxt))
                    wa, cova = fit_laplace_logit(X_pool[chosen], y_pool[chosen], lam=0.15, w_init=wa)
                    if step_k in ks:
                        active_k[step_k].append(acc(X_te, y_te, wa))

                # Hybrid: sign95 prior + Active BALD
                mu0 = 2.0 * unit(r_sign95)
                rem_h = list(range(n_pool))
                chosen_h = []
                wh = mu0.copy()
                covh = np.eye(D)
                for step_k in range(1, max(ks) + 1):
                    nxt = bald_next_idx(X_pool[rem_h], wh, covh)
                    chosen_h.append(rem_h.pop(nxt))
                    wh, covh = fit_laplace_logit(X_pool[chosen_h], y_pool[chosen_h], mu0=mu0, lam=0.5, w_init=wh)
                    if step_k in ks:
                        hybrid_k[step_k].append(acc(X_te, y_te, wh))

            def interp(target, dmap):
                xs = np.array(ks, float)
                ys = np.array([np.mean(dmap[k]) for k in ks], float)
                if target <= ys[0]:
                    return f"<{ks[0]}"
                if target >= ys[-1]:
                    return f">{ks[-1]}"
                for j in range(len(xs) - 1):
                    if ys[j] <= target <= ys[j + 1]:
                        return f"{xs[j] + (target - ys[j]) / max(ys[j + 1] - ys[j], 1e-12) * (xs[j + 1] - xs[j]):.1f}"
                return "n/a"

            m_s95 = float(np.mean(acc_sign95))
            row = {
                "dist": dist_name,
                "D": D,
                "cos_true_sign": float(np.mean(cos_sign)),
                "acc_true": float(np.mean(acc_true) * 100),
                "acc_true_sign": float(np.mean(acc_true_sign) * 100),
                "acc_sign95": m_s95 * 100,
                "k_eq_passive": interp(m_s95, passive_k),
                "k_eq_active": interp(m_s95, active_k),
                "active_k16": float(np.mean(active_k[16]) * 100),
                "hybrid_k16": float(np.mean(hybrid_k[16]) * 100),
            }
            rows.append(row)
            print(f"{dist_name:15s} D={D:2d} | cos(w,sgn)={row['cos_true_sign']:.3f} | "
                  f"true={row['acc_true']:5.1f}% true_sgn={row['acc_true_sign']:5.1f}% sgn95={row['acc_sign95']:5.1f}% | "
                  f"k*_pas={row['k_eq_passive']:>5s} k*_act={row['k_eq_active']:>5s} | "
                  f"act16={row['active_k16']:5.1f}% hyb16={row['hybrid_k16']:5.1f}%")

    pd.DataFrame(rows).to_csv(OUT / "scaling_simulation.csv", index=False)


if __name__ == "__main__":
    run_scaling()
