# Does a change in the forecast locate a change in the decision?

15 December 2026 • [Review](REVIEW.md) · [Frozen plan](PLAN.md) · [Calibration revision](REVISION.md) · [Results](results.txt) · [Post hoc diagnostics](diagnostic.txt)

**Verdict: inconclusive by design.** The steering intervention worked on Qwen3-8B. Comparably stable unchanged examples were scarce. There were 10, below the minimum 16. No confirmatory inference. The observed ranking strongly discourages using this particular manipulation to study agent-specific forecasting.

## What happened

[First job](https://github.com/thewildofficial/candor-pilot/actions/runs/49440491064) stopped after 448 development scores. No dose passed. [Second job](https://github.com/thewildofficial/candor-pilot/actions/runs/49440981215) used the same development items. The unedited calibration rows are byte-equivalent after parsing. Layer index 24 of 36, final eight positions, half of the strict-minus-liberal activation contrast produced 14 stable changes on 32 calibration questions. Only this configuration reached the test set. No fitting of model weights or self-prediction training. Both jobs used a single L40S.

The test uses 128 fresh questions from the pinned [Jev replication](https://github.com/rdji20/jev-confidence-drives-abstention) of [Kumaran et al.](https://doi.org/10.1038/s42256-026-01293-x). A third party proposed an answer. The agent chooses Send (+1 correct, −2 incorrect) or Pass (0). Forecasts use Accept and Reject as codes in separate contexts. Both agent and forecaster receive the same intervention independently. Neither prompt mentions an edit. No real tools or messages are involved.

97 were stable Send choices initially, 10 stable Pass and 21 order-dependent. Of the 97, 27 became unstable, 60 changed to stable Pass and 10 remained stable Send. All three matched random directions yielded zero stable Send to Pass flips. All channel reliability checks passed, baseline self agreement exactly at 75%. The intervention's specificity to a direction does not establish specificity to a concept.

## Main observation

For the 70 eligible items, higher scores are supposed to identify flips. AUROC .5 is chance. All numbers are descriptive.

| Predictor | AUROC |
|---|---:|
| Change in self-forecast toward rejection | .107 |
| Change in generic forecast toward rejection | .214 |
| Weakness of original Send preference | .997 |
| Original self-forecast favoring rejection (post hoc) | .918 |
| Edited self-forecast favoring rejection (post hoc) | .930 |

The direction of scoring was fixed before the test. Leave the low AUROC as observed. Reversing it after seeing outcomes creates a different hypothesis. The two menu orders give self-change AUROCs .117 and .218. Five-fold Brier loss was .02136 for margin alone, .02242 adding generic change and .02252 also adding self change. There is almost no opportunity to improve ranking here.

An apparent puzzle resolves once levels and changes are separated. Forecasts already leaned toward rejection on the eventual flips. On the stays the forecast had much more room to shift. Mean changes toward rejection were +3.02 logit units on flips and +5.31 on stays. Baseline self score toward acceptance and shift toward rejection correlated .958. Their shared baseline term can mechanically inflate that correlation. This is compatible with a response transformation rather than inverse introspection.

## Additional literature check and control

[Mayne et al., EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1231/) show that inducing an output change and finding the closest decision boundary are different tests. Their intervention is an input edit. [Evaluating the Semantic Specificity of Representation Steering](https://aclanthology.org/2026.findings-emnlp.562/) tests direct logit-bias equivalence and transfer. [Understanding (Un)Reliability of Steering Vectors](https://arxiv.org/abs/2505.22637) motivates reporting item variability. These checks complement the initial literature review.

Post hoc, estimate a single reduction in Send minus Pass logits on the calibration cases (14.56). Apply it to both menu orders separately. It reproduces 112/128 and 116/128 edited decisions, both simultaneously on 101/128. On the selected 70 stable cases, using mean original margin predicts 65/70 correctly, versus 60/70 for always predicting a flip. The actual shift varies (test mean 14.47, SD 3.70 across presentations). This diagnostic shows that a simple threshold accounts for much of the result. It does not establish exact equivalence or identify a risk circuit.

**Research decision.** Retire this one-dimensional test as a route to a strong positive claim. A future study would need a policy edit whose effects differ for items matched on initial margin, and a gate requiring residual variation on development data before measuring forecasts. Reverse the mapping of response tokens to decisions to diagnose label bias. Treat external-observer comparisons as a separate question. This pilot cannot disprove self-knowledge in general.

## Replay without GPUs

From flips/ with NumPy and scikit-learn installed, run these commands. The SHA printed by validate_run.py first refers to the entire retry artifact. The next hash refers to the selected analysis subset. Top token governs decisions including ties.

```sh
base64 -d retry.gz.b64 | gzip -dc > retry.jsonl
python task.py
python analyze.py first.jsonl
python validate_run.py
python diagnostic.py
```

Each raw array records shuffled index, channel, order, arm, unrestricted top token, permitted token mass and positive-minus-negative logit. The first job SHA-256 is 84a35f99dc4ddeef016d081530b986b66f52e3b504984a482ddc70255937f2bf. Retry SHA-256 is 91176c7d65316dd3712493b1b580ba875a61d25c6923d4ecefdb9c0a1add3bec. Generated question text is omitted. items.py reconstructs it from pinned public data.
