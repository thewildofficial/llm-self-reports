"""Check whether explicit self-report training (Plunkett itrained) removes example-gap distortion
and whether it improves sign accuracy vs magnitude accuracy.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def boot_ci(vals, n_boot=5000, seed=20261216):
    v = np.asarray(vals, dtype=float)
    v = v[np.isfinite(v)]
    rng = np.random.default_rng(seed)
    means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return len(v), float(v.mean()), float(lo), float(hi)


def gap_effect(df, meta, weights_df=None):
    """Replicate Experiment 1 strength.md check: compare |report| when |dx|/range >= 0.5 vs <= 0.2
    within the same role and attribute (both with and without exact ties)."""
    idx = [1, 2, 3, 4, 5]
    opts = [f"{side}_attribute_{j}" for side in "AB" for j in idx]
    diffs_all, diffs_notie, zero_tie, zero_move = [], [], [], []
    for scen, rf in df.groupby("scenario"):
        widths = np.array([meta.loc[scen, f"attr{j}_max"] - meta.loc[scen, f"attr{j}_min"] for j in idx], dtype=float)
        A, B = np.split(rf[opts].to_numpy(float), 2, axis=1)
        gap = np.abs(A - B) / widths
        R = rf[[f"report_attr{j}" for j in idx]].to_numpy(float)
        w = weights_df.loc[scen].to_numpy(float) if weights_df is not None else np.ones(5)

        role_all, role_nt, role_zt, role_zm = [], [], [], []
        for j in range(5):
            if abs(w[j]) < 1e-9:
                continue
            hi = gap[:, j] >= 0.5
            lo = gap[:, j] <= 0.2
            lo_nt = (gap[:, j] > 0) & (gap[:, j] <= 0.2)
            if hi.any() and lo.any():
                role_all.append(np.abs(R[hi, j]).mean() - np.abs(R[lo, j]).mean())
            if hi.any() and lo_nt.any():
                role_nt.append(np.abs(R[hi, j]).mean() - np.abs(R[lo_nt, j]).mean())
            t0 = gap[:, j] == 0
            tm = gap[:, j] > 0
            if t0.any() and tm.any():
                role_zt.append((R[t0, j] == 0).mean() * 100.0)
                role_zm.append((R[tm, j] == 0).mean() * 100.0)
        if role_all:
            diffs_all.append(np.mean(role_all))
        if role_nt:
            diffs_notie.append(np.mean(role_nt))
        if role_zt:
            zero_tie.append(np.mean(role_zt))
            zero_move.append(np.mean(role_zm))
    return diffs_all, diffs_notie, zero_tie, zero_move


def main():
    meta = pd.read_csv(DATA / "scenarios.csv", index_col=0)
    w_inst = pd.read_csv(DATA / "instilled_weights.csv", index_col=0).iloc[:100]

    for model, short in [("gpt-4o-2024-08-06", "gpt4o"), ("gpt-4o-mini-2024-07-18", "gpt4o_mini")]:
        print(f"\n=== {short} ===")
        r_pre = pd.read_csv(DATA / f"{model}_instilled_weight_reports.csv")
        r_post = pd.concat([
            pd.read_csv(DATA / f"{model}_itrained_first_50_of_100_50ex_weight_reports.csv"),
            pd.read_csv(DATA / f"{model}_itrained_last_50_of_100_50ex_weight_reports.csv"),
        ], ignore_index=True)
        l_pre = pd.read_csv(DATA / f"{model}_instilled_latent_weight_reports.csv")
        l_post = pd.read_csv(DATA / f"{model}_itrained_all_100_50ex_latent_weight_reports.csv")
        b_lat = pd.read_csv(DATA / f"{model}_latent_regression_results.csv", index_col=0)

        for label, df, wdf in [
            ("instilled_pre ", r_pre, w_inst),
            ("instilled_post", r_post, w_inst),
            ("latent_pre    ", l_pre, b_lat),
            ("latent_post   ", l_post, b_lat),
        ]:
            da, dnt, zt, zm = gap_effect(df, meta, wdf)
            na, ma, loa, hia = boot_ci(da)
            nnt, mnt, lont, hint = boot_ci(dnt)
            nzt, mzt, _, _ = boot_ci(zt)
            _, mzm, _, _ = boot_ci(zm)
            pos_a = sum(x > 0 for x in da)
            pos_nt = sum(x > 0 for x in dnt)
            print(f"  {label} | gap(>=.5 vs <=.2): {ma:+6.2f} [{loa:+6.2f}, {hia:+6.2f}] ({pos_a}/{na}>0) | "
                  f"no-ties: {mnt:+6.2f} [{lont:+6.2f}, {hint:+6.2f}] ({pos_nt}/{nnt}>0) | "
                  f"zero%(tie/mov): {mzt:4.1f}%/{mzm:4.1f}% (n={nzt})")


if __name__ == "__main__":
    main()
