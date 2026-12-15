"""Generate publication-quality figures for the behavioural/ study."""
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-cache")

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results"


def make_figures():
    curves = pd.read_csv(RES / "query_curves.csv")
    summ = pd.read_csv(RES / "summary_regimes.csv").set_index("regime")

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.22,
        "grid.linestyle": "--",
    })

    # Figure 1: 2x3 panel of query-budget curves across the key regimes
    panels = [
        ("gpt4o_instilled_pre", "GPT-4o · Instilled (pre-report-train)"),
        ("gpt4o_instilled_post", "GPT-4o · Instilled (post-report-train*)"),
        ("gpt4o_latent_pre", "GPT-4o · Native prefs (pre-report-train)"),
        ("gpt4o_latent_post", "GPT-4o · Native prefs (post-report-train*)"),
        ("gpt4o_mini_instilled_post", "GPT-4o-mini · Instilled (post-report-train*)"),
        ("qwen3_32b_step3000_noex", "Qwen3-32B step 3000 · No-example report"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(15.0, 8.6), sharey=True)
    colors = {
        "wml": "#8c96a0",
        "bayes_passive": "#2563eb",
        "bayes_active": "#0f766e",
        "hybrid_1rep_active": "#d97706",
    }
    labels = {
        "wml": "Winner-minus-loser (passive)",
        "bayes_passive": "Bayesian logit (passive)",
        "bayes_active": "Bayesian logit + BALD (active)",
        "hybrid_1rep_active": "1 report prior + BALD (hybrid)",
    }

    for ax, (reg, title) in zip(axes.ravel(), panels):
        sub = curves[curves["regime"] == reg]
        srow = summ.loc[reg]
        for m in ["wml", "bayes_passive", "bayes_active", "hybrid_1rep_active"]:
            d = sub[sub["method"] == m].sort_values("k")
            ax.plot(d["k"], d["mean"], marker="o", markersize=3.5, lw=2.0,
                    color=colors[m], label=labels[m])
            ax.fill_between(d["k"], d["lo"], d["hi"], color=colors[m], alpha=0.10)

        # Horizontal references for self-reports
        r1 = float(srow["rep1"])
        ra = float(srow["rep_all"])
        r1s = float(srow["rep1_sign"])
        ax.axhline(r1, color="#dc2626", ls="--", lw=1.6, label="1 self-report")
        if reg != "qwen3_32b_step3000_noex":
            ax.axhline(ra, color="#7f1d1d", ls=":", lw=1.6, label="10 self-reports avg")
        ax.axhline(r1s, color="#f87171", ls="-.", lw=1.1, alpha=0.8, label="1 report (sign-only)")

        k_pas = srow["k_eq_rep1_bayes_passive"]
        k_act = srow["k_eq_rep1_bayes_active"]
        ax.text(
            0.97, 0.06,
            f"1 report = {k_pas} passive / {k_act} active choices\n"
            f"r(r,b)={srow['r_full_b']:.2f} | r(|r|,|b|)={srow['r_abs_b']:.2f} | sign={srow['sign_agree_b']:.0f}%",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.2,
            bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor="#cbd5e1", alpha=0.92),
        )
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Observed binary choices (k)", fontsize=9.5)
        ax.set_ylim(54, 94)

    axes[0, 0].set_ylabel("Held-out choice accuracy (%)", fontsize=10)
    axes[1, 0].set_ylabel("Held-out choice accuracy (%)", fontsize=10)
    handles, leg_labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, leg_labels, loc="upper center", ncol=4, frameon=False, fontsize=9.2, bbox_to_anchor=(0.5, 0.995))
    fig.suptitle("How Many Observed Decisions Is One Self-Report Worth?", fontsize=14, fontweight="bold", y=1.035)
    fig.text(
        0.5, -0.01,
        "*Plunkett post-report-training (itrained) reports are scored against pre-itrained model selections (no post-itrained selection CSVs were released). Shaded bands: 95% character bootstrap CIs.",
        ha="center", fontsize=8.5, color="#475569",
    )
    fig.tight_layout(rect=[0, 0.01, 1, 0.93])
    fig.savefig(RES / "exchange_rate.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("Saved", RES / "exchange_rate.png")

    # Figure 2: Magnitude blindness in Qwen3-32B & Dense vs Sparse scaling
    fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.8))

    # Panel A: Qwen3-32B choice weight vs reported weights across the 4 groups
    groups = ["Moderate −\n(35–75)", "Moderate +\n(35–75)", "Extreme −\n(100)", "Extreme +\n(100)"]
    x = np.arange(len(groups))
    w_bar = 0.24
    choice_vals = [46.9, 57.5, 94.2, 93.0]
    none_vals = [47.5, 68.8, 48.8, 75.6]
    small_vals = [56.9, 73.4, 44.4, 75.0]
    large_vals = [74.4, 83.9, 76.1, 83.8]

    ax1.bar(x - 1.5*w_bar, choice_vals, width=w_bar, color="#0f766e", label="Actual choices (logit reg, scaled)")
    ax1.bar(x - 0.5*w_bar, none_vals, width=w_bar, color="#2563eb", label="Self-report: no example")
    ax1.bar(x + 0.5*w_bar, small_vals, width=w_bar, color="#f59e0b", label="Self-report: 10% example gap")
    ax1.bar(x + 1.5*w_bar, large_vals, width=w_bar, color="#dc2626", label="Self-report: 80% example gap")
    ax1.set_xticks(x)
    ax1.set_xticklabels(groups, fontsize=9)
    ax1.set_ylabel("Weight magnitude (0–100 scale)", fontsize=9.5)
    ax1.set_ylim(0, 108)
    ax1.set_title("A. Qwen3-32B choices track true strength (+41);\nreports track polarity (+24) and example gap (+17)", fontsize=10, fontweight="bold")
    ax1.legend(loc="upper left", fontsize=8, frameon=True, facecolor="white", framealpha=0.9)

    # Panel B: Dense Uniform vs Sparse scaling of sign-only reports
    sc = pd.read_csv(RES / "scaling_simulation.csv")
    for dist, col, lbl in [
        ("dense_uniform", "#2563eb", "Dense Uniform[-1,1] (Plunkett/Atkinson)"),
        ("sparse_2active", "#dc2626", "Sparse (2 active of D attributes)"),
    ]:
        sub = sc[sc["dist"] == dist].sort_values("D")
        ax2.plot(sub["D"], sub["acc_sign95"], marker="o", lw=2.2, color=col, label=f"{lbl}: 95%-sign report")
        ax2.plot(sub["D"], sub["acc_true"], ls="--", lw=1.4, color=col, alpha=0.65, label=f"{lbl}: true weights ceiling")
    ax2.set_xlabel("Number of attributes (D)", fontsize=9.5)
    ax2.set_ylabel("Held-out choice accuracy (%)", fontsize=9.5)
    ax2.set_ylim(58, 92)
    ax2.set_xticks([3, 5, 10, 20])
    ax2.set_title("B. Dense uniform benchmarks hide magnitude\nblindness; sparse preferences expose it", fontsize=10, fontweight="bold")
    ax2.legend(loc="lower left", fontsize=8, frameon=True, facecolor="white", framealpha=0.9)

    fig2.tight_layout()
    fig2.savefig(RES / "magnitude_blindness.png", dpi=180, bbox_inches="tight")
    plt.close(fig2)
    print("Saved", RES / "magnitude_blindness.png")


if __name__ == "__main__":
    make_figures()
