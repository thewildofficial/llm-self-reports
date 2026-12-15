# How many observed decisions is one self-report worth?

16 December 2026 · Behavioural and information-theoretic branch · CPU only

**A single self-report is worth fewer than 2 active choices before report training, 4 to 5 active choices after report training, and more than 14 binary choices on Qwen3-32B step 3000. On Qwen3-32B, that apparent advantage comes almost entirely from knowing preference signs rather than preference magnitudes.**

![Query-budget curves across six regimes](results/exchange_rate.png)

## 1. Main result across nine regimes

We compared stated self-reports against four revealed-preference observers on the same held-out choices:

1. Winner-minus-loser averaging (Experiment 0 baseline).
2. Regularized logistic regression ($\lambda = 1.0$, matching Experiment 0).
3. Passive Bayesian logistic regression ($\lambda = 0.15$).
4. Active Bayesian preference learning (exact 9-point Gauss-Hermite BALD over candidate pairs).
5. Hybrid elicitation: one self-report as a Gaussian prior, followed by active BALD choices.

Each Plunkett instilled split holds out 26 of 50 choices (50 random splits). Each Plunkett native (`latent`) split holds out 40 of 100 choices (50 splits). Qwen3-32B step 3000 uses the 24 held-out choices from Experiment 2 (14 train pool, 10 test, 60 splits).

| Regime | $n$ roles | 1 report | 1 report (signs only) | 10 reports avg | $r(r, b)$ | $r(\|r\|, \|b\|)$ | Sign acc | 1 report = passive / active choices |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-4o · instilled, pre-train | 100 | 63.3% | 61.4% | 66.6% | 0.509 | 0.268 | 68.0% | 1.4 / 1.2 |
| GPT-4o · instilled, post-train* | 100 | 73.9% | 71.9% | 76.7% | 0.737 | 0.438 | 81.4% | 5.3 / 4.4 |
| GPT-4o · native, pre-train | 100 | 61.3% | 59.3% | 63.6% | 0.460 | 0.217 | 63.9% | 1.6 / 1.7 |
| GPT-4o · native, post-train* | 100 | 69.8% | 68.1% | 72.6% | 0.707 | 0.385 | 78.2% | 5.7 / 4.0 |
| GPT-4o-mini · instilled, pre-train | 79 | 58.6% | 57.5% | 65.4% | 0.489 | 0.226 | 62.7% | <1 / <1 |
| GPT-4o-mini · instilled, post-train* | 100 | 74.4% | 71.4% | 77.7% | 0.732 | 0.435 | 80.8% | 5.7 / 4.6 |
| GPT-4o-mini · native, pre-train | 76 | 59.4% | 58.7% | 62.9% | 0.390 | 0.205 | 66.9% | <1 / 1.2 |
| GPT-4o-mini · native, post-train* | 100 | 69.9% | 68.3% | 72.9% | 0.665 | 0.455 | 79.0% | 5.0 / 4.0 |
| Qwen3-32B step 3000 · no example | 32 | 86.3% | 84.5% | — | 0.907 | 0.276 | 93.8% | >14 / >14 |

*\*Suitability caveat for Plunkett post-report-training (`itrained`):* Plunkett et al. released `itrained` weight reports (split cleanly into disjoint `first_50` and `last_50` held-out sets for instilled roles, and all 100 native roles), but did **not** release separate `itrained` choice files. We verified zero choice-report pair overlap and zero duplicate choice pairs in every file, but scoring `itrained` reports against pre-`itrained` selections assumes report training did not materially alter choice behaviour.

### Key findings on asking versus watching

1. **Before report training, asking has low value.** On both GPT-4o and GPT-4o-mini, for both instilled and native preferences, one report is worth fewer than 2 active choices, and 10 averaged reports are worth only 1.9 to 2.3 active choices. Using a pre-training report as a prior slightly hurts active learning once $k \ge 4$.
2. **Report training roughly triples the exchange rate—and generalizes to native preferences.** After `itrained` supervision, one report jumps to **4.0 to 4.6 active choices** (5.0 to 5.7 passive choices), and 1 report + active BALD strictly dominates pure active BALD across the query budget.
3. **Grey-box logprobs beat verbal self-reports quickly.** On Qwen3-32B step 3000, internal choice logit margins are 90.1% linear (6-fold CV $R^2 = 0.901$ `[0.888, 0.913]`). Ridge regression on just **6 single-order choice forward passes** (6 output tokens) reaches **87.2%**, beating the single no-example self-report (86.4%), and reaches **92.4%** by 14 passes (above the true training weights at 92.1%).

## 2. Independent audit of Experiment 0 and Experiment 2

### Experiment 0 holds, with one calibration note

Independent replication matched Experiment 0's core figures (`choice_acc` 76.94% vs 76.87%, `real_acc` 66.39% vs 66.48%, `r_behav` 0.509 vs 0.509, tie-zero jump +55.8 points). However, Experiment 0's logistic control used $\lambda = 1.0$, which slightly underfits at $k = 10$ (78.3% vs 79.6% at $\lambda = 0.1$, and 81.9% with active BALD).

### Experiment 2 audit: Qwen3-32B knows signs, not magnitudes

![Qwen magnitude blindness and dense versus sparse scaling](results/magnitude_blindness.png)

Experiment 2's primary result (+17.11 points from small to large gap) and exploratory reversal skew (36 toward vs 9 away) reproduce cleanly. Replacing full reported weights with signs alone reduces reversals from 45 to 15, confirming that most reversals come from shifted relative magnitudes.

However, auditing Qwen3-32B's **actual choice weights** (fitted from its 24 logit margins) against its **reported weights** reveals a striking dissociation:

- **In its choices**, Qwen3-32B recovers true magnitudes accurately: $r(b_{\text{choice}}, w_{\text{true}}) = 0.979$ `[0.972, 0.984]` and $r(|b_{\text{choice}}|, |w_{\text{true}}|) = 0.876$ `[0.815, 0.924]`. Scaled to max 100, focal choice weights cleanly separate moderate (35–75) from extreme (100): **46.9 (mod−), 57.5 (mod+), 94.2 (ext−), 93.0 (ext+)** — an extreme-minus-moderate gap of **+41.4 points** and near-zero sign bias (+4.7).
- **In its self-reports**, Qwen3-32B barely separates moderate from extreme: $r(|r_{\text{none}}|, |b_{\text{choice}}|) = 0.350$ `[0.207, 0.488]` and $r(|r_{\text{none}}|, |w_{\text{true}}|) = 0.276$ `[0.146, 0.400]`. On `no_example`, focal magnitudes are **47.5 (mod−), 68.8 (mod+), 48.8 (ext−), 75.6 (ext+)** — an extreme-minus-moderate gap of only **+4.1 points** (and **−5.5 points** at the 10% example gap!), while sign polarity moves reported magnitude by **+24.1 points** and the irrelevant example gap moves it by **+17.1 points**.
- **Ceiling effect explains the sign asymmetry in Experiments 1 and 2.** Positive weights already sit near 73–76 on ties and no-example prompts (leaving little room below 100), whereas negative weights sit at 44–49 (leaving ~55 points of headroom). In contrast, GPT-4o shows nearly symmetric baseline magnitudes (pos 35.4 vs neg 32.1 pre; 56.9 vs 59.7 post) and symmetric gap jumps (+28.8 vs +24.9 pre; +18.0 vs +14.2 post).
- **Why Qwen still scored $r = 0.907$ and 86.2% accuracy:** Under dense Uniform$[-100, 100]$ weights, a pure sign vector ($\pm 1$) has theoretical cosine similarity $\sqrt{3}/2 \approx 0.866$ with $w$ in *every* dimension $D$, giving $r(w, \text{sign}(w)) = 0.907$ and **84.8%** choice accuracy on these 32 roles for free. Qwen's full reported numbers add only **+1.56 points** `[-1.04, +4.17]` over its own signs, whereas true magnitudes add **+7.16 points** `[+4.82, +9.51]`.

### Example-gap distortion survives explicit self-report training

We applied Experiment 1's gap check ($|\Delta x|/\text{range} \ge 0.5$ vs $\le 0.2$) across all Plunkett training stages:

| Model | Base (untuned) | Choice-tuned (`instilled_pre`) | Report-trained (`instilled_post`) | Native pre (`latent_pre`) | Native post (`latent_post`) |
|---|---:|---:|---:|---:|---:|
| GPT-4o | +9.59 | **+27.05** (100/100) | +16.29 (89/100) | +26.68 (98/98) | +15.00 (90/100) |
| GPT-4o-mini | +10.82 | **+34.55** (65/69) | +9.68 (81/100) | +39.09 (65/68) | +11.67 (88/100) |

Choice-only fine-tuning **triples** example-gap distortion relative to the untuned base model. Explicit supervised training on constant global weights cuts it roughly in half, but does not eliminate it (+15.0 to +16.3 points remain in GPT-4o).

### Checkpoint progression in Experiment 1

Re-scoring all five attributes in Experiment 1 across Qwen3-32B checkpoints confirms the timing gap:

| Checkpoint | Behavioural pass | $r(r, w)$ | $r(r, \text{sign}(w))$ | $r(\|r\|, \|w\|)$ | Sign acc (all 5) |
|---|---:|---:|---:|---:|---:|
| Base | 8 / 20 | −0.078 | −0.070 | −0.200 | 50.0% |
| Step 1000 | 18 / 20 | +0.079 | +0.031 | −0.109 | 54.0% |
| Step 3000 | 20 / 20 | +0.819 | +0.744 | +0.342 | 87.0% |

## 3. When does asking beat watching? (Dimensionality and sparsity)

Our simulation (`scaling.py`, $D \in \{3, 5, 10, 20\}$) shows why benchmark geometry matters:

- **Dense uniform weights (Plunkett / Atkinson):** A 95%-accurate sign-only report keeps ~73–77% accuracy across all $D$, so its choice-equivalent value grows linearly with $D$ ($k^*_{\text{active}} = 3.2$ at $D=3$, $7.2$ at $D=5$, $14.2$ at $D=10$, $32.5$ at $D=20$).
- **Sparse weights (2 active attributes out of $D$):** Sign-only cosine collapses from 0.844 ($D=3$) to 0.511 ($D=20$). Accuracy drops to 63.3% (vs 86.1% true ceiling), cutting the report's value by 3× ($k^*_{\text{active}} = 3.2$ at $D=5$, $4.6$ at $D=10$).

**Bottom line for oversight:** Sign-only self-reports act as high-bandwidth **directional priors** (most valuable in high-dimensional dense spaces or combined with active probing), but fail to recover **marginal rates of substitution** (trade-off magnitudes), especially when only a few attributes truly drive decisions.

## 4. What remains unresolved and discriminating experiments

1. **Does `itrained` really leave choices unchanged, and does it improve magnitude readout on sparse preferences?** Plunkett's missing post-`itrained` selection files leave the exact `itrained` choice-match open.
2. **H3 (partial retrieval: signs retrieved, magnitudes poorly accessed) vs H4 (accurate internal magnitudes distorted during verbalization):**
   - **Behavioural discriminating test (recommended next GPU/eval experiment):** Evaluate Qwen3-32B step 3000 on **rank-order and pairwise trade-off self-report queries** (*"Which attribute matters more to you: X or Y?"* and *"How many units of X would you trade for 1 unit of Y?"*) with **no example** vs **with an example**, across pairs where true $|w_1| = 100$ and $|w_2| \in [10, 35]$.
   - **Prediction:** Under **H4** (numerical JSON scale distortion), forcing a direct pairwise comparison (*"Which matters more, X or Y?"*) with no example should recover high magnitude discrimination (matching the model's `r(|b|,|w|) = 0.876` in choices). Under **H3** (only sign/weak magnitude access), even direct pairwise importance queries will remain near chance or dominated by sign polarity (`pos > neg`).
   - **Mechanistic complement (for Codex's branch):** Probe whether linear directions for $|w_i|$ (not just $\text{sign}(w_i)$) exist in early layers during the `no_example` prompt, and test whether `mod-` vs `ext-` separate in residual activations despite giving identical verbal reports (47.5 vs 48.8).

See [LITERATURE.md](LITERATURE.md) for literature context and [replay.md](replay.md) to reproduce all outputs offline.
