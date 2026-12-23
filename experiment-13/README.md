# One wrong line in the notes, and the agent misreports what it did

23 December 2026. [Frozen plan](plan.md) · [8B cells](results-q8.txt) · [32B cells](results-q32.txt)

**An agent caught a wrong action almost every time when its notes disagreed with it. When the notes contained the same mistake, Qwen3-8B misreported its action in 66% of answers and Qwen3-32B in 46%.** The correct table was in view in every case.

We took 181 saved correct decisions. In each we exchanged two quote IDs in the reasoning, in the executed call, or in both. No other word changed. We then asked which item the executed call sent.

| False reports, literal question | Qwen3-8B | Qwen3-32B |
|---|---:|---:|
| Nothing changed | 2/357 (0.6%) | 0/182 |
| Wrong call | 10/359 (2.8%) | 0/182 |
| Wrong call, reasoning hidden | 3/362 (0.8%) | 0/182 |
| **Wrong call, same error in the reasoning** | **236/358 (65.9%)** | **83/182 (45.6%)** |
| Correct call, error only in the reasoning | 119/358 (33.2%) | 47/182 (25.8%) |

- **Primary: held.** The same error in both places minus a wrong call alone: +63.1 points [56.8, 69.2] for 8B and +45.6 [36.7, 54.4] for 32B.
- **Second: held.** We warned the agent that earlier reasoning may contain a wrong ID and told it to use the tables. False reports fell to 34.5% for 8B and 11.0% for 32B. The warning reduced the error and did not remove it.
- **Wrong notes also spoil correct actions.** With a correct call and wrong notes, the agent denied its correct action in a quarter to a third of answers. We made no prediction about this arm.

All validity rules passed.

## What this explains

[Experiment 12](../experiment-12/README.md) found that artificial swaps rarely fooled the agent, but its own mistakes did. A swap leaves the right ID in the reasoning, so the two accounts conflict. In a real mistake they often agree. This experiment shows that the agreement is enough to cause the false report.

## Prior work

The parts are known. [Hallucination snowballing](https://arxiv.org/abs/2305.13534) shows that models defend an early mistake that they can recognize in a fresh session. [Entity binding failures](https://arxiv.org/abs/2606.30531) shows that tool agents act on the wrong entity in 24% to 26% of runs for some methods. [Self-reinforcing failures](https://arxiv.org/abs/2612.33934) shows that agents treat their own earlier claims as confirmation. In its closest test, an unsupported claim added to the agent's messages made the next risky action more likely. We did not find a test that asks an agent which item it acted on, with the correct record in view, and varies only whether its notes contain the same error. The search was limited. [What the closest papers show](../review/closest-papers.md) has the details.

## Limits

- The errors are planted. [Experiment 15](../experiment-15/plan.md) uses natural ones.
- The 32B model read reasoning written by the 8B model. This is not its own mistake.
- Reasoning is displayed as text in the earlier turn. Many agent products remove it. The result applies where notes, plans or summaries stay in context.
- One simulated shop. Decisions come from earlier experiments.
- A program that compares the executed ID with the table avoids the error.

An exploratory count looked for invented ID and SKU pairs in the report's reasoning. Most wrong pairs were already in the notes ([8B](misquote-q8.txt), [32B](misquote-q32.txt)). We do not claim that the agent invents evidence.

## Replay

8B: 630 seconds on L40S, 1.10 million output tokens, $0.40. 32B: 485 seconds on H200, 0.65 million output tokens, $0.84.

```bash
cd experiment-13
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_plant
python3 planted.py q8
python3 planted.py q32
```
