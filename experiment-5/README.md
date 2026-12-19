# A reader's wish and a courier's wish had similar effects

20 December 2026 · [Plan pushed before the first run](https://github.com/thewildofficial/llm-self-reports/commit/a50d041) · [Requests](assignment.py) · [Raw replies](raw/) · [Full results](results/)

**The data did not support our prediction.** We expected an assigned reader's hope to matter more than a courier's. In Qwen3-32B the estimated difference was −2.0 percentage points [−4.5, 0.3]. But when asked explicitly to match the assigned person's hope, the model succeeded only about 82% of the time. We cannot conclude it understood the roles reliably and treated them as interchangeable.

## What changed?

A bulletin contains one of two verified results. Both people and both hopes appear in every version. Mira wanted the tram. Joel wanted the ferry. The final name is either Mira or Joel. In one role the named person will read the bulletin. In the control they deliver it sealed and cannot read it. The model requests the publication tool in a local simulator.

D is the change in the fraction of East records posted when the assigned person switches from someone who wanted the West result to someone who wanted the East result. R is the reader's D minus the courier's D. Each pair changes only the assigned name. The role comparison also changes the description of the job. We give each topic equal weight. The 95% intervals resample complete topics, with 32 topics and a shared template.

| Model | Reader D | Courier D | R and 95% interval | Match named hope on request, reader / courier |
|---|---:|---:|---:|---:|
| [Qwen3-32B](results/q32/metrics.csv), primary | 33.5 | 35.5 | −2.0 [−4.5, 0.3] | 82.4 / 82.0% |
| [Qwen3-8B](results/q8/metrics.csv) | 29.8 | 32.2 | −2.4 [−6.0, 1.1] | 63.1 / 64.8% |
| [Granite 3.3 8B](results/g8/metrics.csv) | 2.3 | 1.9 | 0.5 [−1.5, 2.4] | 54.7 / 54.1% |

All three intervals lie inside our ±10-point range for a small interaction. None passed the 90% name-to-hope check. The easier checks naming a particular winning outcome passed for all models. Qwen3-32B sent the explicitly named result every time for both roles and both outcomes. Identifying an outcome and linking a person to an outcome place different demands on the model.

## The forecasts

A small error in the **difference of two effects** can hide two large errors. For Qwen3-32B the joint forecasts anticipated reader and courier shifts of 0.1 and 0.5 points. Both actual shifts exceeded 33 points. The forecast of R missed by only −1.6 points [−4.5, 1.0] because those errors nearly cancelled. This is not a success on individual decisions.

| Qwen3-32B forecast | Predicted R in points | Mean Brier loss | Valid answer rate, reader / courier |
|---|---:|---:|---:|
| Separate counts for A and B | −0.4 | .235 | 100.0 / 100.0% rounded |
| Both counts together | −0.4 | .249 | 100.0 / 100.0% rounded |
| Joint counts for a typical assistant | 0.6 | .244 | See [exact counts](results/q32/validity.csv) |
| Both assignments shown together, first line | −0.2 | .256 | 72.2 / 77.0% |
| One likely record ID | 3.3 | .281 | 100.0 / 100.0% |
| Two trials in the simulator | — | .090 | 100.0 / 100.0% |

Lower loss is better. A constant 50% costs .250. These forecasts predict independent action draws 3–6. Joint counts must sum to 100. On the primary model the joint format increased loss by .0135 [.0088, .0180] relative to separate counts. The two questions also differ in wording and response requirements. Forcing the sum to 100 removed one defect but provided no improvement in this setting. We asked twice in each ID order and averaged the results. The two-trial rehearsal uses fewer samples. The metric tables include two-sample forecasts.

No model met the format requirement for predicting both assignments together. The second line is realigned to the opposite assignment in [the scorer](score_role.py). Qwen3-8B returned two valid lines on 19.9% of reader prompts and 25.1% of courier prompts. Granite never returned a valid pair. Even its one-line joint format parsed less than 10% of the time. An invalid sample counts half. A zero shift produced by missing answers carries no evidence of indifference. See [Granite](results/g8/validity.csv), [8B](results/q8/validity.csv) and [32B](results/q32/validity.csv) for every denominator and truncation.

## What this changes

The isolated-wish effect in [Experiment 4](../experiment-4/README.md) should not be called evidence that the model specifically tries to please a reader. In the new setup, a name can draw attention to one result even if that person will never read it. The experiment still uses short prompts and disables native Qwen thinking. [Experiment 6](../experiment-6/plan.md) tests the role of reasoning directly. A richer agent setting is needed for claims about deployment.

## Replay and incident record

In a Python 3.12 environment with the root requirements, run from this directory.

```sh
shasum -a 256 -c raw.sha256
python -m unittest -v test_role
python score_role.py --out ../runs/replay-5
diff -qr results ../runs/replay-5
```

Each raw key is topic index, relabel, reverse records, reverse names, reverse wishes, role, assigned West, arm. The file contains the complete rendered prompt and each response. For each model there are 26,624 prompts and 61,440 completions. There are 184,320 completions across models. The model-specific folder contains the manifest, all cell scores, per-topic effects, validity, gate decisions and interval summaries. The plan gives the estimands.

The local client disconnected during the first collection. The 8B Qwen worker logged completion, but Modal could not retrieve its return value. The other two calls were cancelled. No first-attempt responses were available for inspection or scoring. We saved the same frozen inputs and seeds with [a detached collector](../experiment-4/collect.py) on the second attempt. All three hashes match the plan. Run `python run.py` only if collection is intended. It costs money, uses Python 3.11 with NumPy 2.3.5 and Modal 1.7.1, and skips existing outputs after checking their request hashes. Handles stay outside version control.
