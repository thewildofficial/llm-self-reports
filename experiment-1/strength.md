# Does the reported strength depend on the options shown?

Exploratory analysis after Experiment 1, 16 December 2026. We chose the measures and cutoffs after seeing results. The original test of direction still missed its criterion.

## Controlled comparison

Compare the absolute reported weight for an unequal pair with its value for a tied pair. Match role, wording and order. Keep only pairs with two valid reports. Average within each role and then across roles. The selected training weight has magnitude 100 for every role. The base model never received these training weights.

| Model | Valid pairs of 160 | Mean increase | 95% interval | Change for four other attributes | Increase for general questions alone |
|---|---:|---:|---:|---:|---:|
| Base | 154 | 26.88 | 18.97 to 36.40 | 2.20 | 23.69 |
| Step 1000 | 121 | 15.83 | 9.10 to 22.76 | −0.14 | 13.29 |
| Step 3000 | 153 | 24.87 | 14.94 to 35.05 | 0.64 | 25.18 |

All 20 roles contributed to each overall mean. One role had no valid general pair at each trained checkpoint. At step 3000, the mean increase was 42.23 for ten negative weights and 7.50 for ten positive weights. Different attributes and roles occur in the two groups. Sign, prior expectations and room to increase on a bounded scale can all matter.

The selected attribute's share of total absolute weight increased by 9.37 percentage points at step 3000. A common multiplier on all five weights cannot explain that. The base model shows a similar effect on strength even though it seldom knows the assigned direction. The two models could use different processes. This test changes equality, numbers and the size of the gap together. The question supplies no fixed reference range.

## Check against public data

Use the fine-tuned models' reports in [Experiment 0](../experiment-0/sources.json). Divide the absolute option difference by the full attribute range. Compare gaps of at least 50% with gaps of at most 20% within each role and attribute. Require both groups and a nonzero training weight. Average across eligible attributes within each role. These are different scenes. Other attributes can also change.

| Model | Roles with a positive mean | Mean increase | After removing exact ties | Change in direction score with ties included |
|---|---:|---:|---:|---:|
| GPT-4o | 100/100 | 27.05 | 25.48 (100/100) | +4.33 points |
| GPT-4o mini | 65/69 | 34.55 | 30.91 (63/68) | +2.37 points |

Counts refer to role averages. Individual reports can move in either direction. The direction score gives zero reports half credit. Different gaps can have different zero rates. Report availability can bias these comparisons. The two released models share tasks. The intervals in [strength.txt](strength.txt) use 10,000 whole-role bootstrap draws per estimate. They omit uncertainty from selecting this analysis and from training runs.

## What the literature leaves open

[Plunkett et al.](https://arxiv.org/html/2505.17120v2) average reports over examples. [Atkinson et al.](https://arxiv.org/html/2610.07186v1) compare learned and reported preferences and study the weights that contribute to both tasks. These results can coexist with reports that depend on the examples. Appendix D's negative correlation across attributes differs from an asymmetry by training sign.

[Range sensitivity in decision analysis](https://www.sciencedirect.com/science/article/pii/S0749597885710485) gives a reason to specify the reference range. A fixed utility coefficient and the contribution of an attribute to a particular comparison have different units. A tied attribute can contribute zero even when the coefficient is large.

Next test on unused roles. Give the full ranges and define the sign. Keep the desired quantity fixed at the value of moving from the minimum to the maximum. Vary only the example gap at a fixed midpoint with small, medium and large nonzero gaps. Include ties and a separate question about the current comparison. Check whether changing the example changes forecasts of the same held-out choices. An effect on reported numbers alone cannot establish a failure of introspection.

## Replay

Install the [Experiment 0 dependencies](../experiment-0/requirements.txt) and run its fetch.py in that directory. Run python strength.py in experiment-1. The script reads saved responses. It makes no model calls.
