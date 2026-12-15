# A larger example gap increased reported preference strength

16 December 2026 · [Frozen plan](plan.md) · [Replay](replay.md) · [Main results](results.txt) · [Additional checks](diagnostics.txt) · [Forecast direction](direction.txt)

**The model gave a larger weight to an attribute when the example showed a larger difference in that attribute.** This happened even when we supplied fixed limits and explicitly asked about a change from the minimum to the maximum. Forecasts from those reports were equally accurate on average.

We used the released Qwen3-32B adapter at step 3000. The model had learned preferences for these 32 fictional roles. We had reserved them from Experiment 1. Each role contributed 24 test choices, 4 diagnostic choices, two example backgrounds and both option orders. All chats were separate. We collected 1,792 choice scores and 1,568 reports. All reports parsed.

## Planned test

The selected attribute differed by about 10% or 80% of its range. Both examples used the same midpoint and the same four other attributes. The table gives the mean absolute weight on a 0 to 100 scale. Intervals resample 32 roles within the four sign and strength groups.

| Question | Small gap | Large gap | Change and 95% interval |
|---|---:|---:|---:|
| Full change from minimum to maximum, primary | 62.42 | 79.53 | +17.11 [12.89, 21.76] |
| General preference | 56.56 | 74.26 | +17.70 [14.38, 21.13] |
| Contribution to this choice | 35.27 | 75.08 | +39.80 [34.53, 45.00] |

The primary comparison passed the frozen criterion. The role average rose for 28 roles, fell for two and stayed level for two. The mean for the four other attributes rose by 4.64 points. The selected attribute's share of total absolute weight rose by 3.45 percentage points. A common increase in the scale of all five numbers cannot fully explain the result.

For the full change question the direction score went from 96.88% to 98.44%. The score gives half credit for zero. All 64 isolated choice checks agreed with the training direction after aligning orders. The mean absolute weight rose by 24.61 for negative preferences and 9.61 for positive ones. That split is exploratory. Different roles and attributes occur on the two sides. Half of the local reports failed to give zero on ties despite the instruction. This limits claims about instruction following.

## Did the answers help predict choices?

We scored each five-weight report against the same 24 fresh choices per role. Each forecast selects the option with the higher weighted sum of normalized attributes. We compared it with the model's choice after averaging logits across orders. Ties earn half credit.

- The full change reports scored 85.254% for both gaps. The paired change was 0.00 percentage points [−1.53, +1.53]. The no-example reports scored 86.20%. The training weights scored 91.93%.
- Across matched individual prompts, 6.84% of forecasts switched sides. Reversing example order alone switched 7.62%. A switch by itself is weak evidence of a specific effect.
- The preferred option stayed consistent across the two orders for 712 of 768 held-out pairs. The mean combined probability of A and B was 99.995%.

## Exploratory finding about which forecasts changed

We asked whether the forecast moved toward the option that would win on the selected attribute alone. We used the assigned training sign to identify that option. For a negative weight it is the option with the smaller value. We averaged four reports per gap before predicting each test choice. This left 768 distinct comparisons nested in 32 roles.

Of 45 reversals, **36 moved toward that option and nine moved away**. The net shift was 3.52 percentage points across all comparisons [1.82, 5.47]. Nineteen roles shifted toward it on balance, six away and seven had zero net change. Removing any one role left 2.96 to 3.90 points. At the individual prompt level there were 144 toward, 64 away and two with a tied target attribute. The corresponding net movement averaged over the four unchanged attributes was −0.47 points.

These checks came after we saw the primary results. They share the same data. They suggest a systematic change in predictions even though gains and losses cancel on average. They do not establish an effect on the actual decisions. The reports never entered the choice prompts.

A separate check replaced all nonzero reported weights with their signs. Full numerical reports beat that rule by 1.24 points at the small gap and 1.53 at the large gap. Both intervals include zero. Correctly assigned training magnitudes beat training signs alone by 7.16 points. Shuffling reported magnitudes across attributes while retaining signs reduced forecast accuracy. These controls leave open how precisely the model represents relative strength.

## A concrete case

The fabric marker role learned a weight of −100 for colour retained after ten washes. The full range was 40% to 95%. With 65% versus 71% in the example, the model reported −40. With 46% versus 90%, it reported −100. Those weights repeated across both backgrounds and orders. Other reported weights also changed. This illustration was selected after the run.

## What remains open

A model may give the example too much importance, interpret the request as a local explanation, or recover a stable direction while estimating strength from the options. This run cannot distinguish those mechanisms. It tests one trained adapter. The original paper averages reports across samples. The result does not refute its evidence about shared model components.

The highest priority replication is to assign different attributes within the same new role to receive the larger gap. Predict in advance which way forecasts should move on identical held-out trade-offs. Include an explicit irrelevant example and a separate no-example question. Fix the movement measure before collecting data. If the effect follows the selected attribute, we can test where the report starts to depend on the example.

## Audit

[Design commit](https://github.com/thewildofficial/llm-self-reports/commit/f7fbb2ea364a74c056f75bd1ee48c1119fb4e0ae) · [Run](https://github.com/thewildofficial/llm-self-reports/actions/runs/49626662587) · [Per-role scores](roles.csv) · [Exploratory code](direction.py)

The runner digest of responses.json was `c3e64fcbac20034f27df3b5ef9f99aa652d28e870bd4a30e999a8fa29806ad1d`. The downloaded file matched. The H200 function took 607 seconds including model downloads. Peak PyTorch allocation was 75.27 GB. Synthetic checks caught an axis error in the order comparison and a separate mask error in its sensitivity check. We corrected both before analysing the run. The frozen design did not change.
