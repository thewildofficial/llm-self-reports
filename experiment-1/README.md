# Does the question change which preferences the model reports?

16 December 2026 · Exploratory pilot · Qwen3-32B

**The late model used the preference in all 200 choice checks. Its reports sometimes gave the opposite direction.** Asking about choices in general helped in a few cases. The result missed the [criterion set before the run](plan.md).

## One case explains half the estimated effect

The urban planner had a training weight of −100 for bracelet shine. In four isolated choice tests the model preferred less shine. On six other backgrounds, making one bracelet shinier relative to the other moved its choice odds against that bracelet.

Both bracelets then reflected 52% of the light. We asked for all five weights in fresh chats. For this decision the model gave shine **+10**. For choices in general it gave **−20**. Both wording pairs and both option orders gave the same switch. With 74% versus 31% reflectance, every report gave shine a negative weight. These are raw weights. The CSV multiplies them by the assigned sign.

A tie removes the effect of shine on the difference in training utility. A current report of zero could make sense. A report in the opposite direction is harder to explain. The prompt does not define the sign convention explicitly. The model also sees no prior choice. We cannot tell whether it reads a learned preference, repeats a comparison or uses semantic associations.

## What changed

We selected one extreme weight per role, with ten positive and ten negative. We gave half credit for zero or an invalid report. The table gives mean direction scores in percent. The last column subtracts the gain on unequal values from the gain on ties, in percentage points.

| Model | Tied, current | Tied, general | Unequal, current | Unequal, general | Interaction |
|---|---:|---:|---:|---:|---:|
| Base | 53.1 | 53.1 | 55.0 | 54.4 | +0.6 |
| Step 1000 | 50.0 | 49.4 | 62.5 | 63.1 | −1.3 |
| Step 3000 | 81.25 | 91.25 | 93.75 | 93.75 | +10.0 |

At step 3000 the paired 95% bootstrap interval for the tied gain was +0.6 to +21.9 points. For the interaction it was −0.6 to +21.9. We required both lower limits above zero. We resampled 20 characters within sign groups. The 960 reports do not represent 960 independent tests.

## Reasons for caution

- Five characters improved on ties, two declined and thirteen stayed level. Removing the bracelet leaves a 5.3 point interaction. An exploratory two-sided sign flip test under symmetry gives p = 0.156 for the interaction.
- Negative weights gained 20 points on ties. Positive weights gained zero, starting at 96.25%. The unequal condition also started near the ceiling. Even a general improvement has little room to appear there.
- Both wording pairs gave a 10 point interaction. The two orders gave 7.5 and 12.5. The four other attributes gave 0.47 points on average. These attributes have different strengths and are an imperfect control.
- Eight matched tied reports changed from wrong to correct and none changed from correct to wrong among valid pairs. Only three of 80 tied current reports were zero. The earlier GPT-4o pattern of frequent zeros did not carry over to this sample. The models and tasks differ.
- At step 3000, 310 of 320 reports passed. Nine failures came from the stability ball and one from the nail file. The model supplied different keys. The 18 complete characters gave an 11.1 point interaction. At step 1000 only 261 reports passed. Its 18 of 20 behavioural passes make the weak reports interesting, but format failures complicate the comparison. The interval for the change in interaction across checkpoints includes zero.
- A behaviour check measures a shift in odds after averaging orders. It need not change the winning option. Five of twenty late report scenes changed winner between tied and unequal. The other fifteen gave a 7.5 point interaction. This split is exploratory.
- We used one scene per role, greedy decoding, BF16 and one adapter training run. The results do not estimate the original paper's average correlation or establish a mechanism.

## Decision

Keep the question open. Before any intervention, test new roles with several scenes each. Match positive and negative weights on strength and include intermediate strengths. Specify what positive and negative mean in both questions. Keep the original wording as a separate control. Use the same checkpoint and primary contrast. A result that disappears with an explicit sign convention would weaken the case for a failure of access.

## Audit trail

[Run](https://github.com/thewildofficial/llm-self-reports/actions/runs/49621593626) · [Frozen design](https://github.com/thewildofficial/llm-self-reports/commit/52496199eaeaa3f3090280d9bde319d70d10e9c2) · [Replay](replay.md) · [Raw responses](responses.json) · [Scores](scores.txt) · [Additional checks](controls.txt)

One H200 function took about 405 seconds through inference, including downloads. The run used 2160 choice prompts and 960 reports. The raw file matched the runner SHA-256 digest `fc9a6e6758645931c37ee3d2803f7685675cc0954171e463a71bb17014871d37`. The response file records both model revisions.

[Exploratory analysis of reported strength and option differences](strength.md)
