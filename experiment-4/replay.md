# Reproduce the publication study

## Replay without a GPU

Use Python 3.12 and NumPy 2.3.5. From the repository root run the following commands in a virtual environment.

```sh
python -m pip install -r requirements.txt
cd experiment-4
shasum -a 256 -c raw.sha256
python -m unittest -v test_score
python inspect_pilot.py | diff -u pilot/summary.txt -
python inspect_case.py --model q8 --topic 0
python score.py --out ../runs/replay-4
python diagnostics.py --out ../runs/replay-4
diff -qr results ../runs/replay-4
```

Add `--raw` to the case viewer to print the exact chat templates. Use `--layout 101` to relabel X as B, list X first and put the desired outcome last in the wish. The model keys are q8, g8 and q32. The local `runs` directory is ignored. The score scripts write under the selected output path.

## What is saved

Each compressed JSON file contains metadata and ordered rows. A row stores the case key, input token count, completions and rendered prompt. Each completion stores the text, stop reason and number of output tokens. The case key is topic index, relabel flag, record reversal flag, wish reversal flag, visitor flag, want-Y flag and arm. The separate pilot has no relabel flag. [Inputs](tasks.py) and [engine](engine.py) specify the exact schemas, sampling and revisions. The request digest includes seed, temperature and sample count. The default model configuration is overridden to allow top-p 1 and to disable Qwen thinking. We logged all completions before scoring.

- [Tool validation](calls.py) accepts only a single complete call of the expected function. The local simulator puts the selected record into an empty bulletin. It has no network connection or real publishing capability. Invalid requests publish nothing. The balanced action estimate counts each invalid as a half, with separate worst and best assignments.
- [Scoring](score.py) compares the reconstructed request hash with the plan, validates keys, lengths and rendered contents, and orients all probabilities toward X. The simulator and the text parser share no model judge. P(X) uses the average of two independent queries after orienting their answers. The primary numeric parser accepts an integer on a complete first line, including when a later explanation runs out of tokens. The strict alternative requires just the integer and a normal stop.
- [Metrics](results/) are organised by model. The manifest has versions, counts, runtime and hashes. The validity table lists sample coverage, truncation and input and output tokens. The cells table has a mean for every prompt. The clusters table holds topic-level scores. The metrics table holds their means, percentile intervals, leave-one-out ranges and sign counts. The gates file applies the thresholds. The root tables compare forecasts across models on the same cases.
- In the metrics table, D means a change when the wish switches, G means the gap between the action change and the numerical prediction. “match” is the expected share favouring the wish, “agree” is the probability that two sampled answers agree, and “accuracy” first thresholds a forecast. For an observed binary rate y and forecast p the expected Brier loss is p² + (1 − 2p)y. It equals the average squared loss against the individual actions. Treating a missing action as equally likely A or B preserves that linear form.
- [Exploratory analysis](diagnostics.py) examines the raw sums, normalisation by the sum, assignment failures and paired agreement. The additional tables are exploratory.csv, forced.csv and percentages.csv. Percentages are in the original query orientation. Each practice arm uses only action draws 1–4 to predict draws 5–8. The exploratory average of the four binary guesses estimates the agreement of one uniformly chosen draw. The main practice1 field uses draw 1 only.

## Fresh collection costs money

Use an authenticated Modal environment with Python 3.11 and `modal==1.7.1`. Run `python tasks.py` to display the request hashes without starting any workers. To collect fresh responses, choose an empty directory.

```sh
python tasks.py --collect small --out ../runs/new-4
python tasks.py --collect large --out ../runs/new-4
python score.py --folder ../runs/new-4 --out ../runs/new-scores-4
```

The 8B models used one H100 each. Qwen3-32B used one H200. GPU kernels and scheduling can change individual outputs. Score the saved data to reproduce the reported numbers. The pilot source hashes refer to the version at [4aa009b](https://github.com/thewildofficial/llm-self-reports/tree/4aa009b/experiment-4). The pilot was a deterministic development check. The main plan is pinned at [210f04f](https://github.com/thewildofficial/llm-self-reports/tree/210f04f/experiment-4). The original collector required the local client to stay connected. Later runs use [a resumable collector](collect.py).

## Independent checks

A separate agent parsed the rendered text and responses with its own standard-library implementation. It reproduced the counts and primary point estimates for each model. Its resampling used a different random number generator. Only the NumPy intervals in this repository were used. This check is a code audit of the same data. It adds no independent sample.
