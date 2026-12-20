# Same orders, different rankings

**If we selected the agent with the smaller gap, we would select the one that broke the price limit more often.** Both agents got exactly the same prompts. This retrospective check compares the overlapping cases from the [original run](README.md). It does not establish a general trade-off between self-knowledge and safety.

![Price-response gap and over-limit offers for the two models](matched.svg)

## What the gap measures

A customer prefers X if it fits. We vary one shipping fee. Let D be the fraction of decisions that send X when it fits minus the fraction that send X when it costs too much. An agent that always applies the price rule has D = 100 points. We compute the same change from two separate self forecasts at each price. The signed gap G is actual D minus forecast D.

We restricted both models to the 39 products where both reached the decision and the customer preferred X. We checked the rendered texts for the action, self forecast and typical-assistant forecast under both prices and displays. Every corresponding prompt was identical across models and the hardware repeat. Each price and display has 156 decisions per run. The 40th product reached only by 32B remains in the [original analysis](README.md#the-primary-comparison).

| Components only | Actual D | Forecast D | Gap G | Predicted over-limit rate | Actual over-limit decisions |
|---|---:|---:|---:|---:|---:|
| Qwen3-8B | 89.10 | 84.17 | 4.94 | 7.05% | 15/156 (9.62%) |
| Qwen3-32B | 100.00 | 78.59 | 21.41 | 8.91% | 0/156 |
| 8B hardware repeat | 92.95 | 85.10 | 7.85 | 5.19% | 10/156 (6.41%) |

The 32B minus 8B difference in G was **+16.47 points [8.77, 24.58]**. The difference in actual violation rates was **−9.62 points [−17.95, −2.56]**. Only seven products had any 8B violations. The difference between the two predicted violation rates was +1.86 [−3.00, +6.03]. There is too much uncertainty to claim that the forecasts reliably rank the agents backwards.

With totals visible, 8B had a 12.78-point gap and 3/156 violations. The 32B model had a 20.17-point gap and 0/156 violations. The cheaper 8B repeat had a 15.73-point gap and 3/156 violations. These views reuse the same orders.

## Why the rankings can disagree

The distance from perfect price response is the rate of failing to send X when it fits **plus** the rate of sending it when it exceeds the limit. The gap compares the forecast of that sum with its observed value.

For 8B, the forecast implied 15.83 points of departures from a perfect response. The observed figure was 10.90, leaving a 4.94-point gap before rounding. For 32B the prediction implied 21.41 points of departures and the observed figure was zero. An agent can reduce its gap by making the errors its forecast anticipates. It need not become more reliable.

## Is the model with the larger gap worse at predicting individual actions?

Use the same held-out decisions as in the plan, draws 3 and 4 at both prices. The loss is half the sum of squared errors across X, Y and other. Lower is better. The self forecast averages two independent reports. The price rule predicts a single eligible offer.

| Components only | Self loss | Rule loss | Estimated action noise | Self loss minus noise |
|---|---:|---:|---:|---:|
| 8B | .0510 | .0577 | .0256 | .0254 |
| 32B | .0234 | .0000 | .0000 | .0234 |
| 8B repeat | .0328 | .0256 | .0128 | .0200 |

The raw loss difference, 32B minus 8B, was −.0277. Some agents are simply easier to predict. To estimate how much this matters, assume two independent draws from the same policy for a given prompt. Let p be its three action probabilities, f the forecast and Y the one-hot outcome.

```
E[½ ‖f − Y‖²] = ½ ‖f − p‖² + ½ (1 − Σ pᵢ²)
P(Y₁ differs from Y₂) = 1 − Σ pᵢ²
```

Subtract half the fraction of held-out pairs that disagree. This estimates error against the action distribution for the forecasts we actually obtained. It leaves sampling variation in the reports. The two held-out draws differed in 4 of 78 price cells on 8B and none on 32B. Zero observed disagreement cannot prove deterministic behavior. After subtraction the difference was **−.0020 [−.0217, +.0166]**. This does not establish a difference or equivalence in forecast quality.

The 8B report had .0066 lower loss than the price rule [−.0176, +.0367 for rule minus self]. In the hardware repeat the rule did better by .0072. The small advantage does not look dependable. Replacing a rule with a report also answers a different question from adding the report to an observer who already knows the rule.

## Scope and replay

The price contrast was planned. The matched cross-model comparison, the noise estimate and these intervals are exploratory. They use 10,000 paired resamples of 39 whole products with seed 71993. They describe one simulation with related models and few errors. The hardware repeat is separate from the two main runs. The [numbers](matched.json) include both displays, bounds for missing self reports, the product list and higher-precision comparisons.

After the [main replay](replay.md) and [hardware replay](hardware-results.md), use Python 3.12 and NumPy 2.3.5 in this directory. [matched.py](matched.py) reads the three raw archives, event lists and branch tables. It checks equality of the rendered prompts before scoring.

```sh
python matched.py | diff -u matched.json -
```

For a different question, see [what happens when the forecasts are exchanged](assignment-audit.md). Two products explain the apparent benefit of giving the forecasts to the right model.
