# Reproduce the comparison

Use Python 3.11 and NumPy 2.3.5. From the repository root, run the following commands. The first line verifies or downloads all Experiment 0 inputs. Only the released role file is needed here.

```sh
(cd experiment-0 && python fetch.py)
cd experiment-2
python design.py
python test_score.py
python score.py
python diagnose.py
```

The analysis runs offline once the inputs are present. It writes roles.csv. See [the plan](plan.md) for criteria and [the workflow](../.github/workflows/range.yml) for the inference environment. Running run.py in a fresh copy with Modal credentials uses paid compute. It overwrites responses.json. No retraining is needed.

## How to read the files

- [design.py](design.py) generates the complete prompt sequence. It uses the decision prompt and chat prefix from [Atkinson et al.](https://github.com/diatkinson/identifying-introspection-from-the-inside/blob/c5da44645b4fb8bb6b5858fafef618e853c5bc5d/src/introspection/characters.py). The report prompts are new. The script checks the original Git blob hash and excludes the 20 earlier roles.
- [run.py](run.py) pins the public base model and [adapter](https://huggingface.co/datkinson/identifying-introspection). We kept BF16, greedy decoding, batches of 40 and an H200 to match the earlier pilot. We measured peak allocated tensor memory. This does not include every GPU allocation. We did not benchmark other GPUs.
- [responses.json](responses.json) stores choices as pairs of A minus B logit and total A/B probability mass. Reports are strings with the initial JSON prefix. Read the entries under 3000 in the order of design.questions(). Each role has 56 choice prompts, one report without an example and 48 reports with examples.
- [score.py](score.py) calculates the planned contrast and diagnostics. The table of individual conditions averages valid reports per role. The main comparison uses only matched pairs. The bootstrap retains the number of contributing roles in each group. The columns in [roles.csv](roles.csv) use the names from this script. Positive accuracy differences favour the large gap. Positive flip rates count the fraction of forecasts that change to the opposite sign, as a percentage.
- [diagnose.py](diagnose.py) adds exploratory checks. In the missing-data bounds each absent weight can have any magnitude from 0 to 100. Hybrid forecasts replace either the selected weight or the other four. These effects need not add. An order check compares forecasts after the example options exchange places. Complete quartets require valid reports at both orders and both gaps for the same role and background.
- [test_score.py](test_score.py) checks an artificial model with a fixed full-range report and a known change in local reports. It also checks malformed responses.

## Interpretation

A weight for a fixed change from minimum to maximum has the same reference range in each question. A weight for a difference between two particular options can reasonably change with the size of that difference. See [The benefits of global scaling in multi-criteria decision analysis](https://www.cambridge.org/core/journals/judgment-and-decision-making/article/benefits-of-global-scaling-in-multicriteria-decision-analysis/9D620EE59ACE9B57AC4D1EEC7325EE22). The local prompt explicitly says to give zero for a tie. It serves as a control for instruction following. The primary comparison excludes ties.

The [original study](https://arxiv.org/html/2610.07186v1) averages reports across many examples. Our main test compares single prompts within roles. The choice scores here refer to predictions from a linear rule applied to reported weights. The model never sees its own reports when making the test choices. Changes in forecast accuracy do not show that a report changed the model's behaviour.
