# Literature review: Asking versus watching

This review covers two research areas that rarely use the same metrics: LLM self-interpretability and revealed-preference elicitation.

## 1. Self-interpretability and introspection

- **Plunkett et al. (2025)** (*Self-Interpretability*, arXiv:2505.17120) fine-tuned GPT-4o and GPT-4o-mini on 100 multi-attribute preference roles. Before report training, averaged reports correlated with behavioural regression weights at $r \approx 0.54$. Explicit report training raised held-out correlation and generalized to native preferences (up to $r \approx 0.71$). The paper measures report quality against behavioural estimates, not against an observer given the same query budget.
- **Atkinson, Plunkett, and Bau (2026)** (*Identifying Introspection from the Inside*, COLM, arXiv:2610.07186) trained Qwen3-32B LoRA adapters (`deft-raptor`) on 100 synthetic roles. Report correlation rose across training without report supervision, alongside earlier-layer preference representations and higher attribution overlap between decisions and reports. The primary metric is Pearson $r$ against linear weights drawn from bounded uniform intervals.
- **Binder et al. (2024)** (*Looking Inward*, arXiv:2410.13787), **Betley et al. (2025)** (*Tell Me About Yourself*), and **Lindsey et al. / Anthropic (2025)** (*Emergent Introspective Awareness*) test whether models can predict their own behaviour or detect internal states. **Blandfort and Pawar (2026)** (arXiv:2609.09899) warn that accurate self-reports can reflect generic assistant priors rather than model-specific access.

## 2. Revealed preferences and active elicitation

- **Mazeika et al. (2025)** (*Utility Engineering*) and **Wang et al. (2026)** (*AI Revealed Preferences*, arXiv:2608.26178) infer emergent preferences directly from forced choices (tedium aversion, leisure-seeking, covert sycophancy). Coherence scales with model capability.
- **Yamin et al. (2026)** (*Can Revealed Preferences Clarify LLM Alignment and Steering?*, arXiv:2605.08556) recover implicit cost functions with discrete-choice models and find systematic gaps between stated and revealed objectives. **Alignment Revisited (2025)** (arXiv:2506.00751) and **Xu et al. (2025)** (ICML, arXiv:2502.14074) show that prompt framing and menu changes break stated-revealed consistency and transitivity.
- **Bayesian active preference learning**: **Houlsby et al. (2011)** (BALD) and recent LLM preference learners such as **BAL-PM (NeurIPS)** and **Active DPO (ICML)** show that selecting high-information pairwise comparisons cuts the number of required choice labels by 33% to 68% relative to passive sampling.

## 3. Two gaps this branch addresses

1. **No equal-budget comparison against strong observers.** Prior self-interpretability work scores reports against chance ($r = 0$). An auditor cares about marginal value over passive and active revealed-preference probing at the same query budget.
2. **Dense uniform weights mask magnitude blindness.** When attribute weights are drawn uniformly from $[-100, 100]$, a vector containing only the signs ($\pm 1$) already has expected cosine similarity $\sqrt{3}/2 \approx 0.866$ with the true weights (and $r \approx 0.907$ on the `deft-raptor` sample). High Pearson $r$ and high binary accuracy can therefore occur even when reported magnitudes carry little information.
