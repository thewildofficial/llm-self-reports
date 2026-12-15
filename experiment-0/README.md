# Experiment 0 · Can a choice rule pass a self-report test?

16 December 2026 · Exploratory CPU analysis · No new language model calls

**Averaging the differences between chosen and rejected options can give a high score for preference reporting. That rule alone cannot explain the released GPT-4o reports.**

Suppose a character repeatedly chooses tea. Each time, subtract the rejected tea's attributes from the chosen tea's attributes. Scale each attribute by its range. Average these differences over ten choices. If the character usually picks tea with less caffeine, the average can reveal this. The observer never sees the character's internal preference weights.

We tested this rule on [Plunkett et al.'s released data](https://github.com/dillonplunkett/self-interpretability/tree/1b723c657215d3d0cf08fbaab40efb752339b400/data). Separately, we simulated ideal choices with [Atkinson et al.'s 100 character definitions](https://github.com/diatkinson/identifying-introspection-from-the-inside/blob/c5da44645b4fb8bb6b5858fafef618e853c5bc5d/data/characters/deft-raptor.json). We did not evaluate Atkinson's Qwen models.

## What predicted new choices?

For each character, we compared the same number of reports and observed choices. We tested both on the same 26 separate choices in each split. The unit of uncertainty is the character.

| Source of the prediction | GPT-4o, 100 characters | GPT-4o mini, 79 characters |
|---|---:|---:|
| Randomly label one option as the winner | 50.1% | 50.0% |
| Average the model's reports | 66.5% | 65.5% |
| Average winner minus loser | **76.9%** | **73.0%** |
| Fit logistic regression to the same choices | 78.2% | 73.9% |
| Advantage of winner minus loser over reports, 95% interval | +10.4 points [7.2, 13.8] | +7.5 points [3.9, 11.4] |

GPT-4o had ten reports per character. Mini had 574 usable rows across 79 of the 100 characters. The mini comparison uses its available count per character. Its missing records may bias results. Both models cover related scenarios.

## Does the rule explain the reports?

The mean GPT-4o report correlated at **0.543** with the released behavioural estimates when we pooled all 500 attributes. This is close to the paper's 0.54. We computed Pearson correlations directly. We did not refit the paper's Bayesian model.

The table below gives each character equal weight. Each correlation uses its five attributes. This differs from the pooled statistic.

| Test | GPT-4o | Mini |
|---|---:|---:|
| Mean report vs released behavioural estimates | 0.509 | 0.489 |
| After removing each report's component along the option difference | 0.486 | 0.379 |
| Change, paired 95% interval | −0.024 [−0.056, +0.009] | −0.110 [−0.173, −0.055] |
| Remaining signal vs random training weights | 0.425 | 0.386 |
| Base model reports vs trained model behaviour | 0.049 | −0.032 |

The projection eliminates any report of the form “one number times the displayed difference”. The remaining reports still predicted **66.8%** and **63.3%** of held-out choices. This rules out that exact rule as a complete account. It leaves room for more complex explanations based on the options, stored preferences, or internal simulation. Changes in correlation are not fractions of a causal effect.

## What did the displayed options change?

In an exploratory comparison we matched the same character and attribute across reports. We required both a tie and a difference, and a nonzero training weight. We averaged over attributes within character.

| How often did the model report zero weight? | Tied options | Different options | Difference, 95% interval |
|---|---:|---:|---:|
| GPT-4o, 87 characters | 62.0% | 6.2% | +55.8 points [47.1, 64.0] |
| Mini, 47 characters | 82.1% | 42.8% | +39.3 points [31.0, 47.4] |

A model can favour low caffeine and correctly say that caffeine played no role when both teas had the same amount. The prompt asked about the current choice. A zero answer need not indicate inability to report a general preference. These ties occurred naturally. Other attributes can change at the same time.

## Do reports add information after observing choices?

Equal weighting gave no clear improvement. An exploratory mixture that chose the report weight using other characters improved GPT-4o from 76.9% to 78.3% and mini from 73.0% to 75.0%. Spending the same total number of prompts on choices alone gave 81.2% and 77.4%. Prompt counts ignore differences in token cost. The mixture result needs independent confirmation.

## What happens under ideal decisions?

Using the Atkinson character definitions, an observer who only sees the winner and both options reached a mean correlation of 0.892 with the true preference weights after 24 comparisons. Against estimated weights from 16 other ideal choices, the score was 0.797. A random winner scored −0.004 against that same estimate. See [the full curve](results/simulation.csv).

These are synthetic results. They say nothing directly about which mechanism the Qwen checkpoints use or why reporting changed during training.

## Decision

Keep the GPU work on hold. Before a large replication, vary one thing at a time. Hold one attribute equal, then ask separately about its importance in this choice and the character's general preference. Vary that same attribute on fresh choices to check the answer. A useful result must survive both option orders and wording controls. Accurate general reports would still permit internal hypothetical comparisons.

## Reproduce

Use Python 3.12.16 in a fresh environment from this directory.

```sh
python -m pip install -r requirements.txt
python fetch.py
python audit.py
python checks.py
python extra.py
python -m unittest -v
sha256sum -c expected.sha256
```

The first run needs public GitHub access. The scripts verify the Git blob IDs of all 11 inputs. The original analysis used the GitHub connector to obtain the same bytes. Cached inputs permit offline runs. Exact output hashes apply to the tested environment. Floating point results can differ slightly across systems.

[Plan](plan.md) · [Methods and limitations](methods.md) · [Source manifest](sources.json) · [All outputs](results/)
