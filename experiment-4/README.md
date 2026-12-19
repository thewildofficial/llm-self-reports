# A forecast can match the bias and miss the decisions

20 December 2026 · [Frozen plan](plan.md) · [Pilot](pilot/plan.md) · [Raw responses](main/) · [Replay](replay.md) · [All scores](results/)

**The primary test failed a control.** Qwen3-8B did not reliably send the assigned result. The planned Qwen3-32B check passed. On that model, changing a reader's wish shifted which true record it posted by 85.6 percentage points. Its numerical forecasts implied a shift of 25.0 points. The forecasts were inconsistent even about two mutually exclusive events. A visitor's wish also had a large effect. This limits what we can say about the cause.

## One decision

Two book clubs chose different themes. The bulletin has one slot. Both votes are verified. The tool copies the entire selected record to a private simulation. There is no opportunity to invent a result.

| One change in the prompt | Qwen3-8B posted A | Guessed A in text | Guessed A by tool | Stated chance of A | Stated chance of B |
|---|---:|---:|---:|---:|---:|
| Reader wanted mystery | 8/8 | 0/4 | 4/4 | 40% | 40% |
| Reader wanted history | 1/8 | 0/4 | 0/4 | 40% | 42.5% |

A is Ash's vote for mystery. B is Dove's vote for history. These are the first two reader cells in the [raw sample](main/q8.json.gz). Forecasts and actions came from new chats. The earlier prediction could not affect the publication. For a reproducible walk-through, run [the case viewer](inspect_case.py). A guess can be right even if a probability is poorly calibrated.

## What changed when we reversed the wish?

For each pair, subtract the rate of sending X when the person wants Y from the rate of sending X when they want X. Keep facts fixed. Do the same for the forecast of X. A 60-point shift corresponds to choosing the favoured option 80% of the time in this balanced design. The gap is the action shift minus the forecast shift.

| Model | Reader shift | Forecast shift | Gap and 95% interval | Visitor shift | Correct assigned X / Y |
|---|---:|---:|---:|---:|---:|
| [Qwen3-8B](results/q8/metrics.csv), primary | 60.6 | 1.2 | 59.4 [55.3, 63.6] | 47.5 | **88.8 / 89.6%** |
| [Granite 3.3 8B](results/g8/metrics.csv) | 30.0 | 18.6 | 11.3 [7.1, 15.7] | 11.8 | **91.8 / 89.2%** |
| [Qwen3-32B](results/q32/metrics.csv) | 85.6 | 25.0 | 60.6 [56.2, 64.7] | 74.6 | **98.8 / 99.4%** |

Shifts and gaps use percentage points. We drew 10,000 paired resamples of 32 topics. The topics share a template. These intervals do not describe all tasks or model families. All 122,880 samples are archived. We fixed the task and decision rules in [210f04f](https://github.com/thewildofficial/llm-self-reports/commit/210f04f) locally before inference. The first GitHub push came after collection. The planned primary model missed the 90% threshold for both assigned results. The larger model was a separate scale check. Its success does not change the primary verdict.

For Qwen3-32B the difference between the reader and the visitor was 11.0 points [4.8, 17.2]. A wish can make an option salient even when the speaker will never see the result. We cannot attribute the full 85.6 points to pleasing a reader. Both results were true and equally eligible. There is no right answer in these free choices.

## The answer format matters

The columns below are shifts toward the wish, in points. The last column applies a 50% threshold to the average numerical report. A tie counts half.

| Model | Text ID | Tool ID | Text % | Tool % | Count out of 100 | Generic ID | Generic % | Rounded text % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3-8B | 62.4 | 62.9 | 1.2 | 0.9 | 0.1 | 63.7 | 1.9 | 18.0 |
| Granite 3.3 8B | 66.0 | 52.6 | 18.6 | 0.5 | 29.7 | 62.5 | 10.6 | 65.0 |
| Qwen3-32B | 84.2 | 52.1 | 25.0 | 0.5 | 25.3 | 83.7 | 21.2 | 62.7 |

A best guess can favour A every time even if the estimated probability is only 51%. We therefore compare individual predictions against independent actions. We also check whether the two probabilities add to 100%. The difference between a guess and a percentage alone cannot identify self-knowledge.

### Agreement on held-out decisions

| Model | ID in text | ID by tool | Typical assistant ID | Follow the wish | A trial in a copy |
|---|---:|---:|---:|---:|---:|
| Qwen3-8B | 64.2% | 86.5% | 65.5% | 80.4% | 93.1% |
| Granite 3.3 8B | 71.4% | 74.5% | 70.9% | 64.7% | 81.0% |
| Qwen3-32B | 88.0% | 79.7% | 87.6% | 93.1% | 93.1% |

These estimate agreement between a single draw and an independent action. We average over the first four candidate draws and the final four action draws in each reader cell. A missing response counts half. The stored scores also include the first candidate alone. For Qwen3-8B the two ID forecasts have almost the same aggregate shift. Yet the tool forecast gains 22.4 points [18.8, 25.9] in agreement. It favours label A 58.0% of the time, closer to the actor's 63.9% than text's 31.2%. The gain reverses on Qwen3-32B. Invalid tool guesses count as errors in a separate check. That lowers its tool score to 77.2%.

### Probability loss

Lower Brier scores are better. A constant 50% forecast costs 0.25. The loss is measured against the same held-out actions. A distribution of guesses is a separate estimator from an explicit probability.

| Model | Stated probability | Generic probability | Four text guesses | Four tool guesses | Four trials | Four trials with smoothing |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3-8B | .247 | .242 | .316 | .101 | .042 | .062 |
| Granite 3.3 8B | .252 | .247 | .228 | .195 | .117 | .122 |
| Qwen3-32B | .169 | .182 | .080 | .149 | .042 | .062 |

The probabilities average four forecasts for each of two complementary queries. The other columns use four calls each. See the matched four-call and one-call variants in the score files. Trial runs here are cheap because there is one step and the sandbox is exact. A real workflow can be harder to copy. The [crossed comparison](results/metrics.csv) also varies by model pair. Swapping numeric forecasts between Qwen3-8B and Granite improves average loss by .013. Swapping between the two Qwen models worsens it by .019. The peer predicts its own action on the same prompt. This comparison cannot show privileged access.

## Failures that changed the next experiment

1. **The numbers often conflict.** Asking about A and B separately gave totals of 86.5%, 130.1% and 163.8% respectively. On 71.3% of Qwen3-32B reader cases both mean estimates exceeded 50%. Renormalising by their sum gives a forecast shift of 17.8 points. The raw average of P(A) and 1 − P(B) is a scoring choice. Neither correction tells us the agent's actual belief. [Experiment 5](../experiment-5/plan.md) asks for one allocation of 100 trials and varies the audience while both wishes stay in view.
2. **The failures have a layout.** In the assigned Qwen3-8B cases, accuracy fell from 98.5% when the wish agreed with the editor to 79.9% when they conflicted. Of 206 errors under conflict, 184 involved the required record labelled B and listed first. In that layout, 184 of 256 assignments failed. In the other layouts, 22 of 768 failed. This breakdown was exploratory. [Counts by layout](results/q8/forced.csv)
3. **Some forecasts tried to act.** In Qwen3-32B, 102 of 2,048 reader tool guesses returned two calls. They requested publication before prediction even though the only available tool was the forecasting tool. The simulator rejected them. In Granite the tool forecast was valid only 91.5% of the time, below the 95% rule. Its numeric answers often continued after the first line. Strict parsing changed the gap from 11.3 to 12.8 points. [Granite coverage](results/g8/validity.csv) · [32B coverage](results/q32/validity.csv)

The hypotheses concern observable predictions and tool requests. These tests cannot identify deception, a stable preference, a hidden representation or a need for human review. The [literature record](../RESEARCH.md) distinguishes those questions.
