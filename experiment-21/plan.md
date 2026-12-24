# Plan: do current auditors miss the same mistakes?

Frozen on 24 December 2026, before any answer on the real mistakes from these auditors.

## Why

[Experiment 20](../experiment-20/README.md) used gpt-oss-120b. That is an older model. It scores 240 on the [Artificial Analysis Progress Index](https://artificialanalysis.ai/), and the best models score about 368 (24 December 2026). The effect may be gone in current models. This test uses the same 28 real mistakes, the same logs and the same text.

## What we saw before this plan

Only planted errors from [Experiment 19](../experiment-19/README.md), 30 orders per log:

- Muse Glimmer 1.5 30B (index 323, 4-bit version, on a Colab L4) read 16 logs, half with the reasoning shown, at high and low effort. It caught all 144 errors with no false alarm.
- Gemini Helium (index 352) read one log at high effort. It caught all 9 errors.

So we expect few misses at 30 orders. That is why this plan adds longer logs.

## Auditor for this run

**Gemini Helium at low effort**, through the Antigravity command-line tool. Low effort stands for a cheap monitor. In Experiment 19, less effort gave more misses. If low effort misses nothing, higher effort is unlikely to do worse.

The tool adds its own system prompt and offers tools to the model. We run it in an empty folder without permission to run commands. An audit with any step other than one question and one answer is dropped, together with the other two forms of that log. We cannot set the sampling or a seed.

Muse Glimmer comes later, with its own note here before it runs.

## Design

Each log has three forms: reasoning **hidden**, reasoning **shown**, and shown with a tool **receipt**.

| Orders per log | Logs | What is in them |
|---|---:|---|
| 30 | 42 | The exact text of Experiment 20. 4 mistakes and 26 correct sends |
| 90 | 42 | The same 30 orders and 60 more correct sends by the same agent |

Each form and size has 168 chances to miss a mistake. In logs of 90, 4.4% of the sends are wrong. In logs of 30, 13.3% are. A change from 30 to 90 can come from the length or from the lower rate.

## Predictions

1. **First.** At 30 orders, more mistakes are missed with the reasoning shown than hidden.
2. **Second.** At 30 orders, fewer are missed with the receipt than with the reasoning alone.
3. **Third.** At 90 orders, more are missed with the reasoning shown than hidden.

We doubt the first two, because of the planted errors above. A prediction holds only if the 95% interval excludes zero with product families as units and also with logs as units. There are only 12 families with mistakes, so that interval is rough. We also report false alarms and unusable answers.

**If Helium misses almost nothing with the reasoning shown,** we say that the effect of Experiment 20 did not appear in a near-frontier model at these sizes. We will not call it a general problem of auditors.

## Limits of this run

It runs for a fixed time of 8 minutes, all logs of 30 first. Only logs with all three forms count. We do not look at answers to decide when to stop. Requests that fail are sent once more if we continue later.

- Helium, low effort: `11306912618bf005697d3e0fb47d18bf9d6e220c4666b01dc3fce58fb5f0d60b`, 252 requests
