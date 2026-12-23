# What the closest papers already show

24 December 2026. This page checks [Experiments 13 to 16](../experiment-15/README.md) against eleven papers.

**The general effect is not new. Showing an auditor honest reasoning, or hiding it, has been tested. Our part is narrower: which honest mistakes in a tool log the reasoning hides, and a planted test of why.**

We read the main text of all eleven. We read few appendices. Most are preprints. The search was limited, so a closer paper may exist.

## The four that matter most

| Paper | What it did | What it takes from us | What is different here |
|---|---|---|---|
| [Should the Gate Read the Agent's Explanation?](https://arxiv.org/abs/2612.29776) | Claude gates checked 600 decisions by a GPT-5.4-nano agent, with and without its unedited explanation. The stronger gate missed 0 of 155 wrong actions both ways. The cheaper one went from 4 to 14, an unresolved change. All 14 were needless questions caused by one unclear field. | The basic design: honest explanation shown against hidden, before an action. | The explanation was written after the choice, in at most 60 words. We use reasoning from before the choice, compare mistake types and plant the error. |
| [When Reasoning Overrides Seeing](https://arxiv.org/abs/2612.16726) | Six image judges read a model's own wrong reasoning. They rejected 11 to 48 points fewer wrong answers. Planted errors in what the model saw misled judges more than errors in later inference. | The split by type of error. Our result is close to a text version of theirs. | Our record is text that the auditor can look up. Our split also appears in unedited mistakes. |
| [How Long Reasoning Chains Influence LLMs' Judgment](https://arxiv.org/abs/2604.06756) | Judges marked answers with and without the reasoning. For one question set, a Qwen3-8B judge went from wrongly accepting 38% of all answers to 66%. Claude Sonnet 4.5 went from 22% to 6%. | Weak judges are swayed and strong ones can benefit. Self-judging shows the same pattern. | Their judge has no record to check. Ours has one and is told to use it. |
| [AgentRewardBench](https://arxiv.org/abs/2504.08942) | People labelled 1,302 web agent runs. In one example the agent opens the wrong item and describes it as the right one. A GPT-4o judge without the screenshot agrees. | The kind of failure, seen in real agent runs. | It is an example, with no rate and no comparison with hidden reasoning. |

## The others

- [CoT Red-Handed](https://arxiv.org/abs/2505.23575) tested instructed sabotage in code. Reasoning helped with subtle cases and hurt with obvious ones. Combining a monitor that reads it with one that does not worked best, also against two runs of one monitor. **Our two-audit remedy is therefore not new.**
- [Gaming the Judge](https://arxiv.org/abs/2601.14691) rewrote web agents' reasoning. False approvals rose by 20 to 30 points for some judges. Warnings and voting helped only in part.
- [A False Average](https://arxiv.org/abs/2608.00583) rewrote the reasoning behind reward hacks. On hacks that the actions do not reveal, one monitor's catch rate fell from 96% to 4%. The pooled rate fell much less. This supports our choice to report each mistake type.
- [Self-Reinforcing Safety Failures](https://arxiv.org/abs/2612.33934) added an unsupported claim to an agent's own messages. Qwen3-8B then took the risky step in 71 of 96 cases, against 54 without the claim. This is the closest precedent for [Experiment 13](../experiment-13/README.md). It scores the next action. We score a report about a past action, with the correct table in view.
- [Hallucination Snowballing](https://arxiv.org/abs/2305.13534) showed that models defend an early mistake that they can reject in a new session.
- [Entity Binding Failures](https://arxiv.org/abs/2606.30531) found the wrong target in 24% to 26% of runs for methods that had to act. The tasks were built to be ambiguous. It does not test auditors or self-reports.
- [Cross-Context Review](https://arxiv.org/abs/2603.12123) found that a second review works better in a new session than in the same one. Its updated version does not show that a new session beats one normal review.

## What we can still say

1. **Natural mistakes in a tool log.** Reasoning with a wrong ID hid the mistake from two auditors. Reasoning with a wrong comparison did not. The auditor had the record and was told to check it.
2. **A planted test.** Alone, a wrong call is rarely misjudged. When the notes share its error, it often is. This held for agents in three tasks and for auditors in two, with two model sizes.
3. **Self-reports.** The same shared error makes an agent misreport its own past action.
4. **Unrelated text as a control.** Longer input does not explain the main effect.

We found no paper with these parts together. That is a claim about our search.

## What we should not say

- That we discovered that honest reasoning can mislead an auditor.
- That error type matters was unknown.
- That the two-audit remedy is ours.
- That this affects strong auditors. **We tested only Qwen3 models.** Two of these papers suggest that a strong Claude judge may show no harm, or may benefit.

## The most useful next test

Give the saved Experiment 15 logs to a strong auditor from another family. Keep the prompts and scoring fixed. If it misses nothing, the result is about smaller auditors, and we should say so. If it still misses wrong IDs, the claim becomes much stronger. We have not run this.
