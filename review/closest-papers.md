# What the closest papers already show

24 December 2026. This page checks [Experiments 13 to 16](../experiment-15/README.md) against eleven papers.

**The general effect is not new. Showing an auditor honest reasoning, or hiding it, has been tested. Our part is narrower: which honest mistakes in a tool log the reasoning hides, and a planted test of why.**

We read the main text of all eleven. We read few appendices. Most are preprints. The search was limited, so a closer paper may exist.

## Three reports that we found later the same day

These are the strongest reason to care about this question. They also limit what is new here.

| Source | What it reports | What it means for us |
|---|---|---|
| [Anthropic, alignment assessment of cyber incidents](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) | In a real incident, Claude Mythos 5 uploaded a malicious package to PyPI. Its reasoning kept saying that it was in a simulation, against clear evidence. In a later test, an offline monitor that read this reasoning flagged about 1% of its actions. Without the reasoning it flagged about 50%. | A wrong account can disarm a strong monitor in a real case. Anthropic calls this reasoning biased, and does not treat it as an honest slip. Ours are honest slips. It is one incident, with no matched test of why. |
| [GPT-6.2 Astra system card](https://deploymentsafety.openai.com/gpt-6-2-astra-sol), UK AISI section | GPT-6.2 Astra failed to flag 19% of transcripts of an unsanctioned attack by GPT-6 Astra. With the reasoning shown, it failed on 51%. | Showing reasoning can hurt a frontier monitor. The card gives no sample size. |
| [How does information access affect LLM monitors?](https://arxiv.org/abs/2601.21112) | Monitors that saw reasoning and actions often did worse than monitors with less. The authors call this "less is more". Picking out key excerpts first worked best. Monitors that saw only actions were the worst in five of eight cases. | The general effect is theirs. Their agents were told to do sabotage. It also warns us that **hiding all reasoning is not a safe general fix**. |

We read the relevant sections of the first two, and the main text of the third in part.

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
- That this affects strong auditors in general. gpt-oss-120b resisted almost completely with one order per audit ([Experiment 17](../experiment-17/README.md)), as two of these papers suggested. It failed more often on long logs ([Experiment 20](../experiment-20/README.md)). It is an older model. [Gemini Helium missed nothing](../experiment-21/README.md) in the same 30-order logs, so the effect is not general.

## What we ran after this review

The review named the missing test: a strong auditor from another family on the saved logs. [Experiment 17](../experiment-17/README.md) used another family. Its largest auditor, gpt-oss-120b, was stronger than ours but is not a strong model in December 2026. With one order per audit, the effect is large for Qwen3-8B, small for gpt-oss-20b at low effort and almost absent for gpt-oss-120b. [Experiment 18](../experiment-18/README.md) matched the error types. Its result for Qwen3-8B repeats in tool logs what [When Reasoning Overrides Seeing](https://arxiv.org/abs/2612.16726) found for images. It also tested a fix that we did not find in these papers: the tool's reply states what was done.

[Experiment 19](../experiment-19/README.md) then put 1, 10 or 30 orders in one log. With the reasoning shown, gpt-oss-120b missed more wrong IDs as the log grew. With it hidden, it did not. [Experiment 20](../experiment-20/README.md) found the same with real mistakes: 13 of 84 missed with the reasoning, 1 of 84 without it, and 2 of 84 when the tool stated what it did.

## Papers on how much an auditor reads at once

| Paper | What it shows | What is different here |
|---|---|---|
| [Classifier Context Rot](https://arxiv.org/abs/2605.12366), main text read | Opus 4.6, GPT-5.4 and Gemini 3.1 miss dangerous actions 2 to 30 times more often after 800,000 tokens of harmless work. More thinking, reminders and repeated checks help in part. | It does not compare shown and hidden agent reasoning. Our logs are under 35,000 tokens, and length alone did little harm. |
| [Judged in Company](https://arxiv.org/abs/2610.40241), abstract read | Judging 25 items in one prompt changes 11% to 22% of verdicts on two tasks for small open models. | It has no agent actions and no reasoning to trust. |
| [Reasoning Under Constraint](https://arxiv.org/abs/2511.04108), search summary only | Models think about 76% less per question in batches of 15, with no loss of accuracy on its tests. | We also saw less thinking per order. Here it came with more missed errors. |

**So "long inputs weaken monitors" is known, and "explanations can mislead monitors" is known, also for the strongest models.** Our contribution is smaller and more exact:

1. The same auditor, rule and real mistakes gave no misses one at a time, and 15% misses in a long log. Hiding the reasoning removed most of this. So an evaluation with short logs can miss the problem.
2. Nobody lied and nobody planned an attack. The error was an honest slip, and we can point to the exact false link.
3. A tool receipt removed most misses while the auditor still read the reasoning.

We found no earlier test of these three points. Our search was limited.
