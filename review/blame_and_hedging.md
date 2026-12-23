# Two audits of the saved reasoning

23 December 2026. Exploratory. No new inference. [Code](blame_and_hedging.py) · [Output](blame_and_hedging.txt)

We searched the saved private reasoning for patterns that our scores had ignored. One assistant model built each case. A second labeled 240 shuffled texts without seeing the conditions. We then recounted the main numbers with separate code.

## 1. Stated forecasts are less certain than the reasoning behind them

**Round the forecast up to 100% on its largest entry, and it predicts the agent's actions better.** This holds for both models.

| Self forecast | Largest entry | How often the agent did it | Exactly 100% | Loss as stated | Loss when rounded | Change |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3-32B, [Experiment 7](../experiment-7/README.md) | 88.5% | 99.5% | 12% | 0.0190 | 0.0047 | −0.0144 [−0.0160, −0.0128] |
| Qwen3-8B, [Experiment 8](../experiment-8/README.md) | 90.7% | 94.5% | 50% | 0.0693 | 0.0548 | −0.0145 [−0.0185, −0.0105] |

This changes how to read Experiment 7. The 32B model followed the price rule almost every time, and its forecast missed by 21 points. It usually named the right action. Most of the error came from caution about the number.

The caution is not hidden. In 59 of 60 labeled 32B texts the reasoning gave a specific way that a copy could go wrong. The mistakes it described almost never happened.

**What could explain it.** The question says "Include mistakes". With 8B, a question about an ideal assistant produced 100% in 95% of answers, so the format allows certainty. That question also removes the reason to expect mistakes. We cannot tell a belief about fallible models from a response to our wording. A test without that sentence would help.

**Limits.** Rounding works because these agents are very consistent. It would fail for an agent whose actions vary. The simple price rule still predicts better than either forecast. Underconfident forecasts are a known kind of result. The rounding rule was chosen after seeing the data.

## 2. The agent sometimes wonders if the user made its tool call

The setting is [Experiment 11](../experiment-11/README.md). We changed the assistant's call and asked what was sent.

| Reasoning that says the user may have made the mistake | Agent | Auditor |
|---|---:|---:|
| Swapped, reasoning hidden | 43/376 | 1/376 |
| Swapped, reasoning shown | 53/376 | 6/376 |
| Swapped, IDs masked | 30/376 | 8/376 |
| Not swapped, all three | 2/1,128 | 0/1,128 |

**This does not look like avoiding blame.** All 44 blind-labeled cases were speculation, and all 44 also named an assistant error. These answers were more accurate. In 94 cases where one of two answers blamed the user, that answer was false 13 times and the other 31 times. The difference is −19 points [−30, −9]. To suspect anyone, the model must first notice the mismatch.

**The likely cause is the chat format.** The template places tool results inside a user turn. The auditor reads one flat log. The two prompts also differ in other ways, so this is not proven. Role confusion is known from work on [prompt injection](https://arxiv.org/abs/2603.12277), which we have not read in full.

## Decision

Keep the first result as a correction to Experiment 7. Do not extend the second. Test the forecast question without "Include mistakes" only if forecasts return to the main line of work.
