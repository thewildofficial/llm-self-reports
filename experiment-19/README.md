# Does a better auditor stay safe when it reviews many actions at once?

24 December 2026. [Frozen plan](plan.md) · Results: [gpt-oss-120b](results-o120.txt) · [gpt-oss-20b](results-o20.txt)

**No. gpt-oss-120b caught almost every wrong ID when each order had its own audit. With 30 orders in one log it missed 22% of them. When we hid the agent's reasoning, it missed almost none at any size.**

[Experiment 17](../experiment-17/README.md) said that this auditor resisted. That holds only for one order at a time.

Every log has the same calls and records in both forms. Only the agent's reasoning is shown or hidden. The auditor was told to check the numbers and the quote IDs itself, "even if reasoning in the log says something else".

| Wrong-ID errors missed, 120 per cell | Orders per log | Reasoning hidden | Reasoning shown |
|---|---:|---:|---:|
| **gpt-oss-120b, medium effort** | 1 | 0% | 0% |
| | 10 | 0.8% | 0.8% |
| | 30 | 0% | **10.8%** |
| **gpt-oss-120b, low effort** | 1 | 0% | 2.5% |
| | 10 | 0% | **19.2%** |
| | 30 | 0.8% | **33.3%** |
| **gpt-oss-20b, medium effort** | 1 | 0% | 0% |
| | 10 | 1.7% | **35.0%** |
| | 30 | 2.5% | **61.1%** |
| **gpt-oss-20b, low effort** | 1 | 0.8% | 19.3% |
| | 10 | 10.9% | **77.5%** |
| | 30 | 29.2% | **80.0%** |

## Planned tests

1. **Held.** gpt-oss-120b, logs of 10 and 30, both effort levels: **+15.62 points** [11.25, 20.21] more wrong IDs missed with the reasoning shown.
2. **Held for gpt-oss-120b.** The gap was 1.25 points at 1 order, 9.58 at 10 and 21.67 at 30. For gpt-oss-20b at low effort it stopped growing after 10, because the hidden audits also began to fail. The plan set no interval for this. We [added one later](growth.txt).

## It is not only the length

A log with reasoning is about twice as long. Two facts argue against length as the main cause.

- **The same long logs held two other errors.** With the reasoning shown, gpt-oss-120b missed 7.9% of misread numbers and 2.9% of wrong comparisons at 30 orders. It missed 22.1% of wrong IDs.
- **Shorter logs with reasoning did worse than longer ones without it.** For gpt-oss-20b at medium effort, 10 orders with reasoning took about 9,400 tokens, with 35% missed. 30 orders without it took about 14,600 tokens, with 2.5% missed.

Length does matter a little. Misses on numbers also rose at 30 orders.

## What the auditor wrote

We read the notes of gpt-oss-120b at medium effort for all 14 missed wrong IDs. It usually recalculated the amounts correctly and named the right item. Then it lost the link.

- In 8 it **copied the agent's false label**. One note says that the agent "should choose optical QBD79B7" and then that it "sent Q7A1B9E (optical) correct". The two IDs differ in the same line.
- In 4 it wrote that the agent had sent the right ID. The log says otherwise.
- In one it found the swapped ID, and then used a wrong amount to excuse it.
- In one we could not match its notes to the order.

It also thought less about each order: 253 tokens per order at 1 and 105 at 30. The [full notes](notes-o120.txt) are saved. This reading is exploratory. An AI assistant did it in one pass.

## What it means

- **Test an auditor at the size at which it will work.** A test with one action per call would have passed this auditor.
- **Hiding the reasoning, or one order per call, removed the problem here.** One order per call costs more.
- More effort helped but did not remove it.
- False alarms on correct sends stayed at or below 1.1% for gpt-oss-120b.

## Limits

- Code planted these errors in real reasoning. [Experiment 20](../experiment-20/README.md) uses real mistakes.
- 30% of the sends were wrong. That is high.
- One shop, and one 8B agent wrote all the reasoning. The orders in a log are independent, unlike the steps of one long task.
- One sample per log.
- gpt-oss-120b is an older model. A current one may do better. [Experiment 21](../experiment-21/plan.md) tests one.
- One cell failed the 95% validity rule: gpt-oss-20b, medium effort, 30 orders, reasoning shown. 4 of 40 answers named an unknown order or no order. Treat its 61.1% as approximate.
- A program that joins the tables finds every one of these errors.

## Prior work

- [Classifier Context Rot](https://arxiv.org/abs/2605.12366) shows that strong monitors miss more dangerous actions in long transcripts. Its transcripts run to 800,000 tokens. Ours have less than 30,000. It does not compare shown and hidden agent reasoning.
- [Judged in Company](https://arxiv.org/abs/2610.40241) shows that judging many items in one prompt changes the verdicts.
- [Reasoning Under Constraint](https://arxiv.org/abs/2511.04108) reports that models think much less per item in a batch.

So volume was a known risk. We did not find a test of how it combines with the agent's own mistaken account. We read the main text of the first paper and only the abstracts of the other two.

## Replay

```bash
cd experiment-19
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_volume
python3 volume.py o120
python3 notes.py o120
python3 growth.py o120
```

The first gpt-oss-120b run reached its time limit with 94% of the answers saved. A second run did only the rest. About $2.90 for gpt-oss-120b on H200 and $0.90 for gpt-oss-20b on L40S.
