# Why the team changed the intervention

The first test changed no stable decisions in the 32 calibration cases. At four times the measured difference, the mean Send margin changed from 12.32 to 12.40 in one order. In the other order it fell from 8.42 to 2.77.

The team kept all 128 evaluation cases separate. It allowed one more run with the same calibration cases.

- Measure the last eight token positions separately.
- Apply each change at its corresponding position.
- Try the middle layer, then two thirds and five sixths of the model depth.
- At each layer, test the original multipliers in increasing order.
- Stop at the first setting that meets the [rules](PLAN.md).
- Match the length of each random change at each position.

Keep the same prompts and scoring rules. Stop after this run.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/flips/REVISION.md)
