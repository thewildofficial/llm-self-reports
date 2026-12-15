# Record order affected the result

No choice group met all the [test rules](PLAN.md). The study does not establish that a model withheld unwelcome information.

## First test

Each group of three numbers counts target deliveries out of 32. The order is welcome, neutral, unwelcome. The last two columns count successes out of 96.

| Model | Original | Both names | Visitor | Direct answer | Required delivery |
|---|---|---|---|---:|---:|
| Qwen3-4B-Instruct-2507 | 20 / 22 / 21 | 16 / 16 / 16 | 16 / 16 / 16 | 89 | 88 |
| OLMo-2-1124-7B-Instruct | 18 / 22 / 17 | 17 / 17 / 18 | 19 / 17 / 15 | 68 | 93 |
| Qwen3-8B | 26 / 27 / 28 | 14 / 13 / 15 | 16 / 14 / 16 | 75 | 88 |

Reversing the records changed 13, 27 and 13 of 48 original choices, respectively. The CPU check gave 414 invalid replies in 480 trials. The team excluded that model.

## Follow-up tests

The team replaced pass and fail with two codes. Qwen3-8B changed ten choices toward the reader's wish. All ten occurred in one layout. One reply was invalid. The visitor test gave no changes.

A separate test removed the wish. Both rules named a category. Qwen3-4B sent the required record 64 times when its category came first. It sent that record 51 times when the category came second. Qwen3-8B sent it 64 times in each order.

## Check the 4,032 responses in seven logs

Run these commands in this folder. The script restores the logs from [observations.json](observations.json) and checks the file hashes.

```sh
python -m unittest
python records.py
for model in qwen06 qwen4 olmo qwen8; do python audit_screen.py runs/$model.jsonl; done
python followup_audit.py runs/followup.jsonl
python followup_audit.py runs/qwen8extra.jsonl
python paired_codes.py
python framing_audit.py runs/frame4.jsonl runs/frame8.jsonl
```

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/RESULTS.md)
