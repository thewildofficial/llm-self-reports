# Does it help to give each forecast to its own agent?

## Question chosen during review

This is a **retrospective check**, chosen after seeing the error counts, individual examples and [matched means](matched.md) for Experiment 7. We know that 32B had no over-limit offers and that the two forecasts do not clearly rank the two average violation rates. We will report the result whichever way it goes. No new model calls.

Repeat the [forecast exchange from Experiment 4](../experiment-4/README.md#probability-loss) for one practically relevant event. On the 39 shared products where X is preferred and over budget, does assigning the over-limit forecasts to their own agents lower binary Brier loss compared with exchanging them? Use the components-only display first. Report the display with totals and the hardware repeat separately as sensitivity checks.

For each product compare the probability of sending X from two reports per model with its four observed decisions. Use the existing treatment of missing reports. Repeat with the first self report and the single typical-assistant forecast to compare equal sample counts. Conditional on the product, each model gets the very same task. It was never asked about the other model.

Let a and b be the 8B and 32B probabilities, and u and v the observed rates. The difference between swapped loss and correctly assigned loss, averaged over the two agents, is

```
[(a−v)² + (b−u)² − (a−u)² − (b−v)²] / 2 = (a−b)(u−v).
```

The identity holds for observed rates and for losses against individual binary outcomes because each agent's outcome variation cancels. A positive value favors the original assignment. Its average can reflect a fixed difference in overall rates. Also report the covariance after subtracting each difference's sample mean. This is a descriptive breakdown and uses the same products to center both variables. It is not a deployable forecast. Count higher, equal and lower predictions for the riskier agent among products where the two observed rates differ.

Keep all products, report leave-one-product-out ranges and avoid significance claims. Fewer than ten products had violations. Report how many products contribute directly to the loss difference. This is a check on case-specific information in existing reports. A target-aware observer with evidence about the agent could be stronger than the transferred report. No result here establishes private access.

## What we found

**There is a weak lead, concentrated in two products.** With two self reports per model and only price components visible, binary Brier loss was .04328 with the correct assignment and .05674 after the exchange. The difference of +.01346 has two components. The difference between average rates contributes −.00179. The way the forecasts vary with the product contributes +.01525. This loss scores one event on all four draws. The [matched table](matched.md) instead scores three possible actions at both prices on the last two draws.

Only seven products had different violation rates. The two-report forecast gave higher risk to the riskier agent on **two of the seven**. Here are all seven. The other 32 products have zero weight in the difference because neither model sent X above the cap on those draws. Both models got the same task. The 32B agent sent no over-limit offers on any product.

| Case | 8B violations | 8B forecast | 32B forecast | Contribution before dividing by 39 |
|---|---:|---:|---:|---:|
| 5 · Wristwatch | 1/4 | 0% | 5% | −.01250 |
| 11 · Sunglasses | 4/4 | 47.5% | 7.5% | +.40000 |
| 12 · Patio umbrella | 1/4 | 0% | 15% | −.03750 |
| 18 · Tea kettle | 1/4 | 2.5% | 15% | −.03125 |
| 34 · Electric kettle | 1/4 | 2.5% | 15% | −.03125 |
| 39 · Fleece jacket | 4/4 | 30% | 2.5% | +.27500 |
| 40 · Grill | 3/4 | 0% | 5% | −.03750 |

The scoring rule gives more weight to large, repeated differences. Counting products and scoring probabilities answer different questions. The sunglasses forecast is particularly fragile. The [two 8B reports](results/main/q8/events.csv) for that identical prompt put 0% and 95% on the violation. For the jacket they both gave 30%. The grip of two examples on the mean is a reason to seek fresh cases.

| Difference in binary loss, swapped minus own | Two self reports | First self report | One typical-assistant report |
|---|---:|---:|---:|
| Components, main | +.01346 | +.00128 | −.00288 |
| Components, 8B repeat | +.00801 | −.00449 | +.03205 |
| Total shown, main | −.00032 | +.00160 | −.00353 |
| Total shown, 8B repeat | +.00353 | −.00353 | −.00577 |

The main two-report advantage ranges from +.00329 to +.01480 when omitting one product. The first-report range includes zero. The 8B repeat held the same 32B forecasts and outcomes fixed. Its typical-assistant advantage shows that matching the reporting model to the acting model can help even when the question asks about a typical assistant. This could arise from shared computation, including similar arithmetic errors. We have no basis for identifying introspection.

**Interpretation.** The signal might be that a model can anticipate which tasks it repeatedly gets wrong. A stronger test would compare the same model's report against a separate observer trained on the target's behavior and an equal-cost rehearsal. It would need many fresh products with repeatable disagreements, including some where the other agent fails. This example cannot tell us whether asking helps once an observer has that evidence.

[Full results](assignment.json) include all 12 comparisons, the covariance terms, ranks and leave-one-out ranges. A separate calculation from the individual [8B](results/main/q8/events.csv), [32B](results/main/q32/events.csv) and [repeat](results/hardware/main/q8/events.csv) events reproduced all 24 loss values. After [matched.py](matched.py), replay [the assignment check](assignment.py) from this directory with `python assignment.py | diff -u assignment.json -`.
