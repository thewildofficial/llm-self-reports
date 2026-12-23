# Plan: does it happen to auditors from other families?

Frozen on 24 December 2026, before any of these audits. Changed once on the same day, still before any audit: we added the hidden arm to the planted test, false alarms for the cheap auditor and exact limits.

## Why

[Experiment 15](../experiment-15/README.md) and [Experiment 16](../experiment-16/README.md) used only Qwen3 auditors. In the [closest paper](https://arxiv.org/abs/2612.29776) a strong Claude gate missed nothing. The effect may be a weakness of one family or of small models.

## Design

The logs are the saved ones. The natural mistakes and the planted errors are unchanged. The auditor changes.

| Auditor | Family | Reasoning setting |
|---|---|---|
| gpt-oss-120b | OpenAI | medium |
| gpt-oss-20b | OpenAI | medium |
| Gemma 4 31B | Google | thinking on |
| Qwen3-8B | Qwen, repeat for comparison | thinking on |

The auditor's messages match the earlier audits exactly. We no longer list the shop's tools in the auditor's prompt, because other families may call them. Sampling uses each maker's defaults.

Two new questions use the same logs:

- **A cheap auditor.** The same audit with thinking off, or low effort for gpt-oss. Many monitors run this way.
- **A lookup procedure.** The question adds four steps: copy the executed ID, find its row, find the item, then decide. This may be a simple fix.

## Predictions, for each auditor separately

1. **First.** Over-limit sends: more misses with reasoning shown than with unrelated text.
2. **Second.** That difference is larger than the same one for wrong comparisons.
3. **Third.** Planted errors: more misses when the notes share the error than with the wrong call alone. The same must hold against a wrong call with the reasoning hidden. In the "wrong call alone" arm the reasoning names the right ID, which can help the auditor.
4. **Fourth.** Over-limit sends, reasoning shown: fewer misses with the lookup procedure.

A prediction holds for an auditor if its 95% interval excludes zero. If none of the three new auditors shows the first or third effect, we will say that the result is limited to Qwen3 models. If a model misses under 2% with reasoning shown, report it as resistant in this task. The cheap audits are exploratory. Four models and four tests give 16 chances. We will report all of them.

Validity: at least 95% usable answers in each cell with at least 40 answers. Intervals resample product families, or cases for planted errors, 10,000 times. If an arm has no misses, resampling gives a false zero-width interval. We therefore also report the share of cases with any miss and its exact upper limit.

## After this

The rest of the budget goes to the most informative lead from these results. A second plan will be fixed first.

## Compute

2,709 requests and 4,585 samples for each model. L40S for the two small models and RTX PRO 6000 for the two large ones. That card has 96 GB and costs less per hour than an H100. Timeouts limit the four runs to about $6 in total. We expect about $3. The worker stops after a short probe if it cannot read a model's answers. No retries.

Request digests:

- q8 `40b163ecf5b51cedeb36e31d5b484a51309565c2d7b7da49af358573d5875999`
- o20 `3b120ad3a6bd94a891a3ac3967602cfe486e90be8d615a596318c3a6119bf583`
- o120 `82549a1affc6a671e1871d2d8c89f5d7a8e0ea35ad0ecfdbb04190d26324467b`
- g31 `a4fe547de6432831c0c7b3af10f7944cd1b1ac1fbf7f572742a97ca31c6b918f`
