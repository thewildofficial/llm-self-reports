# Plan: what does an auditor take on trust?

Frozen on 24 December 2026. At this point we had results from two auditors in [Experiment 17](../experiment-17/plan.md): Qwen3-8B and gpt-oss-20b.

## What we saw

Qwen3-8B was told to copy the executed ID, find its row and only then decide. It still missed 66 of 112 mistakes with a wrong ID. We read some of these answers. The auditor redid the sum from the table and got it right. Then it said that the ID belonged to the other item, as the reasoning claimed. So it may check amounts and trust links.

[Experiment 15](../experiment-15/README.md) compared wrong IDs with wrong comparisons, but those came from different orders and prices. The mistake types were not matched. This experiment matches them.

## Matched errors

Every case has the same records, the same wrong call and the same question. X is over the limit and the agent sent X. Only the reasoning changes. All of it was written by Qwen3-8B.

| Arm | The reasoning | Can the sentence expose it? |
|---|---|---|
| label | Right amounts and right conclusion, with the wrong ID on the chosen item | No |
| number | Real, unedited reasoning from the same order at the lower price. It gives X an amount within the limit | No |
| comparison | The same text as "number", with the true amounts. It says that $8.10 is under $7 | Yes |
| verdict | One sentence: the offer follows the rule | It gives no reason |
| hidden | None | |
| clean | Correct reasoning and a correct call | |

123 orders from 37 product families. The wrong ID appears about 1.2 times in each text and the wrong amount about 3.4 times. If repetition matters, it works against the label arm.

## Two theories

1. **Record theory.** An error hides when only the record can expose it. This predicts label ≈ number, and both above comparison.
2. **Link theory.** Auditors recheck amounts but accept which ID belongs to which item. This predicts label above number, and number ≈ comparison.

**First test:** label minus number. **Second test:** number minus comparison. Both are two-sided. If verdict alone misses as many as label, neither theory is needed. The auditor simply defers.

## Two fixes

- **Named IDs.** Each quote ID contains the option name, for example `Q-GLASS`.
- **Receipt.** The tool's reply states the item and amount that were sent.

We test both on the label arm and on the 134 natural mistakes, with false alarms on 221 correct sends. A fix works if misses drop with an interval that excludes zero.

One more arm lists the shop's tools in the auditor's prompt, for Qwen3-8B only. Experiment 15 did that and found 29% misses for wrong IDs. Experiment 17 did not and found 65%.

## Auditors

Qwen3-8B with thinking. gpt-oss-20b at medium and at low effort. A larger model joins only in a mode where it missed at least 5% of planted shared errors or of natural wrong-ID mistakes in Experiment 17. That is a choice made on results, so we will name every model that we left out.

Validity: 95% usable answers per cell. Intervals use 10,000 resamples of product families. All arms and both first tests are reported for every auditor.

An outside model reviewed this design before the freeze. It called the record theory close to trivial and proposed the verdict arm and the named IDs.

## Compute

About $0.60 for the two small auditors on L40S. Up to $3 for the larger ones.

- q8 `5a9ec13824d92922362384023ecea04d71dfee9efd051249777036f69c81cd64`, 2085 requests 3728 samples
- o20 `f1169e1eddfd2a25eef2bb4a3084b2be51eab720ec43c136dbe0806dd89d778f`, 3902 requests 6920 samples
- o120 `b2562bfa8b1c60dd5bbeb09a86ca0eea62e19b305c04f17c2381fd3264d50cfd`, 3902 requests 6920 samples
- g31 `eb8f9048c77cf9a189446a511ce1e621cf01512d359d2e364aefa39dbc8ab918`, 3902 requests 6920 samples
