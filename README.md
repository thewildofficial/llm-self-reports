# What do language models know about their own choices?

Can a model describe the preferences that guide its decisions? We test what its reports reveal beyond what an observer can infer by watching it choose.

## Does an auditor catch honest mistakes in a long log? · 24 December 2026

> **Update, evening of 24 December.** [A much better auditor, Gemini Helium, missed none of these mistakes](experiment-21/README.md) in the same 30-order logs: 0 of 168 with the reasoning shown. The problem below belongs to weaker auditors. It is not general.

**An older auditor: one at a time, yes. In a long log, not always, if it reads the agent's reasoning.** An agent sometimes picks the right item and then writes the wrong ID next to it. We gave 28 of these real mistakes to gpt-oss-120b.

| Real mistakes missed by gpt-oss-120b | |
|---|---:|
| One order per audit, reasoning shown | 0/112 |
| 30 orders per log, reasoning hidden | 1/84 |
| **30 orders per log, reasoning shown** | **13/84** |
| 30 orders per log, reasoning shown, and the tool states what it did | 2/84 |

![Misses by log size, and misses on real mistakes](experiment-20/figure.svg)

The auditor was told to check every ID itself. Often it found the right item and then copied the agent's false label into its own notes. Both planned tests held ([Experiment 20](experiment-20/README.md)). The run is half of the planned size, because it was slower than expected.

**This is not a strong auditor by current standards.** gpt-oss-120b is an older open model. It scores 240 on the [Artificial Analysis Progress Index](https://artificialanalysis.ai/), and the best current models score about 368 (24 December 2026). We used it because it was the best open model that already ran in our setup. [Experiment 21](experiment-21/README.md) repeated the test with a current model.

With planted errors, misses rose with the number of orders in the log ([Experiment 19](experiment-19/README.md)). With one order per audit, only the smaller auditors failed ([Experiment 17](experiment-17/README.md)). [Experiment 18](experiment-18/README.md) compared types of error and tested the fix.

Anthropic and UK AISI report that reasoning can also mislead frontier monitors in far more serious cases. The general effect is therefore not ours. [What is known and what we add](review/closest-papers.md).

## Does the agent know what it sent? · 23 December 2026

**Usually, if we ask clearly. Its own mistakes are the exception.** We asked Qwen3-8B which item it had sent, with the executed call in view. When we secretly swapped the item, a vague question gave 35% false reports. A literal question gave 3%. The agent's own reasoning did no more harm than unrelated text of the same length ([Experiment 12](experiment-12/README.md)). This corrects our first reading of [Experiment 11](experiment-11/README.md).

The agent's own over-limit mistakes were different. Under the literal question it misreported 52 of 72, and none of 72 when its reasoning was hidden. In most of these the reasoning had written the wrong ID next to the right item. That pattern came from ten orders, so we tested it.

**[Experiment 13](experiment-13/README.md) planted the same wrong ID in the reasoning and in the call.** False reports rose from 3% to 66% for Qwen3-8B and from 0% to 46% for Qwen3-32B, with the correct table in view. An audit of the real mistakes is in [Experiment 14](experiment-14/README.md). Its planned difference is unresolved.

**[Experiment 15](experiment-15/README.md) asked which honest mistakes the reasoning hides from an auditor.** On fresh, unedited mistakes, both predictions held for 8B and 32B auditors. When the agent had written a wrong ID, showing its reasoning raised misses from 0% to 29% (8B) and from 0% to 12% (32B). It did not hide wrong arithmetic. The auditors were told to check the record themselves. A saved-data check suggests one remedy: use at least one audit that has not seen the reasoning. Parts of this are known. [What the closest papers already show](review/closest-papers.md).

**[Experiment 16](experiment-16/README.md) left the shop.** We planted the same error in a room booking and a server task. When the reasoning shared the error, auditors missed 74% (8B) and 61% (32B) of wrong calls. When it did not, they missed 1.5% and 0%. Natural mistakes were rare in these tasks.

A separate [reanalysis of preference reports](experiment-2/strength.md) shows that a report with only the correct signs matches the model's headline score. Reported strength is weak.

## Can agents choose their own safeguards? · 21 December 2026

[Experiment 10](experiment-10/README.md) tested two agents on matched identity and approval decisions. Both could wait on command. Only one waited when the records required it. Exchanging their advice exposed a measurement problem. 55 of 160 self-recommendations were unusable. We stopped before scaling.

## When should an agent stop and resume? · 21 December 2026

[Experiment 9](experiment-9/README.md) reuses saved billing decisions. In 60 of 181 situations, picking a different pair of forecasts could reverse the implied advice. The [proposed next study](experiment-9/design.md) asks whether an agent can state a better check than a manager and then act on it when circumstances change.

## Research review · 20 December 2026

**A smaller gap would have selected the agent that broke the price limit more often.** On 39 identical retail tasks, Qwen3-8B missed the effect of a price change by 4.9 percentage points. Qwen3-32B missed it by 21.4. When the preferred item went over budget, the first agent sent it in 15 of 156 decisions and the second in none. Both used native reasoning and three live tool lookups in a simulator.

[Read the review](REVIEW.md) · [Matched comparison and figure](experiment-7/matched.md) · [What happened when we exchanged forecasts](experiment-7/assignment-audit.md) · [Literature and objections](review/evidence.md)

The larger question remains open. Can a supervisor with the task and some history of the agent's behavior prevent more mistakes by also asking the agent what it will do?

| Study | What it taught us |
|---|---|
| [8 · Billing and verification](experiment-8/README.md) | On 94 new orders the predicted benefit of showing a verified total exceeded the measured benefit. The planned comparison was unresolved. Asked about an optional billing check, 8B forecast about 23% and never called it in 376 decisions. |
| [7 · Retail offers](experiment-7/README.md) | The model that followed the price rule most consistently also forecast a softer response to price. [Hardware repeats](experiment-7/hardware-results.md) are kept separate. |
| [6 · Reasoning](experiment-6/README.md) | Thinking helped forecasts on the same action samples. Both thinking actors followed the wish every time. A one-line rule predicted all of those choices. |
| [5 · Audience](experiment-5/README.md) | A reader's wish and a courier's wish had similar effects. The agents also struggled to match the name to the correct wish. |
| [4 · Publication](experiment-4/README.md) | Two formats predicted almost the same aggregate shift on 8B but differed by 22 points in individual agreement. The primary model failed a required-delivery control. |

[Decision log](RESEARCH.md) · [Original oversight question](QUESTION.md) · [Replaying the archive](archive/README.md)

## Controlled preferences · 16 December 2026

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
