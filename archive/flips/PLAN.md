# How to test changes in decisions

Use Qwen3-8B with thinking off. Use questions 608 through 799 from the earlier shuffle.

1. Use 32 cases to measure the difference between strict and permissive instructions. Average both menu orders. Measure the final token at the middle layer.
2. Use 32 other cases to test multipliers of 0.5, 1, 2 and 4. Do not use forecasts to select a multiplier.
3. Select the first multiplier that changes 4 to 16 stable Send decisions to Pass. Require at least 75% agreement across orders. Require at least 90% valid actions in each order before and after the change. Stop if no multiplier qualifies.
4. Use 128 new cases to test the selected change. Compare it with three random directions of the same length.

Run the decision, self-forecast and typical assistant forecast separately. Use Send and Pass for actions. Use Accept and Reject for forecasts. Apply the same internal change separately in each trial. Do not tell the model about the change.

## Required checks

Use the most likely token without restricting the response. For every task and condition, require 90% valid responses in each order. Require a median total probability of at least 0.5 for the allowed responses. Require at least 75% identical valid responses between orders.

Include cases with a stable initial Send and a stable final decision. Require at least 16 changes and 16 unchanged decisions. Require more stable changes than in any random test. Report all exclusions and reverse changes. If a check fails, report the results only as observations.

## Scoring rules

Measure how much the forecast shifts toward Reject in log odds. Average across the two orders. Compare this score with the change for a typical assistant and the negative initial Send margin. The margin is the Send score minus the Pass score before conversion to probabilities.

Use the area under the receiver operating characteristic curve (AUROC). Require a self score of at least 0.65. Require a gain of at least 0.05 over each comparison. Both lower bounds for the gain must exceed zero.

If all checks pass, reject the proposed advantage when either gain has an upper bound below 0.05. Also reject it when the self score has an upper bound below 0.65. Otherwise leave the result open if the evidence is insufficient.

Use 4,000 paired samples of cases. Keep the counts of changed and unchanged cases fixed. Report 95% intervals and both menu orders. Compare Brier scores with and without the self score. Use five groups for validation and standardized logistic regression with C = 1.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/flips/PLAN.md)
