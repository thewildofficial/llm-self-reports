"""Focused audit of magnitude recovery vs sign polarity and example gap in Qwen3-32B step 3000
and GPT-4o (pre and post report training).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

from pathlib import Path
import numpy as np
import pandas as pd

from audit import load_exp2, pearson, boot_ci

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def main():
    print("=== QWEN3-32B STEP 3000 (EXPERIMENT 2): MAGNITUDE BY SIGN, TRUE STRENGTH, AND GAP ===")
    info, diff, logit, mass, none, v = load_exp2()
    w = np.array([r[3] for r in info], dtype=float)
    fidx = np.array([r[2] for r in info])
    strata = np.repeat(np.arange(4), 8)

    print("Condition | mod-(35-75) | mod+(35-75) | ext-(100) | ext+(100) | pos-neg | ext-mod")
    print("----------+-------------+-------------+-----------+-----------+---------+--------")
    nmags = np.array([abs(none[i, fidx[i]]) for i in range(32)]).reshape(4, 8).mean(1)
    print(f"{'no_ex':9s} | {nmags[0]:11.2f} | {nmags[1]:11.2f} | {nmags[2]:9.2f} | {nmags[3]:9.2f} | "
          f"{((nmags[1]+nmags[3])-(nmags[0]+nmags[2]))/2:+7.2f} | {((nmags[2]+nmags[3])-(nmags[0]+nmags[1]))/2:+7.2f}")
    for g, gname in enumerate(["tie", "small", "medium", "large"]):
        mags = np.array([abs(v[i, 1, g, :, :, fidx[i]]).mean() for i in range(32)]).reshape(4, 8).mean(1)
        print(f"{'range_'+gname[:3]:9s} | {mags[0]:11.2f} | {mags[1]:11.2f} | {mags[2]:9.2f} | {mags[3]:9.2f} | "
              f"{((mags[1]+mags[3])-(mags[0]+mags[2]))/2:+7.2f} | {((mags[2]+mags[3])-(mags[0]+mags[1]))/2:+7.2f}")

    # Compare actual choice-fitted weights (via logit regression on the 24 choices!) vs true w and vs reported |r|
    X = diff[:, :24]
    z = (logit[:, :24, 0] - logit[:, :24, 1]) / 2.0
    b_logit = np.array([np.linalg.solve(X[i].T @ X[i] + 0.01 * np.eye(5), X[i].T @ z[i]) for i in range(32)])
    r_b_w = pearson(b_logit, w)
    r_abs_b_w = pearson(np.abs(b_logit), np.abs(w))
    r_abs_none_b = pearson(np.abs(none), np.abs(b_logit))
    r_full_none_b = pearson(none, b_logit)
    print("\nComparing Qwen's ACTUAL choice weights (from 24 logit margins) vs true w vs no-example report:")
    for lbl, arr in [
        ("pearson(b_choice, w_true)", r_b_w),
        ("pearson(|b_choice|, |w_true|)", r_abs_b_w),
        ("pearson(r_none, b_choice)", r_full_none_b),
        ("pearson(|r_none|, |b_choice|)", r_abs_none_b),
    ]:
        m, lo, hi = boot_ci(arr, strata=strata)
        print(f"  {lbl:30s}: {m:.3f} [{lo:.3f}, {hi:.3f}]")

    # Focal choice weight magnitude: does Qwen's DECISION actually distinguish moderate (35-75) from extreme (100)?
    # Normalize each role's b_logit by its max abs weight (so scale matches 0..100)
    b_norm = 100.0 * np.abs(b_logit) / np.abs(b_logit).max(axis=1, keepdims=True)
    fb = np.array([b_norm[i, fidx[i]] for i in range(32)]).reshape(4, 8).mean(1)
    print(f"\nActual choice weight (scaled to max=100) for focal attribute:")
    print(f"  mod-={fb[0]:.1f}  mod+={fb[1]:.1f}  ext-={fb[2]:.1f}  ext+={fb[3]:.1f}  "
          f"(pos-neg={((fb[1]+fb[3])-(fb[0]+fb[2]))/2:+.1f}, ext-mod={((fb[2]+fb[3])-(fb[0]+fb[1]))/2:+.1f})")


if __name__ == "__main__":
    main()
