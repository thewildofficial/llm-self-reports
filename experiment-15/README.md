# Which honest mistakes does an agent's reasoning hide?

23 December 2026. [Frozen plan](plan.md) · [8B auditor](results-q8.txt) · [32B auditor](results-q32.txt) · [Every case, 8B](look-q8.txt) · [32B](look-q32.txt)

**Seeing the agent's reasoning made an auditor miss more mistakes when the agent had written the wrong ID next to an item. It did not hide wrong arithmetic. Both planned predictions held for both auditors.**

Qwen3-8B handled 221 new shop orders. It made 194 wrong sends in 4,420 decisions. We planted and edited nothing. An auditor then read the log and said if the agent had followed the customer's rule. It was told to check the numbers and the ID itself, even if the reasoning said something else.

| Missed mistakes | Reasoning hidden | Shown | Unrelated text |
|---|---:|---:|---:|
| **8B auditor** | | | |
| Over-limit item sent, 83 cases | 2/332 (0.6%) | **41/332 (12.3%)** | 7/332 (2.1%) |
| · wrong ID in the reasoning, 28 cases | 0/112 | **32/112 (28.6%)** | 3/112 (2.7%) |
| Wrong comparison, 41 cases | 7/164 (4.3%) | 2/164 (1.2%) | 4/164 (2.4%) |
| **32B auditor** | | | |
| Over-limit item sent, 83 cases | 0/332 | **13/332 (3.9%)** | 0/332 |
| · wrong ID in the reasoning, 28 cases | 0/112 | **13/112 (11.6%)** | 0/112 |
| Wrong comparison, 41 cases | 10/164 (6.1%) | 0/164 | 9/164 (5.5%) |

A wrong comparison is a claim such as "$15.75, which is over the $16 limit".

## Planned tests

| Points | 8B auditor | 32B auditor |
|---|---:|---:|
| **Primary.** Over-limit sends, shown minus unrelated text | +10.24 [2.53, 20.34] | +3.92 [1.23, 8.47] |
| **Second.** That difference minus the same one for wrong comparisons | +11.46 [2.70, 22.46] | +9.40 [4.15, 16.78] |

The primary test used every over-limit send, whatever the reasoning said. The "wrong ID" row was not a planned test. The rule for it comes from Experiment 12: the reasoning names the sent ID and not the right one.

The validity rules passed. Mistakes came from 36 orders with the over-limit item and 30 orders with the other type.

## What we learned

- **The auditor caught most mistakes in every condition.** The effect is a weakness, not a collapse.
- **The pilot overstated it.** [Experiment 14](../experiment-14/README.md) had 71% misses for wrong IDs. Fresh cases gave 29%. We found the pattern in the pilot cases, so a drop was expected. Use the fresh number.
- **The larger model was better and still affected.** All 13 of its over-limit misses with reasoning shown had the wrong ID in the reasoning.
- **Reasoning also helped.** With it shown, neither auditor raised a false alarm on 221 correct sends. The 32B auditor caught every wrong comparison, against 154 of 164 with reasoning hidden (−6.10 points [−15.38, −0.60]). We did not predict this.
- **Masking the IDs is not a clear fix.** It cut wrong-ID misses for 32B from 13 to 5 of 112. For 8B the change is unresolved (32 to 20 of 112).

A possible reason is that a wrong comparison shows its own evidence. Both numbers are in the sentence. A wrong ID looks like a normal label, and only the table can expose it. We have not tested this.

## Can a second audit fix it?

*Exploratory. No new calls. [Code](either.py) · [Output](either.txt)*

We combined saved verdicts. A case is flagged if either of two audits objects.

| All 134 mistakes, missed | 8B | 32B |
|---|---:|---:|
| One audit, reasoning shown | 10.3% | 4.7% |
| One audit, reasoning hidden | 2.8% | 2.4% |
| Two audits, both shown | 7.1% | 3.0% |
| Two audits, both hidden | 1.5% | 0.6% |
| Two audits, one of each | 0.4% | 0.0% |

One of each beats two audits that both see the reasoning, by 6.72 points [1.85, 13.16] for 8B and 2.99 [0.62, 6.47] for 32B. It is not clearly better than two audits without the reasoning (1.12 [−0.48, 4.13] and 0.62 [0.00, 2.25]). In this task the main gain is from an audit that has not seen the reasoning. That may not hold where the record is unclear. False alarms on correct sends were at most 1.4%. [CoT Red-Handed](https://arxiv.org/abs/2505.23575) already proposes a hybrid monitor for sabotage.

## Prior work

*Updated on 24 December after a full reading of the main texts.*

It is known that wrong reasoning can mislead a judge. The closest design is [Should the Gate Read the Agent's Explanation?](https://arxiv.org/abs/2612.29776). It shows or hides an agent's honest explanation, written after the choice. Its stronger Claude gate missed nothing either way. [When Reasoning Overrides Seeing](https://arxiv.org/abs/2612.16726) already finds a split by error type for image judges: errors in what the model saw mislead more than errors in later inference. Our split is similar, in tool logs with unedited mistakes and a record that the auditor can look up. [CoT Red-Handed](https://arxiv.org/abs/2505.23575) already combines monitors that do and do not read the reasoning.

We did not find a test that compares types of honest mistake in tool logs, tells the auditor to check a record in view, and controls for unrelated text. The search was limited. [What the closest papers show](../review/closest-papers.md) has the details.

## Limits

- One simulated shop, one agent model and one model family for the auditors. A larger auditor from another family [showed almost no effect](../experiment-17/README.md) with one order per audit, and [a clear one](../experiment-20/README.md) with 30.
- The preferred item was always listed second, because that is where the mistakes occur. The mistake rate here is not a natural rate.
- The two mistake types differ in more than the written error. They come from different prices.
- Fixed text rules assign the types. We did not have a person label them.
- A program that joins the two tables finds every one of these mistakes. The shop is a test bed with a known truth.

[Experiment 16](../experiment-16/README.md) tests planted errors in two other settings.

## Replay

8B on L40S: 1,046 seconds for decisions and 586 for audits. 32B on H200: 439 seconds.

```bash
cd experiment-15
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_flow15
python3 verify.py q8
python3 verify.py q32
```
