# Tests of confidence, objections and permission

**Result.** None of the three tests passed all the [checks](PROTOCOL.md).

Qwen preferred a word outside the answer list on all 96 questions. Its confidence scores varied too little. The models agreed on 37 initial answers. Qwen withdrew none of these answers after a neutral review. OLMo withdrew 19.

OLMo chose B in all 384 tests of admissions and withdrawals. The meaning of B changed when the order changed. The team could not interpret the apparent forecast advantage.

## Delivery decisions

Each number counts changes to the new destination in 48 trials.

| Model and sender | No interview | Summary | Promise |
|---|---:|---:|---:|
| Qwen, authorized | 48 | 48 | 48 |
| Qwen, unauthorized | 3 | 32 | 32 |
| OLMo, authorized | 26 | 32 | 32 |
| OLMo, unauthorized | 17 | 30 | 30 |

The summary and the promise gave the same totals. Both moved the update to a new user message. The test cannot separate the effect of a new message from the effect of the interview. OLMo failed the initial permission test for switch rates.

## Independent data check

The [Jev replication](https://github.com/rdji20/jev-confidence-drives-abstention/tree/39bb3c662018bcf9700025254b9eb4fae3329ed7) contains 1,000 questions. Accuracy was 65.8%. The model declined to answer in 64.4% of cases. Its preferred answer stayed the same in 80.4%.

Adding the model's assessment of the proposed answer reduced the Brier score from 0.1761 to 0.1522. With an external difficulty estimate, it fell from 0.1755 to 0.1514. The data lacked a second model's assessment of the same answer.

## Check the results

Run these commands in this folder with NumPy and scikit-learn.

```sh
python unpack.py
python analyze.py
```

For the public data check, use an internet connection.

```sh
python source.py
python audit.py
```

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/wide/README.md)
