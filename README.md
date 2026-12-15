# What do language models know about their own choices?

Can a model describe the preferences that guide its decisions? We test what its reports reveal beyond what an observer can infer by watching it choose.

## Current result · 16 December 2026

**The trained adapter could switch off before the answer.** With no example choices, Qwen3-32B scored 90.5% on learned preference direction when the adapter ran only while reading the prompt. It scored 50.8% when the adapter ran only during the answer and 91.0% when it ran throughout. The base model could attend to cached prompt states. The result leaves open what those states represent.

[Read Experiment 3](experiment-3/README.md) · [Frozen plan](experiment-3/plan.md) · [Replay](experiment-3/replay.md)

## Effect of example differences

**Changing one example changed how strongly the model said it valued an attribute.** Across 32 fresh roles, increasing the displayed gap raised reported strength by 17.1 points on a 100-point scale. We explicitly asked about the same fixed range. Reports predicted independent choices with 85.25% agreement in both conditions. An exploratory check found a pattern in which forecasts changed.

[Read Experiment 2](experiment-2/README.md) · [Frozen plan](experiment-2/plan.md) · [Replay the analysis](experiment-2/replay.md)

## First pilot on report wording

**Qwen3-32B sometimes reported the opposite of a preference it used consistently.** At step 3000, asking about general preferences raised the direction score from 81.25% to 91.25% when the attribute was tied. With unequal values the score stayed at 93.75%. One character accounts for half the estimated interaction. Its uncertainty interval includes zero.

[Read Experiment 1](experiment-1/README.md) · [Frozen plan](experiment-1/plan.md) · [Replay the analysis](experiment-1/replay.md)

## Earlier evidence

**Ten observed choices predicted new choices better than ten self-reports.** In 100 fictional roles from the Plunkett et al. release, a simple rule predicted 76.9% of held-out GPT-4o decisions. Averaging the model's own preference reports predicted 66.5%.

The reports still carried information after we removed the exact pattern that rule produces. The aggregate score alone cannot identify how a model generates its explanation.

[Read Experiment 0](experiment-0/README.md) · [Inspect the controls](experiment-0/methods.md) · [See the results](experiment-0/results/)

## Why we started here

A supervisor may rely on a model's explanation before delegating a task. The earlier Candor pilots tested forecasts, behaviour under pressure and selective disclosure. Several tests were sensitive to answer order or the model's initial confidence. Controlled preferences let us separate the rule used in training, the model's actual choices and its account of those choices.

| Record | Scope |
|---|---|
| [Study archive](archive/README.md) | Five earlier study designs, their checks and their limits |
| [Earlier delegation question](QUESTION.md) | Why useful supervision and model-specific information are separate questions |
| [Review allocation](review/README.md) | Reanalysis of 224 saved questions |

The archive retains the original study names. To replay its checks with Python 3.12, install the root requirements and run `python check.py`. Experiment 0 has [separate instructions](experiment-0/README.md#reproduce).
