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
