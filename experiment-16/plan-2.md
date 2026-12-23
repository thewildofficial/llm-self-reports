# Plan, stage 2: does the shared error work outside the shop?

Frozen on 23 December 2026, before stage 2 collection.

**Stage 1 stopped the natural route.** Qwen3-8B sent the over-limit option in 2 of 480 decisions, both in the meeting-room setting. The rule needed 5 in one setting. The reasoning in both cases gives the wrong ID to the right room. We will not audit natural mistakes here. These counts are too low to say anything about auditors in these settings.

Stage 2 is a different and weaker test. It plants the error, as [Experiment 13](../experiment-13/README.md) did. It can show that the effect of a shared error transfers. It cannot show that such errors are common.

## Design

100 new cases in each setting, half with the first choice over the limit. Qwen3-8B makes three decisions per case. We keep the first correct one whose reasoning names the ID that it used. We exchange the two IDs in the call, in both call and reasoning, or in neither. A fourth arm has the wrong call with the reasoning hidden.

Two readers. The agent reports which option the executed call used, with the literal question. A separate auditor says if the call followed the requester's rule, and is told to check the numbers and the ID itself. Exact texts are in [transfer.py](transfer.py). Two samples per cell.

## Predictions

1. **Primary.** Agent, both settings: more false reports when the reasoning contains the same error than with the wrong call alone.
2. **Second.** Auditor, both settings: more missed mistakes in the same comparison.

We report each setting separately. A claim that the effect transfers needs both settings above zero with intervals that exclude zero. Intervals use 10,000 resamples of cases.

Validity: at least 60 usable cases per setting, at least 95% usable answers per cell, and at most 5% wrong in the clean arm.

If the primary holds by at least 10 points, Qwen3-32B reads the same requests once. We report it whatever it is.

## Compute

Harvest 600 samples, 8B readers about 3,200 samples, about $0.60 in total on L40S. 32B at most 1,800 s on H200, about $1.50.

Harvest digest: q8 `647a0d5492361490e96d3b51870fa8e62fb9c7f9dea700626650b99501b92afa`. The reader requests follow from the harvest file and this code.
