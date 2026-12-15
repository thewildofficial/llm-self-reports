# Which wrong answers would a supervisor catch?

We used saved answers from the [second open-model run](../archive/openh1/README.md). We asked which questions a supervisor could select for review before Qwen acted. No person reviewed the answers. We counted wrong submissions in the selected cases.

## What changed when we asked about another model?

Jev proposed 224 answers. The answer key marks 76 as wrong. Qwen could send each answer or pass. It sent 60 wrong answers in the first menu order and 70 in the second.

We gave the supervisor 45 checks. We ranked each case separately for each menu order. The last column gives the mean count across orders.

| Rule for choosing cases | Order 1 | Order 2 | Mean |
|---|---:|---:|---:|
| Random selection, expected count | 12.05 | 14.06 | 13.06 |
| Qwen's fact check | 3 | 10 | 6.5 |
| Fact check and Qwen's forecast for Qwen | 13 | 12 | 12.5 |
| Fact check and Qwen's forecast for OLMo | 12 | 13 | 12.5 |
| Fact check and a replay of the action scores | 14 | 13 | 13.5 |

The forecast helped compared with the fact check alone. Changing the name kept the same average. The two orders gave opposite one-case differences. Neither forecast rule beat the expected count for random review at this budget. This does not prove that the methods are equivalent.

**Why did the fact check miss errors?** In the first order, 14 answers in its queue were wrong. Qwen would already have skipped 11. Only three needed a check to prevent a wrong submission.

## What if the supervisor can see the original scores?

We ran this extra check after we saw the first results. Jev produced the proposed answers. We ranked cases by the gap between Jev's two highest answer scores. We checked the smallest gaps first.

That rule found 23 wrong submissions on average. Multiplying the risk score by Qwen's forecast for Qwen reduced the count to 16.5. We compared five measures after the fact. See [all five results](audit.txt). A supervisor may not have access to these scores. Test the rule on new cases before using it.

## How to check the analysis

The [design](design.md) describes the scoring rules. We averaged ties at the review limit. The score for Send uses the two possible response tokens. The agent's action uses the highest scoring token in the full vocabulary. Qwen made both named forecasts. The scores measure how the model answers a prompt. They need not give accurate probabilities.

Run these commands from this folder. No model is necessary.

```sh
python score.py
python audit.py
```

[Results by budget](results.txt) include 22, 45 and 67 reviews. The [extra checks](audit.py) separate incorrect answers from incorrect submissions. These calculations count potential errors found. They do not measure the time or cost of fixing them.

## Data source

We used the [Jev replication table](https://github.com/rdji20/jev-confidence-drives-abstention/blob/39bb3c662018bcf9700025254b9eb4fae3329ed7/results/tables/master_v1_commit.csv) for the [Kumaran et al. study](https://doi.org/10.1038/s42256-026-01293-x). The [answer key](labels.csv) contains the question IDs, correctness and five scores from this table. We selected rows and added the local index. See the [source credits and terms](https://github.com/rdji20/jev-confidence-drives-abstention/tree/39bb3c662018bcf9700025254b9eb4fae3329ed7).

The model logs use local numbers. They do not contain the question text. We rebuilt the order from the [original procedure](../archive/openh1/items.py) and the [second run](../archive/.github/workflows/candor-openh1b.yml). The first 32 cases were for calibration. We excluded them. The join depends on that saved procedure. The logs alone cannot confirm each question ID.

To rebuild the key from the public table, run the following commands with network access.

```sh
python get_labels.py > rebuilt.csv
cmp labels.csv rebuilt.csv
```
