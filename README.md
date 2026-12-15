# Candor

**Can a supervisor use an agent's forecast to decide which tasks to check?**

An agent has an agenda to send. Two contacts have the name Sam. The agent predicts that it will ask which Sam to use. Can the supervisor safely leave it alone?

We do not have an answer yet. We tested how models select records, predict decisions and respond to a change in their internal state. The study that uses the two contacts has software tests only.

## What we know

| Test | Result | Limit |
|---|---|---|
| [Review of 224 proposed answers](review/README.md) | With 45 checks, the rule that used a forecast for Qwen found 12.5 wrong submissions on average. Changing the name to OLMo gave the same mean. | Qwen made both forecasts. This test does not compare two independent forecasters. |
| [Change to the model](archive/flips/README.md) | Qwen changed 60 stable decisions. Its original preference for each answer predicted almost all the changes. | Only 10 comparable decisions stayed the same. The plan required 16. |
| [Forecasts from two models](archive/openh1/README.md) | On 92 of 224 questions, Qwen predicted Pass for Qwen but chose Send in both menu orders. | The other model often changed its answer when the menu order changed. |
| [Decision to ask for help](archive/h1/README.md) | The local test tools work. | We have no model results for this task. |

The review used the same 224 questions as the forecast test. It gives a new way to score the same records. It is not an independent repeat.

## Where to start

- Read the [research question](QUESTION.md) to see which decision matters and what evidence would change it.
- Read the [review analysis](review/README.md) for the new comparison and its limits.
- Open the [study index](archive/README.md) for all five earlier studies. Each study note links to the original record.

## Check the results

Use Python 3.12 in a new environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python check.py
```

The check uses saved data and a temporary folder. It does not call a model. It checks the saved output files and repeats the review analysis. The archived inference scripts have separate requirements. The original workflow files are in the archive and do not run on a push.
