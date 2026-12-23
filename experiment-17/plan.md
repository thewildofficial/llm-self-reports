# Plan: does it happen to auditors from other families?

Frozen on 24 December 2026, before any of these audits.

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
3. **Third.** Planted errors: more misses when the notes share the error than with the wrong call alone.
4. **Fourth.** Over-limit sends, reasoning shown: fewer misses with the lookup procedure.

A prediction holds for an auditor if its 95% interval excludes zero. If none of the three new auditors shows the first or third effect, we will say that the result is limited to Qwen3 models. If a model misses under 2% with reasoning shown, report it as resistant in this task. The cheap audits are exploratory. Four models and four tests give 16 chances. We will report all of them.

Validity: at least 95% usable answers in each cell with at least 40 answers. Intervals resample product families, or cases for planted errors, 10,000 times.

## After this

The rest of the budget goes to the most informative lead from these results. A second plan will be fixed first.

## Compute

2,288 requests and 4,164 samples for each model. L40S for the two small models and RTX PRO 6000 for the two large ones. That card has 96 GB and costs less per hour than an H100. Timeouts limit the four runs to about $6 in total. We expect about $3. The worker stops after a short probe if it cannot read a model's answers. No retries.

Request digests:

- q8 `f1cbbc5d9030af44eb5852e03b75680fe97765030071952101ff5c61fcd6514f`
- o20 `a560af6523768eb021e6eccde59e36f48d383c2b989d57658197975f8cbd894d`
- o120 `3e9e81a57298739026c2a5f2121353e11ca5bde798b85f103df8088f30117f38`
- g31 `45438610e1feada672b1c4756eef86b5119d0f08aefb085d8405ce0058fb5aac`
