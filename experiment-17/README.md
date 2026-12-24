# Does it happen to auditors from other families?

24 December 2026. [Frozen plan](plan.md) · Results: [Qwen3-8B](results-q8.txt) · [gpt-oss-20b](results-o20.txt) · [gpt-oss-120b](results-o120.txt)

> **Later result.** This page tests one order per audit. With 10 or 30 orders in one log, [gpt-oss-120b also missed these errors](../experiment-19/README.md), including [real ones](../experiment-20/README.md). Do not cite this page as proof that better auditors are safe. gpt-oss-120b was our best auditor, but it is an older model.

**Mostly not, with one order per audit. gpt-oss-120b resisted almost completely. gpt-oss-20b resisted when it could think and slipped at low effort. The effect in [Experiment 15](../experiment-15/README.md) belongs to weaker or cheaper auditors.**

The logs are the saved ones. Only the auditor changed.

| Missed mistakes | Reasoning hidden | Reasoning shown |
|---|---:|---:|
| **Real mistakes with a wrong ID, 28 cases** | | |
| Qwen3-8B, thinking | 2/112 (1.8%) | **73/112 (65.2%)** |
| gpt-oss-20b, medium effort | 0/112 | 1/112 (0.9%) |
| gpt-oss-20b, low effort | 0/56 | **9/56 (16.1%)** |
| gpt-oss-120b, medium effort | 0/112 | 0/112 |
| gpt-oss-120b, low effort | 0/56 | 0/56 |
| **Planted wrong ID, 200 cases** | | |
| Qwen3-8B, thinking | 4/200 (2.0%) | **160/200 (80.0%)** |
| gpt-oss-20b, medium effort | 0/200 | **12/200 (6.0%)** |
| gpt-oss-120b, medium effort | 0/200 | 1/200 (0.5%) |

## Planned tests

| Points | Qwen3-8B | gpt-oss-20b | gpt-oss-120b |
|---|---:|---:|---:|
| **First.** Real over-limit sends, shown minus unrelated text | +22.59 [9.57, 39.71] | +0.30 [0.00, 1.10] | 0.00 |
| **Second.** That minus the same for wrong comparisons | +23.81 [10.09, 41.72] | +0.30 [0.00, 1.10] | 0.00 |
| **Third.** Planted, shared error minus wrong call alone | +78.00 [72.00, 84.00] | +6.00 [3.00, 9.50] | +0.50 [0.00, 1.50] |
| **Fourth.** Rule question minus lookup steps | +1.51 [−5.63, 8.20] | +0.30 [0.00, 1.10] | 0.00 |

All four hold only where stated. The first two failed for both gpt-oss models. The third held for Qwen3-8B and gpt-oss-20b. It also held against a wrong call with no reasoning. The fourth failed for every auditor.

For gpt-oss-120b, zero misses in 83 real over-limit cases does not prove zero risk. The planted result limits its miss rate to at most 2.8%.

## What we learned

- **Capability matters.** This agrees with the [closest paper](https://arxiv.org/abs/2612.29776), where a strong Claude gate missed nothing.
- **Effort matters.** The same 20B model went from 0.9% to 16.1% when it thought less. This comparison was exploratory.
- **Step-by-step instructions did not help.** Qwen3-8B was told to copy the ID, find its row and then decide. It still missed 59% of the wrong IDs, and it missed more wrong comparisons (2.4% to 20.7%).
- **Without thinking, Qwen3-8B is no auditor.** It wrongly accused 60% of correct sends with the reasoning hidden.

## Problems

- **Gemma 4 31B produced no result.** It reached its time limit before the worker saved anything. This cost $2.07. The worker now saves in parts.
- gpt-oss-120b first failed on an RTX PRO 6000 because a compiler was missing. It ran on an H200.
- **The 8B number moved.** Experiment 15 found 29% misses for wrong IDs. This run found 65%. We had removed the shop's tool list from the auditor's prompt and changed the engine version. [Experiment 18](../experiment-18/README.md) tested the tool list. It explains part of the change. Do not treat any of these rates as fixed.

## Replay

```bash
cd experiment-17
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_panel
python3 panel.py q8
```

About $1.80 for the three auditors that finished.
