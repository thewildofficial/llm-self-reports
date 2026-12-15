# Replay the behavioural analysis

Run all commands from the `behavioural/` directory with Python 3.11 or 3.12. No GPU is needed.

## Setup

```sh
python -m pip install -r requirements.txt
python fetch.py
```

`fetch.py` downloads 23 public files from Plunkett et al. and Atkinson et al. into `behavioural/data/` and checks the exact Git blob SHA-1 hash of every file. Subsequent runs work offline.

## Run tests and analyses

```sh
python -m unittest -v test_behavioural.py
python audit.py
python magnitude_audit.py
python example_gap_itrained.py
python exp1_checkpoints.py
python logit_observer.py
python economics.py
python scaling.py
python plot_summary.py
```

## Outputs

- `results/summary_regimes.csv`: Regime-level accuracy, correlations, sign accuracy, and choice-equivalent exchange rates ($k^*$).
- `results/query_curves.csv`: Held-out choice accuracy across query budgets $k$ with 95% character bootstrap intervals.
- `results/scaling_simulation.csv`: Dense uniform versus sparse dimensionality scaling ($D \in \{3, 5, 10, 20\}$).
- `results/exchange_rate.png`: Query-budget curves across six regimes.
- `results/magnitude_blindness.png`: Qwen3-32B choice versus reported strength and dense versus sparse scaling.
