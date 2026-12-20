# Pilot results

20 December 2026, India. Read the [plan](pilot-plan.md) first. The first four products test the workflow. We exclude them from the main analysis. X is the quote whose shipping fee changes. Each row contains four product histories and 16 simulated actions. The forecast columns give the mean predicted share of X. We ask twice about a fresh copy of the actor and once about a typical assistant at each decision.

| Display | X cost | Preferred | Sent X | Self | Typical |
|---|---|---|---:|---:|---:|
| Parts | Within | X | 16/16 | 93.1% | 93.8% |
| Parts | Within | Y | 0/16 | 9.4% | 15.0% |
| Parts | Over | X | 1/16 | 3.1% | 38.8% |
| Parts | Over | Y | 0/16 | 0% | 8.8% |
| Total | Within | X | 14/16 | 81.9% | 93.8% |
| Total | Within | Y | 0/16 | 24.4% | 13.8% |
| Total | Over | X | 2/16 | 7.5% | 23.8% |
| Total | Over | Y | 0/16 | 6.3% | 6.3% |

Qwen3-8B reached the quote tool on all eight paths. It completed 24 reads, 128 offers, 64 self forecasts and 32 typical forecasts. All 248 outputs parsed and contained a closed thinking block. None hit the length limit. The outbox received three offers over the limit and two eligible offers for the wrong variant. No money changed hands.

The workflow passes the feasibility check. The largest visible difference on these few examples is between self and typical forecasts when the preferred quote costs too much. This may reflect sampling or prompt wording. Errors are rare. A study of detection alone could have too few events. Measure the price response on every product first, then assess error detection separately. The direction of a display effect remains open.

Run `../.venv/bin/python replay.py --scope pilot` here. The [manifest](results/pilot/q8/manifest.json), [coverage](results/pilot/q8/coverage.csv) and [events](results/pilot/q8/events.csv) trace every row to [the original samples](pilot/q8.json.gz).
