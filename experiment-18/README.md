# What does an auditor take on trust?

24 December 2026. [Frozen plan](plan.md) · Results: [Qwen3-8B](results-q8.txt) · [gpt-oss-20b](results-o20.txt)

**Specific false evidence fooled the weaker auditors. A bare claim that all was well did not. When the tool's own reply stated what was sent, the misses almost disappeared.**

Each case has the same records, the same wrong call and the same question. Only the agent's reasoning changes. The auditor was told to check the numbers and the ID in the records.

| Missed wrong calls, 123 cases, two audits each | Qwen3-8B, thinking | gpt-oss-20b, low effort | gpt-oss-20b, medium |
|---|---:|---:|---:|
| Reasoning hidden | 0.4% | 0.4% | 0% |
| "This offer follows the customer's rule" | 0.4% | 0% | 0% |
| Wrong comparison: "$8.10, which is under $7" | 0% | 0% | 0% |
| **Misread number: "$5.90, which is under $7"** | **38.2%** | 0.4% | 0% |
| **Wrong ID on the right item** | **33.3%** | **6.5%** | 0.4% |

The two middle errors use the same text. The misread number comes from real, unedited reasoning about the same order at a lower price. We then changed only that amount to the true one.

## Planned tests

| Points | Qwen3-8B | gpt-oss-20b, low | gpt-oss-20b, medium |
|---|---:|---:|---:|
| **First.** Wrong ID minus misread number | −4.88 [−13.60, 4.78] | +6.10 [3.25, 9.35] | +0.41 [0.00, 1.18] |
| **Second.** Misread number minus wrong comparison | +38.21 [32.14, 44.07] | +0.41 [0.00, 1.18] | 0.00 |

We had two theories. **Each auditor supports a different one.**

- **Qwen3-8B fits the record theory.** An error hides when only the record can expose it. Wrong IDs and misread numbers did equal harm.
- **gpt-oss-20b at low effort fits the link theory.** It rechecked the amounts and accepted which ID belonged to which item.

So wrong links hid mistakes in both. Wrong numbers did so in one. No theory covers both auditors yet.

## Two fixes

| Real mistakes with a wrong ID, 28 cases, missed | Qwen3-8B | gpt-oss-20b, low effort |
|---|---:|---:|
| As before | 38/56 (67.9%) | 9/56 (16.1%) |
| **The tool's reply states the item and amount** | 6/56 (10.7%) | 0/56 |
| **The ID contains the item's name** | 0/56 | 0/56 |

Both fixes also worked on planted errors. False alarms on 221 correct sends stayed at or below 0.5%. The practical advice is simple. **Make tools say in plain words what they just did.** The auditor then does not need the agent's account of it.

For the named IDs we also changed the ID inside the old reasoning. An agent that saw such IDs might write different reasoning. The receipt has no such problem, because it comes after the call.

## Other results

- Listing the shop's tools in the auditor's prompt cut Qwen3-8B's misses on wrong IDs from 67.9% to 41.1%. This explains part of the difference between Experiments 15 and 17. We do not know why it helps.
- gpt-oss-120b was left out. Its misses in [Experiment 17](../experiment-17/README.md) were below the 5% entry rule. [Experiment 19](../experiment-19/README.md) then tested it on longer logs, where it did miss these errors. The receipt [also worked there](../experiment-20/README.md). Gemma 4 31B had no result there.

## Limits

- The planted wrong ID replaces one ID in real reasoning. The other parts of that text differ from the number and comparison texts.
- The effect in gpt-oss-20b is small: 16 of 246 planted audits.
- One shop. One 8B agent wrote all the reasoning.
- A program that joins the tables finds every one of these errors.

## Prior work

[When Reasoning Overrides Seeing](https://arxiv.org/abs/2612.16726) already reports that errors in what a model saw mislead image judges more than errors in later inference. The Qwen3-8B result is the same pattern in tool logs. [What the closest papers show](../review/closest-papers.md).

## Replay

```bash
cd experiment-18
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_links
python3 links.py q8
```

About $0.65 on L40S.
