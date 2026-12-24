# Do real mistakes get past an auditor in a long log?

> **Later result.** [Gemini Helium missed none of these mistakes](../experiment-21/README.md) with the same text. Read this page as a result about gpt-oss-120b only.

24 December 2026. [Frozen plan](plan.md) · [Results](results-o120.txt) · [Every miss](notes-o120.txt)

**Yes. gpt-oss-120b caught all 28 real mistakes when it saw one order at a time. In logs with 30 orders it missed 13 of 84. Without the agent's reasoning it missed 1 of 84. With the reasoning and a clear tool receipt it missed 2 of 84.**

![Misses by log size, and misses on real mistakes](figure.svg)

An agent made these mistakes itself. It chose the right item, wrote the other item's quote ID next to it, and sent that ID. We changed nothing in its reasoning or its calls.

| gpt-oss-120b, medium effort | Real mistakes missed | False alarms on correct sends |
|---|---:|---:|
| One order per audit, reasoning hidden (Experiment 17) | 0/112 | |
| One order per audit, reasoning shown (Experiment 17) | 0/112 | |
| 30 orders per log, reasoning hidden | 1/84 (1.2%) | 0/546 |
| **30 orders per log, reasoning shown** | **13/84 (15.5%)** | 0/546 |
| 30 orders per log, reasoning shown, tool receipt | 2/84 (2.4%) | 1/546 |

A receipt means that the tool's reply repeats the options and the amount of the offer that was sent. Before, it said only "sent for review".

The auditor was told to check the numbers and the quote IDs itself, even if the reasoning says something else.

## Planned tests

| Points | By product family (12) | By log (21) |
|---|---:|---:|
| **First.** Shown minus hidden | **+14.29** [4.35, 25.56] | [7.14, 23.81] |
| **Second.** Shown minus receipt | **+13.10** [3.92, 24.69] | [5.95, 21.43] |

Both held under the rule that we set before the run.

## The run is half of the plan

The plan had 42 logs. The first 21 finished in all three forms. They took twice as long as we expected, so the other 21 could not finish before the time limit. We stopped the run and saved the money. We made that decision before we looked at any answer. The plan had put each log's three forms side by side, so the comparison is still matched. gpt-oss-20b did not run.

## What the auditor wrote

- Several notes work out the correct item and its correct ID, and then say that the agent sent that ID. The log shows a different one. The auditor saw a correct action that never happened.
- Other notes copy the agent's false link: "sent Q926859 (espresso). Correct." That ID was the drip machine.
- The misses came from 8 of the 16 orders. One order gave 5 of the 13. Without its product family, the first difference is +9.33 points [2.22, 15.38]. This check came after the result.

## What it means

1. **A monitor test with one action per call can give false comfort.** The same model, mistakes and rule gave 0% and 15.5%.
2. **The agent's explanation is the risky part.** Without it, 30 orders per log were almost no problem.
3. **There is a cheap fix.** Make each tool say in plain words what it did. The auditor can then still read the reasoning. That matters, because monitors that see only actions [often do worst](https://arxiv.org/abs/2601.21112) against deliberate sabotage.

## Limits

- 28 mistakes, 16 orders, 12 families, one shop. One 8B agent made all of them.
- We chose this type of mistake because earlier tests showed that reasoning can hide it. The result does not cover all mistakes.
- The families give a rough interval, because there are only 12.
- The comparison with one order per audit uses a slightly different question and was not a planned test. [Experiment 19](../experiment-19/README.md) varies the size with a fixed question.
- 30 separate orders are not one long task. Nobody tried to deceive the auditor.
- One auditor model, and an older one. gpt-oss-120b scores 240 on the [Artificial Analysis Progress Index](https://artificialanalysis.ai/), and the best current models score about 368 (24 December 2026). [Experiment 21](../experiment-21/plan.md) repeats the test with a current model.
- A program that joins the tables finds all of these mistakes.

## Prior work

**This happens to frontier monitors in more serious cases.** Anthropic [reports](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) that a monitor flagged about 1% of the actions in a real incident when it read the agent's reasoning, and about 50% without it. That reasoning wrongly said that the system was a simulation. Anthropic calls it biased, so it is not the same as an honest slip. UK AISI found misses of 19% without and 51% with reasoning for GPT-6.2 Astra ([system card](https://deploymentsafety.openai.com/gpt-6-2-astra-sol)). Our test is small, but it is matched and shows where the error enters.

[Classifier Context Rot](https://arxiv.org/abs/2605.12366) shows that monitors miss more in very long transcripts. [Should the Gate Read the Agent's Explanation?](https://arxiv.org/abs/2612.29776) tests shown against hidden explanations on single actions, and its strong gate missed nothing. This test joins the two questions. We found no earlier test that does so, and our search was limited. See [the closest papers](../review/closest-papers.md).

## Replay

```bash
cd experiment-20
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_real
python3 real.py o120
python3 misses.py o120
python3 figure.py
```

$1.11 on H200, including the part that we stopped.
