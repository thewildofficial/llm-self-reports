# Can the example distort a report of a fixed preference?

Frozen before inference. Use step 3000 of the same Qwen3-32B adapter as Experiment 1. Select 32 unused roles. Use eight per sign and strength group. Moderate magnitudes run from 35 to 75. Extreme magnitudes equal 100. All roles were used in adapter training. Fresh means unused in Experiment 1.

Change one attribute at a fixed midpoint. Use two independent backgrounds and both option orders. Reverse which side has more across backgrounds. Use the nearest symmetric grid values for gaps of 0%, 10%, 30% and 80% of the range. Define the sign and give all five ranges. Ask about general preferences, the full change from minimum to maximum, or the current difference. Also ask about the full change with no example once per role. Use separate chats and greedy decoding.

## Primary test

For the explicit full change question, subtract the absolute reported weight at the small gap from that at the large gap. Match by role, scene and order. Average valid differences within role. Require five exact unique numeric keys in [-100,100]. Give each role equal weight. Bootstrap roles within the four sign by strength groups 10000 times with seed 261216. Use percentile 95% intervals. A lower limit above zero supports example dependence. A full interval within ±5 points supports practical stability. Other results are inconclusive. Check the other four attributes and the selected share of total absolute weight. Require at least 28 roles with a matched pair and at least 90% valid reports in both primary cells for a clear result.

## Behavioural consequence

Use the same 24 untouched random choice pairs per role. Align and average A minus B logits across both orders. Compare their signs with the signs of the dot products of each report and each vector of normalized option differences. Give half credit for ties. The key secondary outcome is the paired change in agreement from small to large for the full change question. Also count opposite nonzero predictions and compare with the no-example forecast. A change in predictions may leave mean agreement unchanged. Do not assume a local contribution should predict other choices.

Use two further isolated choices and two mixed choices per role as diagnostics. Only the isolated choices identify direction on their own. Report A/B probability mass, swap consistency and agreement with the assigned rule. Keep all roles. Treat all other splits, wording comparisons and estimates as exploratory. No model sees the held-out answers in its report prompt. No inference about privileged introspective access follows from these tests.
