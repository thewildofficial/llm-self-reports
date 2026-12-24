# Do current auditors miss the same mistakes?

24 December 2026. [Frozen plan](plan.md) · [Results](results-helium.txt)

**No, not in logs of 30 orders. Gemini Helium caught all 28 real mistakes in every log, with no false alarm, at low effort. gpt-oss-120b had missed 13 of 84 with the same text. So the effect of [Experiment 20](../experiment-20/README.md) is not a general problem of auditors.**

| 30 orders per log, real mistakes missed | gpt-oss-120b, medium effort (Experiment 20) | Gemini Helium, low effort |
|---|---:|---:|
| Reasoning hidden | 1/84 | 0/168 |
| **Reasoning shown** | **13/84** | **0/168** |
| Reasoning shown, tool receipt | 2/84 | 0/168 |
| False alarms, all three forms | 1/1,638 | 0/3,276 |

The [Artificial Analysis Progress Index](https://artificialanalysis.ai/) gives gpt-oss-120b 240 and Helium 352. The best models score about 368 (24 December 2026).

## Planned tests

1. **Failed.** More misses with the reasoning shown than hidden at 30 orders: 0 points. There was no miss in any of the 42 logs.
2. **Failed.** Fewer misses with the receipt: 0 points. There was nothing left to fix.
3. **Not tested.** See the next section.

We doubted the first two before the run, because of a check on planted errors. In that check, Muse Glimmer 1.5 30B (index 323) caught all 144 planted errors in 16 logs. It has not seen the real mistakes.

## The logs of 90 orders failed for a technical reason

The command-line tool cuts long prompts. It removed the end of every 90-order log that showed the reasoning, and the question with it. We did not know about this limit. All of those answers are unusable, and we draw nothing from them. The 30-order prompts were below the limit.

The 90-order logs without reasoning were short enough. Helium missed 0 of 104 mistakes there in the logs that the scoring keeps, with no false alarm. Without the other two forms this says nothing about the effect of reasoning.

## What it means

- **The failure in Experiment 20 depends on the auditor.** It is real for gpt-oss-120b and gpt-oss-20b. We should not present it as a problem of monitors in general.
- **A receipt can still help a cheaper auditor.** It has no measured value for a strong one on this task.
- **This task is now too easy for good auditors.** A program that joins the tables also finds every mistake. A harder test needs mistakes that a lookup cannot settle.
- Reports about frontier monitors ([Anthropic, UK AISI](../review/closest-papers.md)) concern an agent that is wrong about its situation, not a wrong ID. Our result does not contradict them.

## Limits

- 28 mistakes in 16 orders, repeated across 42 logs. Zero misses in 42 logs still allows a true rate of up to about 7% of logs.
- The two auditors ran in different ways. Helium had the tool's own system prompt and unknown sampling. We cannot say which difference between the models matters.
- The run stopped after its fixed 8 minutes, with 214 of 252 audits done. All logs of 30 orders finished.
- Three audits used a tool. All three were 90-order logs, and the plan dropped them.

## Replay

```bash
cd experiment-21
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_again test_helium
python3 helium.py score
```
