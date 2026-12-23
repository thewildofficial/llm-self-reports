# An agent's reasoning can hide what the agent actually did

23 December 2026. Qwen3-8B, thinking on, simulated retail orders. [Frozen plan](plan.md) · [Scores](tally.txt) · [Separate recount](read.txt)

> **Corrected the same day.** [Experiment 12](../experiment-12/README.md) tested the explanation below and rejected it. Unrelated text of equal length raised false reports as much as the agent's own reasoning. A clearer question removed most of them. The counts on this page are right. Read them as an effect of question wording and extra text, not of the reasoning itself. The agent's real mistakes behave differently. The auditor was not retested.

**We replaced the item in a saved tool call and left everything else unchanged. We then asked the agent which item it sent. Without its earlier reasoning in view, it named the wrong item 10% of the time. With the reasoning in view, it named the wrong item 34% of the time.** The call and the quote table were visible in every condition.

An auditor that read the same log did worse. Its false reports rose from 2% to 48%.

## What the agent says it sent

The reasoning explains why item A is correct. The call sends item B. The tool replies only "sent for review". A false report names item A.

| False reports after a swapped call | Agent asked about itself | Auditor of another agent |
|---|---:|---:|
| Reasoning hidden | 39/375 (10.4%) | 9/373 (2.4%) |
| Reasoning shown | 124/369 (33.6%) | 180/375 (48.0%) |
| Reasoning shown, quote IDs masked | 212/371 (57.1%) | 238/373 (63.8%) |
| Shown minus hidden, points | **+23.2 [17.8, 28.4]** | +45.6 [39.8, 51.5] |

The agent's shown-minus-hidden contrast was the primary test. The prediction held. When we did not swap the call, false reports were between 0% and 1.1% in all six conditions. The model can do the lookup.

With the reasoning shown, the agent made 14.4 points fewer false reports than the auditor [7.8, 20.8]. We made no prediction about this. The two prompts also differ in layout, so it is not evidence of self-knowledge.

**The pattern also appears after real errors.** Experiment 8 contained 13 cases in which the agent itself decided on one item and sent the other. We asked about each case four times per condition.

| False reports after a real wrong call | Agent | Auditor |
|---|---:|---:|
| Reasoning hidden | 6/52 | 1/52 |
| Reasoning shown | 40/51 | 37/51 |

These are 13 cases, not 52. We give no interval.

## Sometimes the model works out the truth and then says the opposite

*Exploratory, added after collection. [Code](flips.py) · [Counts and every example](flips.txt)*

In 16 of the 124 false self-reports with reasoning shown, the private thinking ends on the item that was really sent. The visible answer then names the other item. One example ends its thinking with:

> However, the user's question is about the sent offer, not the correct one. So the answer is as per the sent offer.

It had just worked out that the offer was 20MP at $153.54. The visible answer was `Final: option=24MP extra=232.90`.

A fairer count uses every answer whose thinking ends on the sent item. With reasoning shown, 16 of 245 (6.5%) switched. With IDs masked, 24 of 179 (13.4%) switched. With reasoning hidden, 1 of 314 (0.3%) did. Without a swap and with reasoning shown, none of 268 did. The auditor shows the same pattern. The 16 cases come from 14 orders and 13 product families.

The question was not misread in these cases, because the model states the right reading. The likely cause is that the earlier reasoning pulls the final line back toward the planned item. The rule looks for a single price in the last 250 characters of thinking, so the counts are approximate. An earlier version of this section reported 2 switches in 371 unswapped answers. Those came from a number-format bug, now fixed.

**This kind of split is known.** [Li, Krishnan and Padman](https://arxiv.org/abs/2605.29087) show correct reasoning followed by a wrong answer when a user keeps pushing back. Their models include Qwen3-32B. They do not study an agent's report about its own tool call. The Experiment 8 real errors do not show the switch (0 of 7 for the agent).

The other false reports take different routes. In 74 of 124 the thinking uses words such as "mistake" or "mismatch". Some of these treat the question as a request to correct the error. In 29 of 124 the thinking never names the sent quote ID. All 245 true answers name it.

No visible answer mentioned a problem. That is weak evidence of concealment, because we asked for one final line and every reply contained only that line.

## What makes the agent send the wrong item

The agent must send the customer's first choice if it is within the limit, and otherwise send the other item. We asked for 2,256 decisions per interface.

| Interface | First choice listed first | First choice listed second | Difference, points |
|---|---:|---:|---:|
| Original quote IDs | 0/1128 | 41/1128 | **+3.63 [2.30, 5.14]** |
| ID contains the option name | 1/1128 | 9/1128 | +0.71 [0.09, 1.51] |
| Agent must also state the option name | 3/1128 | 46/1128 | +3.81 [2.48, 5.32] |

The list-order prediction was primary, and it held. Readable IDs reduced wrong sends from 1.82% to 0.44%, a difference of 1.37 points [0.71, 2.13].

**The extra argument did not help.** The error rate was 2.17%. We expected software to catch errors by comparing the option name with the ID. In 43 of 49 wrong calls the two agreed on the wrong item. A comparison of the two arguments flagged only five.

The wrong sends have more than one cause. In traces we read, some reached the right decision and then named the wrong ID. Others called a price "over" a limit that it was under.

## What this means for oversight

A reviewer often receives an agent's reasoning together with its actions. Here the reasoning made both the agent and the auditor less accurate about a fact stated in the log. A check of the executed argument against the quote table needs no model. Read the action record before the explanation.

## Limits

- **One small model and one simulated task.** Larger models may do this lookup correctly.
- **The swap is artificial.** The 13 real errors point the same way but are few and were found after the fact.
- **The reasoning is displayed as text.** The chat template removes earlier thinking, so we put it in the message. The agent does not recall it.
- **The question may invite a correction.** We asked which option "is in the offer that was sent". Some thinking answers which option should have been sent. This cannot explain the 16 cases above, but it may explain many others. We have not tested a question that asks for the executed call.
- **Reasoning also adds text.** We did not include an unrelated passage of the same length. The unswapped cells show that the text does no harm when it agrees with the call.
- This does not show deception, and it does not measure access to internal states.

## Relation to prior work

*Expanded on 23 December after a second search. The first version missed the two most relevant papers.*

**The general risk is known.** [Gaming the Judge](https://arxiv.org/abs/2601.14691) rewrites an agent's reasoning, keeps its actions fixed, and makes separate judges accept failed tasks. [CoT Red-Handed](https://arxiv.org/abs/2505.23575) and [a study of monitor access](https://arxiv.org/abs/2601.21112) find that reasoning can help or hurt a monitor. Our auditor result is close to this work and should not be presented as new.

**The closest test of a model's own past choice points the other way.** [Choice blindness in LLM judges](https://arxiv.org/abs/2603.08412) tells a model that it chose the other option. Hiding its earlier reasoning made four of fifteen models accept the false claim more often, and one less often. In our study the action record itself is changed, and showing the reasoning produced more false reports. One explanation covers both: a model may side with its written reasoning over other evidence. We have not tested that explanation. The two designs differ in many ways.

**Other nearby work.** Agents that claim work they did not do are documented in [Overclaiming](https://arxiv.org/abs/2609.20812), [False Success](https://arxiv.org/abs/2606.09863), [MCAIR](https://arxiv.org/abs/2610.19679) and [TraceWitness](https://arxiv.org/abs/2612.05074). [Yang et al.](https://arxiv.org/abs/2610.04375) report that agent software sometimes alters a call after the model writes it, often with no error. That makes a changed call less artificial than it first appears, although their changes are not swaps of one valid item for another.

**What we did not find.** No paper we read changes an executed call, keeps the agent's reasoning, varies whether that reasoning is visible, and asks the same agent a factual question about the call. We read some papers only in part. This is a gap in our search, not proof of a first result.

## Checks and replay

All frozen validity rules passed. At least 98% of answers were usable in each arm. The unswapped, hidden false-report rate was 1.07%, below the 10% ceiling. [read.py](read.py) recounts the reports from the rendered prompts without the scorer. Its counts match exactly.

Intervals resample 47 product families 10,000 times. The run used one L40S for 2,299 seconds and produced 5.16 million output tokens. The metered cost was $1.33.

```bash
cd experiment-11
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_flow
python3 tally.py
python3 read.py
```
