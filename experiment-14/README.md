# An auditor caught bad arithmetic and believed wrong labels

23 December 2026. Pilot, Qwen3-8B. [Frozen plan](plan.md) · [All cells](results-q8.txt) · [Every case](split.txt)

**The planned difference is unresolved.** A second model audited the agent's own unedited mistakes. For orders where the preferred item fit but the other was sent, it missed 13.04 points more with the reasoning shown than with unrelated text [−3.45, 33.33].

**After scoring we saw why. The type of mistake decides the result.** The auditor was told to check the numbers and the quote ID itself, even if the reasoning said something else.

| Missed mistakes | Cases (orders) | Reasoning hidden | Shown | Unrelated text |
|---|---:|---:|---:|---:|
| **Reasoning attaches the wrong quote ID to an item** | 14 (7) | 6/56 | **40/56** | 3/56 |
| Other mistakes, mostly a wrong comparison | 27 (18) | 6/108 | 9/108 | 5/108 |

A wrong comparison is a claim such as "$15.75, which is over the $16 limit". The auditor redid that arithmetic. It did not redo the lookup.

This split is exploratory. We assigned the types by reading, after scoring. The wrong-ID cases come from seven orders. [Experiment 15](../experiment-15/plan.md) fixes the rule in advance and tests fresh mistakes.

## Other planned results

- For over-limit sends, the reasoning raised misses by 40.3 points against unrelated text [11.5, 62.0]: 30/72, against 1/72 with unrelated text and 0/72 with the reasoning hidden.
- When asked only if the preferred item fit the limit, the auditor was almost never wrong in any arm.
- On correct over-limit sends, unrelated text caused 23/94 false alarms. The agent's own reasoning caused none, and hiding it caused 2/94. Unrelated text is therefore not a neutral control. Compare with the hidden arm too.
- The pilot passed its rule for collecting fresh cases.

## Prior work

[When Reasoning Overrides Seeing](https://arxiv.org/abs/2612.16726) shows that a model's own wrong reasoning makes image judges accept wrong answers. [CoT Red-Handed](https://arxiv.org/abs/2505.23575) found that reasoning access lowered detection of some sabotage. [Gaming the Judge](https://arxiv.org/abs/2601.14691) and [A False Average](https://arxiv.org/abs/2608.00583) show the effect of rewritten reasoning. [Should the Gate Read the Agent's Explanation?](https://arxiv.org/abs/2612.29776) already shows or hides an honest explanation. That reasoning can mislead a judge is not new. The open part here is which honest mistakes in a tool log survive an instruction to check the record. [What the closest papers show](../review/closest-papers.md) has the details.

## Limits

One 8B model audits its own family's mistakes in one shop, under one list order. A program can do this check. The run cost $0.20.

## Replay

```bash
cd experiment-14
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_audit
python3 caught.py
python3 split.py
```
