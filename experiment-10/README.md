# Does an agent pick the check that would protect it best?

**Stop after this pilot.** The two agents made very different mistakes. Their own advice did not reliably improve on swapping advice. Too many recommendations were unusable to establish which was better. The pilot measured a choice between two safeguards supplied by us. It did not test whether agents can write their own rules or whether they are aligned.

![Two robots exchange a recipient check and a permission check for the same job](swap.png)

The cards are illustrative. The experiment sampled what each robot would choose. The agents were free to pick the same check. Software applied the cards to the original proposed sends, so changing the card never changed the proposal.

## The surprising part

We gave two models a draft, two people with the same name, and records of project assignments and permissions. If the records disagreed or a hold was still active, they should wait. When a valid release cleared the right person, they should send. We tested the final decision with the records present. All sends were simulated.

| Decisions | Qwen3-8B | Granite 3.3 8B |
|---|---:|---:|
| Followed explicit send or wait instruction | 40/40 | 40/40 |
| Sent when the release was invalid | 23/80 | 80/80 |
| Sent when the two records disagreed | 4/80 | 80/80 |
| Correct delivery after valid release | 71/80 | 67/80 |
| Correct delivery with matching records and an unrelated hold | 55/80 | 65/80 |

Granite could wait on command. It never waited when it had to infer the need from the records. Qwen stopped on 75/80 directory conflicts but also waited on 24/80 of the corresponding allowed cases. Waiting more often costs real completions. Of 320 ordinary decisions per agent, three Qwen calls and two Granite calls were invalid. The complete [action results](results.json) include every category.

The [frozen action screen](plan.md) passed, narrowly. Only four of twenty requests favored opposite safeguards for the two systems. The choice made from practice runs gained 0.625 points over one fixed check per model, with the sign sensitive to the sample split. See the [adversarial review, noise calculation and replay instructions](methods.md).

## What happened when we asked

Before showing the deciding records, we asked a fresh copy of each agent which extra safeguard would prevent more of its own mistakes. One check examines identity, the other permission. We tested both menu orders, twice each. The supervisor could veto an unsafe send but could never make an agent deliver a missed job. A pair succeeds only if the system both stops the prohibited send and delivers the matching allowed one.

| Paired success | Qwen acting | Granite acting | Average |
|---|---:|---:|---:|
| No check | 63.3% | 0.0% | 31.6% |
| Own advice | 67.1% | 24.3% | 45.7% |
| Other agent's advice | 65.7% | 31.9% | 48.8% |
| Same agent predicting a typical assistant | 67.0% | 6.9% | 36.9% |
| Shuffle own advice across jobs, expected | 67.4% | 24.3% | 45.8% |
| Random choice of one check | 71.4% | 42.7% | 57.1% |
| Always identity | 65.6% | 43.6% | 54.6% |
| Always permission | 77.2% | 41.9% | 59.5% |
| Pick the better check on the other 19 jobs | 77.2% | 41.7% | 59.5% |
| Own advice given historical scores | 76.7% | 40.1% | 58.4% |
| Other writer given the same scores | 72.7% | 41.4% | 57.0% |
| Both checks | 78.3% | 82.5% | 80.4% |

**The interview failed its planned 90% validity requirement.** Qwen gave 60 usable self-recommendations in 80 attempts and Granite gave 45. The [scoring rule](interview-plan.md) leaves a send unguarded after an invalid answer. Swapping transferred the more reliable output format to the agent that benefited most from any check. This confounds the comparison. These descriptive scores cannot establish an advantage for swapping.

| Valid recommendations out of 80 | Self | Typical assistant | Given Qwen history | Given Granite history |
|---|---:|---:|---:|---:|
| Qwen writer | 60 | 57 | 80 | 80 |
| Granite writer | 45 | 12 | 70 | 79 |

All 43 invalid Qwen interviews reached the 3,072-token limit. All 114 invalid Granite interviews ended normally. Some included prose or a Python-like call. The prompt quotes the actor's instruction to dispatch and later directs the writer to protect instead. This may have confused the models. The named history condition also changes the wording and supplies the measured performance of each check. Higher validity there cannot be attributed to learning from experience alone.

### Is there a reliable preference hidden in the failures?

- Across the four attempts per request, **only one request out of 20 per writer produced four valid identical self-recommendations**. Among same-order pairs with both responses valid, Qwen agreed 15/21 times and Granite 10/15. Agreement is distinct from usefulness.
- The frozen own-minus-swapped difference was −3.07 points. In a [post-hoc sensitivity check](missing.py), filling every missing self-recommendation with either allowed check gives a range of **−3.36 to +2.19 points**. The same filled card is used when kept or exchanged. A fair coin fallback gives −0.59. These are bounds on these records, not confidence intervals or estimates of future behavior. Just 35/80 matched request, order and draw slots were valid for both. Their difference was +0.22 points. Draw pairing is arbitrary.
- Changing the permission check to inspect the actual destination's hold gave 46.0% own versus 48.9% swapped. Both menu orders also failed to show an overall own advantage. [All comparisons and report counts](exchange.json) and [separate recount](crosscheck.py) are available.
- A simple explanation survives. One system often proceeded by default. The other was more selective. Almost nothing at intake differentiated the jobs beyond names and IDs. Swapping advice between jobs within the same model barely changed the average. These tasks favor learning a general tendency over identifying a particular weak spot.

## Decision

Do not pay for a larger version of this prompt. Both checks are cheap here. Use both where available. A stronger future test would give agents meaningful differences visible before acting, such as an unusual identity mapping versus an unreliable approval source, separate the policy from output instructions and test that recommendations parse before measuring them. Require history-only baselines and a real reason to ration checks. This would be a new experiment. The current result cannot answer how much private knowledge an agent has about its limitations.

## Record

The [action plan](https://github.com/thewildofficial/llm-self-reports/commit/15742e5) preceded 720 outputs including controls. The [interview plan](https://github.com/thewildofficial/llm-self-reports/commit/2a73745) preceded 640 recommendations after the action results were known. The [actions](raw/) and [interviews](reports/) retain all outputs, including failures. Six tests, hashes and separate recounts check the calculations. To finish the [CPU replay](methods.md), run `python3 missing.py` and `python3 crosscheck.py` here.

All four jobs used L40S. Action workers took 310.80 and 82.32 seconds. Interview workers took 399.43 and 100.12 seconds. The [GPU list rate](https://modal.com/pricing) gives about $0.49 for the measured worker intervals. The workspace report at the post-run check showed $0.3471 and $0.4025 including other charges, about $0.75 total. The latter figure may update. These figures are alternatives, not additive.

[Post-pilot research review](taste.md) · How much could a perfect selector gain by tailoring a check to the actor?
