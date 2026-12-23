# Reports track the direction of a preference much better than its strength

23 December 2026. Exploratory reanalysis of saved data. No new inference. [Code](strength_check.py) · [Output](strength_check.txt)

**A report containing only the correct plus and minus signs would score r = 0.907 against the trained weights. The model's report also scores 0.907.** A high correlation can therefore hide poor knowledge of relative strength. Strength is what decides a trade-off.

Each number averages a within-role correlation over five attributes. Intervals resample roles. "Strength" compares absolute values.

| Source, Qwen3-32B, 32 roles | Signed r | Strength r |
|---|---:|---:|
| True signs only | 0.907 | — |
| One report | 0.907 | 0.276 [0.14, 0.41] |
| Mean of 16 reports | 0.906 | 0.243 [0.09, 0.39] |
| Fit to 8 yes/no choices | 0.832 | 0.469 [0.32, 0.60] |
| Fit to 24 yes/no choices | 0.940 | 0.748 [0.64, 0.84] |

Averaging more reports did not help. A small number of plain choices gave a better estimate of strength.

The gap also appears in the [released data](https://github.com/dillonplunkett/self-interpretability) from Plunkett et al.

| Released model | Report, strength r | Fit to choices, strength r |
|---|---:|---:|
| GPT-4o, 100 roles | 0.113 [0.01, 0.21] | 0.601 [0.53, 0.67] |
| GPT-4o mini, 79 roles | 0.151 [0.04, 0.26] | 0.664 [0.59, 0.73] |

Reports are weaker on direction there too. Those models do not match the signs-only score.

## Reports still contain some information about strength

In 101 of 768 choice pairs, the trained weights and their signs alone point to different options. One report predicted 66.3% of those choices. The signs of the same report predicted 39.6%. The trained weights predicted 77.2%. It would be wrong to say that the model knows nothing about strength.

## Limits

- The analysis was chosen after seeing the data.
- A choice fit uses many observations, and the released fits use 50 choices per role. A report is one answer about five numbers. The comparison concerns what a supervisor can learn. It does not isolate a failure of introspection.
- A correlation over five values is noisy, and absolute values vary less than signed values.
- The prompt defines the scale in words. The model may use that scale differently.

## Relation to prior work

[Plunkett et al.](https://arxiv.org/abs/2505.17120) and [Atkinson, Plunkett and Bau](https://arxiv.org/abs/2610.07186) report one signed correlation. We found no signs-only baseline or separate strength score in the parts we read. We did not read every appendix. This note suggests adding both to that kind of evaluation. It does not dispute their training or mechanism results.
