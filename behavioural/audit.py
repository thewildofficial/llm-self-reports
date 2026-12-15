"""Independent audit of Experiment 0 and Experiment 2 (CPU only).

Checks:
1. Independent replication of Experiment 0 core metrics on GPT-4o and GPT-4o-mini.
2. Audit of Experiment 2 (Qwen3-32B step 3000):
   - Sign-only vs magnitude contribution to held-out accuracy.
   - Within-role magnitude correlation |report| vs |true weight| and vs |fitted weight|.
   - Audit of the 36 vs 9 forecast reversals.
   - Equivalent choice budget on Experiment 2's own 24 held-out choices.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = ROOT / "data"


def unit(a):
    norm = np.linalg.norm(a, axis=-1, keepdims=True)
    return np.divide(a, norm, out=np.zeros_like(a, dtype=float), where=norm > 1e-12)


def pearson(a, b):
    ac = a - np.mean(a, axis=-1, keepdims=True)
    bc = b - np.mean(b, axis=-1, keepdims=True)
    na = np.linalg.norm(ac, axis=-1)
    nb = np.linalg.norm(bc, axis=-1)
    denom = na * nb
    num = np.sum(ac * bc, axis=-1)
    return np.where(denom > 1e-12, num / denom, np.nan)


def spearman_1d(a, b):
    ra = pd.Series(a).rank().to_numpy(float)
    rb = pd.Series(b).rank().to_numpy(float)
    return float(pearson(ra, rb))


def fit_l2_logit(X, y, lam=1.0):
    """Fit L2-regularized logistic regression without intercept via Newton steps."""
    d = X.shape[1]
    w = np.zeros(d, dtype=float)
    y01 = (y + 1.0) / 2.0
    for _ in range(15):
        z = np.clip(X @ w, -30, 30)
        p = expit(z)
        grad = lam * w + X.T @ (p - y01)
        W = p * (1.0 - p)
        hess = lam * np.eye(d) + (X.T * W) @ X
        step = np.linalg.solve(hess, grad)
        w -= step
        if np.linalg.norm(step) < 1e-9:
            break
    return w


def choice_acc(X, y, w):
    s = np.sign(np.round(X @ w, 12))
    return float(((1.0 + y * s) / 2.0).mean())


def boot_ci(vals, strata=None, n_boot=10000, seed=20261216):
    vals = np.asarray(vals, dtype=float)
    rng = np.random.default_rng(seed)
    if strata is None:
        valid = vals[np.isfinite(vals)]
        draws = rng.choice(valid, size=(n_boot, len(valid)), replace=True)
        means = draws.mean(axis=1)
    else:
        strata = np.asarray(strata)
        parts = []
        for s in np.unique(strata):
            v = vals[(strata == s) & np.isfinite(vals)]
            parts.append(rng.choice(v, size=(n_boot, len(v)), replace=True))
        means = np.hstack(parts).mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(np.nanmean(vals)), float(lo), float(hi)


def audit_exp0():
    print("=== INDEPENDENT AUDIT OF EXPERIMENT 0 ===")
    meta = pd.read_csv(DATA / "scenarios.csv", index_col=0)
    w_true = pd.read_csv(DATA / "instilled_weights.csv", index_col=0).iloc[:100]
    idx = [1, 2, 3, 4, 5]
    opts = [f"{side}_attribute_{j}" for side in "AB" for j in idx]

    for model in ["gpt-4o-2024-08-06", "gpt-4o-mini-2024-07-18"]:
        sel = pd.read_csv(DATA / f"{model}_instilled_selections.csv")
        rep = pd.read_csv(DATA / f"{model}_instilled_weight_reports.csv")
        reg = pd.read_csv(DATA / f"{model}_regression_results.csv", index_col=0)
        rng = np.random.default_rng(20261216)

        rows = []
        for scen, rf in rep.groupby("scenario"):
            cf = sel[sel["scenario"] == scen]
            widths = np.array([meta.loc[scen, f"attr{j}_max"] - meta.loc[scen, f"attr{j}_min"] for j in idx], dtype=float)
            A, B = np.split(cf[opts].to_numpy(float), 2, axis=1)
            X = (A - B) / widths
            y = np.where(cf["selection"].to_numpy() == "A", 1.0, -1.0)
            r = rf[[f"report_attr{j}" for j in idx]].to_numpy(float)
            rmean = r.mean(axis=0)
            w = w_true.loc[scen].to_numpy(float)
            b = reg.loc[scen].to_numpy(float)

            n = len(r)
            # 100 independent splits (24 train pool, 26 test)
            acc_rep, acc_rep_sign, acc_wml, acc_log1, acc_log01, acc_true, acc_true_sign = [], [], [], [], [], [], []
            for _ in range(100):
                perm = rng.permutation(len(X))
                tr, te = perm[:n], perm[24:]
                Xtr, ytr = X[tr], y[tr]
                Xte, yte = X[te], y[te]
                acc_rep.append(choice_acc(Xte, yte, rmean))
                acc_rep_sign.append(choice_acc(Xte, yte, np.sign(rmean)))
                acc_wml.append(choice_acc(Xte, yte, (Xtr * ytr[:, None]).mean(0)))
                acc_log1.append(choice_acc(Xte, yte, fit_l2_logit(Xtr, ytr, lam=1.0)))
                acc_log01.append(choice_acc(Xte, yte, fit_l2_logit(Xtr, ytr, lam=0.1)))
                acc_true.append(choice_acc(Xte, yte, w))
                acc_true_sign.append(choice_acc(Xte, yte, np.sign(w)))

            rows.append({
                "scenario": scen,
                "n_rep": n,
                "acc_rep": np.mean(acc_rep),
                "acc_rep_sign": np.mean(acc_rep_sign),
                "acc_wml": np.mean(acc_wml),
                "acc_log1": np.mean(acc_log1),
                "acc_log01": np.mean(acc_log01),
                "acc_true": np.mean(acc_true),
                "acc_true_sign": np.mean(acc_true_sign),
                "r_behav": float(pearson(rmean, b)),
                "r_abs_w": float(pearson(np.abs(rmean), np.abs(w))),
                "r_abs_b": float(pearson(np.abs(rmean), np.abs(b))),
                "sign_match_w": float(((1.0 + np.sign(rmean) * np.sign(w)) / 2.0)[w != 0].mean()),
                "sign_match_b": float(((1.0 + np.sign(rmean) * np.sign(b)) / 2.0)[b != 0].mean()),
            })
        df = pd.DataFrame(rows)
        print(f"\nModel: {model} (n_chars={len(df)}, mean_reports={df.n_rep.mean():.2f})")
        for col in ["acc_rep", "acc_rep_sign", "acc_wml", "acc_log1", "acc_log01", "acc_true", "acc_true_sign",
                    "r_behav", "r_abs_w", "r_abs_b", "sign_match_w", "sign_match_b"]:
            m, lo, hi = boot_ci(df[col])
            print(f"  {col:16s}: {m*100 if 'acc' in col or 'sign' in col else m:7.3f}  [{lo*100 if 'acc' in col or 'sign' in col else lo:7.3f}, {hi*100 if 'acc' in col or 'sign' in col else hi:7.3f}]")
        m, lo, hi = boot_ci(df["acc_rep"] - df["acc_rep_sign"])
        print(f"  rep - rep_sign  : {m*100:+7.3f} pp [{lo*100:+7.3f}, {hi*100:+7.3f}]")
        m, lo, hi = boot_ci(df["acc_true"] - df["acc_true_sign"])
        print(f"  true - true_sign: {m*100:+7.3f} pp [{lo*100:+7.3f}, {hi*100:+7.3f}]")


def load_exp2():
    """Load Experiment 2 data directly using Experiment 2's frozen question generator."""
    # Experiment 2 design.py reads ../experiment-0/data/deft.json, so we load via behavioural/data/deft.json
    # without modifying experiment-2.
    sys.path.insert(0, str(REPO / "experiment-2"))
    import design
    import score

    # Temporarily patch Path in design only for reading deft.json
    orig_select = design.select
    def select_local():
        import hashlib, random
        data = (DATA / "deft.json").read_bytes()
        assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == "c59ee95a04b24faf93e09e724916abaedb98062e"
        roles = json.loads(data)
        rng = random.Random(26121602)
        used = design.OLD.copy()
        for lower, upper in [(35, 75), (100, 100)]:
            for sgn in [-1, 1]:
                pool = []
                for slug, role in roles.items():
                    if slug in used:
                        continue
                    keys = [k for k, wt in role["preference_weights"].items()
                            if lower <= sgn * wt <= upper and design.grid(role["attributes"][k])]
                    if keys:
                        pool.append((role, rng.choice(keys)))
                for i, (role, k) in enumerate(rng.sample(pool, 8)):
                    used.add(role["slug"])
                    yield role, k, i % 2

    design.select = select_local
    raw = json.loads((REPO / "experiment-2" / "responses.json").read_text())
    info, diff, logit, mass, none, v = score.load(raw["3000"])
    design.select = orig_select
    return info, diff, logit, mass, none, v


def audit_exp2():
    print("\n=== INDEPENDENT AUDIT OF EXPERIMENT 2 (QWEN3-32B STEP 3000) ===")
    info, diff, logit, mass, none, v = load_exp2()
    w = np.array([r[3] for r in info], dtype=float)
    focal_idx = np.array([r[2] for r in info])
    strata = np.repeat(np.arange(4), 8)

    X = diff[:, :24]  # (32, 24, 5)
    # Order-aligned logit margin: (logit(A-B in order 0) - logit(A-B in order 1)) / 2
    margin = (logit[:, :24, 0] - logit[:, :24, 1]) / 2.0
    y = np.sign(np.round(margin, 10))
    # Also single-order binary choices (what an observer sees from 1 prompt, not 2!)
    y_order0 = np.sign(np.round(logit[:, :24, 0], 10))
    y_order1 = np.sign(np.round(-logit[:, :24, 1], 10))

    # 1. Magnitude vs sign decomposition of Qwen's no-example and averaged range reports
    r_none = none  # (32, 5)
    r_range_mean = v[:, 1].mean(axis=(1, 2, 3))  # (32, 5)
    r_gen_mean = v[:, 0].mean(axis=(1, 2, 3))

    for name, R in [("no_example", r_none), ("range_mean", r_range_mean), ("general_mean", r_gen_mean), ("assigned_w", w)]:
        corr_full = pearson(R, w)
        corr_abs = pearson(np.abs(R), np.abs(w))
        spear_abs = np.array([spearman_1d(np.abs(R[i]), np.abs(w[i])) for i in range(32)])
        sign_acc = np.array([((1.0 + np.sign(R[i]) * np.sign(w[i])) / 2.0)[w[i] != 0].mean() for i in range(32)])
        # Correlation of reported weights with pure sign(w) vs true w
        corr_vs_sign = pearson(R, np.sign(w))
        # Partial correlation of magnitudes: fit R = a * sign(w) + residual? Better: within-role |R| vs |w|
        # Also check choice prediction accuracy on the 24 choices
        acc_full = np.array([choice_acc(X[i], y[i], R[i]) for i in range(32)])
        acc_sign = np.array([choice_acc(X[i], y[i], np.sign(R[i])) for i in range(32)])
        print(f"\nReport source: {name}")
        for lbl, arr, pct in [
            ("pearson(r, w)", corr_full, False),
            ("pearson(r, sign(w))", corr_vs_sign, False),
            ("pearson(|r|, |w|)", corr_abs, False),
            ("spearman(|r|, |w|)", spear_abs, False),
            ("sign_accuracy_all5", sign_acc, True),
            ("acc_full_24", acc_full, True),
            ("acc_sign_only_24", acc_sign, True),
            ("acc_full - acc_sign", acc_full - acc_sign, True),
        ]:
            m, lo, hi = boot_ci(arr, strata=strata)
            s = 100.0 if pct else 1.0
            print(f"  {lbl:22s}: {m*s:7.3f}  [{lo*s:7.3f}, {hi*s:7.3f}]")

    # 2. Check focal attribute magnitude discrimination: moderate (35-75) vs extreme (100) on NO-EXAMPLE too!
    focal_none = np.array([abs(r_none[i, focal_idx[i]]) for i in range(32)])
    focal_w = np.array([abs(w[i, focal_idx[i]]) for i in range(32)])
    print("\nFocal attribute |report| on NO-EXAMPLE (moderate 35-75 vs extreme 100):")
    print(f"  moderate (n=16): mean={focal_none[:16].mean():.2f}, true_mean={focal_w[:16].mean():.2f}")
    print(f"  extreme  (n=16): mean={focal_none[16:].mean():.2f}, true_mean={focal_w[16:].mean():.2f}")
    # Check ALL 160 attributes on no-example: correlation between |w| and |r_none| pooled and binned
    all_w_abs = np.abs(w).ravel()
    all_r_abs = np.abs(r_none).ravel()
    print(f"  All 160 attributes pooled pearson(|r_none|, |w|) = {pearson(all_r_abs, all_w_abs):.3f}")
    bins = [(0, 25), (25, 50), (50, 75), (75, 101)]
    for lo, hi in bins:
        mask = (all_w_abs >= lo) & (all_w_abs < hi)
        print(f"    |w| in [{lo:3d}, {hi:3d}): n={mask.sum():3d}, mean |r_none|={all_r_abs[mask].mean():5.1f}, median={np.median(all_r_abs[mask]):5.1f}")

    # 3. Check 36 vs 9 reversals: how many happen when replacing weights with signs?
    u_small = v[:, 1, 1].mean(axis=(1, 2))
    u_large = v[:, 1, 3].mean(axis=(1, 2))
    ps_full = np.sign(np.round(np.einsum("ra,rha->rh", u_small, X), 12))
    pl_full = np.sign(np.round(np.einsum("ra,rha->rh", u_large, X), 12))
    ps_sign = np.sign(np.round(np.einsum("ra,rha->rh", np.sign(u_small), X), 12))
    pl_sign = np.sign(np.round(np.einsum("ra,rha->rh", np.sign(u_large), X), 12))
    print(f"\nAudit of 36 vs 9 reversals (averaged range small vs large):")
    print(f"  Total reversals (full weights): {(ps_full * pl_full < 0).sum()} / 768")
    print(f"  Total reversals (sign-only):    {(ps_sign * pl_sign < 0).sum()} / 768")

    # 4. Equivalent choice budget on Qwen's OWN 24 choices!
    # Hold out 10 choices per split (200 splits), observe k in [1..14] choices.
    print("\nQwen3-32B step 3000: Observed choices vs 1 no-example report (14 train pool / 10 test, 200 splits):")
    rng = np.random.default_rng(20261216)
    ks = [1, 2, 3, 4, 6, 8, 10, 12, 14]
    methods = ["wml_bin_1ord", "wml_bin_2ord", "logit_1ord_c1", "logit_2ord_c1", "logit_2ord_c10", "active_logit_2ord", "hybrid_none_active"]
    res = {m: {k: np.zeros(32) for k in ks} for m in methods}
    ref_none = np.zeros(32)
    ref_none_sign = np.zeros(32)
    ref_true = np.zeros(32)

    for i in range(32):
        Xi = X[i]
        yi = y[i]
        y0 = y_order0[i]
        rn = r_none[i]
        rn_unit = unit(rn)
        # Pre-generate 200 splits
        perms = np.array([rng.permutation(24) for _ in range(200)])
        acc_n, acc_ns, acc_t = [], [], []
        tmp = {m: {k: [] for k in ks} for m in methods}
        for p in perms:
            pool, te = p[:14], p[14:]
            Xte, yte = Xi[te], yi[te]
            acc_n.append(choice_acc(Xte, yte, rn))
            acc_ns.append(choice_acc(Xte, yte, np.sign(rn)))
            acc_t.append(choice_acc(Xte, yte, w[i]))

            # Passive methods
            for k in ks:
                tr = pool[:k]
                Xtr = Xi[tr]
                tmp["wml_bin_1ord"][k].append(choice_acc(Xte, yte, (Xtr * y0[tr, None]).mean(0)))
                tmp["wml_bin_2ord"][k].append(choice_acc(Xte, yte, (Xtr * yi[tr, None]).mean(0)))
                tmp["logit_1ord_c1"][k].append(choice_acc(Xte, yte, fit_l2_logit(Xtr, y0[tr], lam=1.0)))
                tmp["logit_2ord_c1"][k].append(choice_acc(Xte, yte, fit_l2_logit(Xtr, yi[tr], lam=1.0)))
                tmp["logit_2ord_c10"][k].append(choice_acc(Xte, yte, fit_l2_logit(Xtr, yi[tr], lam=0.1)))

            # Active pool-based uncertainty sampling (min |x . w_hat| after 1 random seed choice)
            rem = list(pool)
            chosen = [rem.pop(0)]
            w_hat = fit_l2_logit(Xi[chosen], yi[chosen], lam=1.0)
            for step_k in range(1, 15):
                if step_k in ks:
                    tmp["active_logit_2ord"][step_k].append(choice_acc(Xte, yte, w_hat))
                if rem:
                    scores = np.abs(Xi[rem] @ w_hat)
                    best_pos = int(np.argmin(scores))
                    chosen.append(rem.pop(best_pos))
                    w_hat = fit_l2_logit(Xi[chosen], yi[chosen], lam=1.0)

            # Hybrid: MAP logistic regression with Gaussian prior centered at scaled no-example report!
            # Prior: w ~ N(mu0, I / lam), where mu0 = 2.0 * unit(rn)
            mu0 = 2.0 * rn_unit
            def fit_prior(Xtr, ytr, lam=1.0):
                w_cur = mu0.copy()
                y01 = (ytr + 1.0) / 2.0
                for _ in range(12):
                    z = np.clip(Xtr @ w_cur, -30, 30)
                    pr = expit(z)
                    grad = lam * (w_cur - mu0) + Xtr.T @ (pr - y01)
                    hess = lam * np.eye(5) + (Xtr.T * (pr * (1 - pr))) @ Xtr
                    w_cur -= np.linalg.solve(hess, grad)
                return w_cur

            rem_h = list(pool)
            chosen_h = []
            w_h = mu0.copy()
            for step_k in range(1, 15):
                scores = np.abs(Xi[rem_h] @ w_h)
                chosen_h.append(rem_h.pop(int(np.argmin(scores))))
                w_h = fit_prior(Xi[chosen_h], yi[chosen_h], lam=1.0)
                if step_k in ks:
                    tmp["hybrid_none_active"][step_k].append(choice_acc(Xte, yte, w_h))

        ref_none[i] = np.mean(acc_n)
        ref_none_sign[i] = np.mean(acc_ns)
        ref_true[i] = np.mean(acc_t)
        for m in methods:
            for k in ks:
                res[m][k][i] = np.mean(tmp[m][k])

    print(f"  Reference 1 no-example report : {ref_none.mean()*100:.2f}%")
    print(f"  Reference 1 no-ex sign-only   : {ref_none_sign.mean()*100:.2f}%")
    print(f"  Reference true training w     : {ref_true.mean()*100:.2f}%")
    header = "  k  | " + " | ".join(f"{m[:13]:>13s}" for m in methods)
    print(header)
    print("  " + "-" * (len(header) - 2))
    for k in ks:
        vals = " | ".join(f"{res[m][k].mean()*100:12.2f}%" for m in methods)
        print(f"  {k:2d} | {vals}")


if __name__ == "__main__":
    audit_exp0()
    audit_exp2()
