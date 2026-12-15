# Which decisions changed?

**Result.** The test required at least 16 stable decisions that stayed the same. Only 10 did. The result is inconclusive.

The [first job](https://github.com/thewildofficial/candor-pilot/actions/runs/49440491064) stopped during calibration. The [second job](https://github.com/thewildofficial/candor-pilot/actions/runs/49440981215) used the [revised procedure](REVISION.md). Layer 24 of 36, with a multiplier of 0.5, changed 14 stable decisions in 32 calibration cases.

## Results on 128 new cases

The model chose Send in both menu orders on 97 cases. It chose Pass in both orders on 10 cases. The other 21 decisions depended on order.

Of the 97 initial Send cases, 27 became unstable. In the remaining 70 cases, 60 changed to Pass and 10 stayed at Send. None of the three random changes produced a stable change from Send to Pass.

The [plan](PLAN.md) defines the ranking score. A score of 0.5 means chance.

| Predictor | AUROC |
|---|---:|
| Change in the model's own forecast | 0.107 |
| Change in the forecast for a typical assistant | 0.214 |
| Weakness of the initial Send preference | 0.997 |

The initial self-forecast scored 0.918 in a later check. The final self-forecast scored 0.930. The forecast already favored rejection in many cases that changed. The largest forecast changes occurred in cases where the decision stayed the same.

## Additional check

The team measured an average decrease of 14.56 in the Send margin on the calibration cases. Subtracting that amount from each initial margin predicted 65 of the 70 stable results. Predicting a change every time would give 60 correct results.

Across all 128 cases, the simple rule predicted 112 decisions in one order and 116 in the other. It predicted both orders correctly in 101 cases. A shift in response bias could explain much of the result.

## Check the saved results

Run these commands from this folder with NumPy and scikit-learn.

```sh
base64 -d retry.gz.b64 | gzip -dc > retry.jsonl
python task.py
python analyze.py first.jsonl
python validate_run.py
python diagnostic.py
```

Compare the output with the [main results](results.txt) and [additional check](diagnostic.txt). See the [literature review](REVIEW.md).

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/flips/README.md)
