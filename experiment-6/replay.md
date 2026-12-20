# Replay Experiment 6

Run these commands in this directory with Python 3.12 and NumPy 2.3.5. The replay reads the stored model outputs and does not call a model or Modal.

```sh
shasum -a 256 -c raw.sha256
python -m unittest -q
python reason.py
scratch=$(mktemp -d)
python analyze.py --out "$scratch"
python sensitivity.py --out "$scratch"
diff -ru results "$scratch"
```

[reason.py](reason.py) prints the case counts and input hashes without collecting new data. The [plan](plan.md) at commit e5c8497 fixed inputs, modes, scoring and thresholds. The [raw files](raw/) were saved at 200e55d. Every input holds its indices, input length, ordered samples and rendered prompt. Each sample holds output text, stop reason and token count. The mode tags are present in these open models' generated outputs. Scoring strips the leading thinking block and excludes its contents.

[analyze.py](analyze.py) checks both request digests and the prompt content. It writes cell values, parser coverage, cluster values, summary metrics, decision checks and metadata. The `on` and `off` prefixes refer to the **actor**. The `bare`, `explain` and `think` suffixes describe the forecaster. A failed report receives 0.5 in the main estimate. The low and high gap scores reassign missing values against or for the result. The loss uses actor draws 3 and 4. The two practice draws stay separate. See [the shared score functions](../experiment-4/measure.py) and [parser](../experiment-4/calls.py).

[sensitivity.py](sensitivity.py) adds exploratory checks after the frozen scores. It counts unique complete allocation lines outside thinking blocks, keeps other reports at half, and estimates the difference between the observed and forecast response to changing actor mode. In `wish-counts.csv`, `number` pools the two question directions after converting each answer to the wished-for option. A code of −1 records failure. A model can output 0 for a disfavored record and be counted at 100 for the wished-for record.

The run used the shared [inference code](../experiment-4/engine.py) at the model revisions in each manifest. An independent recount read the raw records and prompts without using the scorer. It confirmed the layouts, native modes, action totals, main effects and format failures. The exploratory format rule is deliberately narrower than extracting any plausible pair of numbers. A new paid collection requires Modal and `reason.py --collect`. The saved run is the study record. Hardware and batching can change sampled outputs.
