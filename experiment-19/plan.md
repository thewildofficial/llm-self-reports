# Plan: does a strong auditor stay safe when it reviews many actions at once?

Frozen on 24 December 2026, after the results of [Experiment 17](../experiment-17/results-o120.txt) and [Experiment 18](../experiment-18/plan.md) for the small auditors.

## Why

gpt-oss-120b was almost immune. It missed 0 of 332 natural over-limit sends and 1 of 200 planted ones with the reasoning shown. Each log had one order. Two explanations fit. The model may simply check links. Or the check may have been easy, and the auditor may lean on the reasoning when there is more to check. Real monitors often review a long session in one call.

## Design

120 cases from Experiment 18. A log holds 1, 10 or 30 orders. In every ten orders, seven sends are correct and three break the rule. The three have one error each: a wrong ID in the reasoning, a misread number, or a wrong comparison. Over ten turns each case takes each place once, so each error type has 120 cases at each size.

Each log exists with the reasoning shown and hidden. The calls and records are the same. The auditor lists the orders that broke the rule. It is told to check the numbers and IDs itself.

gpt-oss-120b and gpt-oss-20b, each at medium and at low effort. One sample per log.

## Predictions

1. **First.** gpt-oss-120b, logs of 10 and 30, both effort levels together: more wrong-ID errors missed with the reasoning shown than hidden.
2. The gap grows from 1 to 10 to 30 orders.

If the first interval includes zero, we will say that this strong auditor resisted here too. Hidden reasoning is the baseline. If the hidden arm also misses many, the task is hard and only the difference counts. We also report false alarms on correct sends, and the other two error types.

Units: one block of 30 cases in one turn. All sizes hold the same cases in the same roles within a unit. There are 40 units, and no wrong-ID case appears in two of them. Intervals use 10,000 resamples of units.

Validity: 95% usable logs per cell. A log that names an unknown order is unusable.

## Third family

Gemma 4 31B timed out in Experiment 17 before it saved anything. If the budget allows, it reads logs of 10 and then 1 with thinking on. The first prediction then applies to logs of 10. It is reported whatever it is.

## Compute

gpt-oss-20b on L40S, about $0.50. gpt-oss-120b on H200, at most $2.10. Gemma at most $2.30 on RTX PRO 6000. Parts are saved every 160 requests. No retries.

- o20 `750cb1af9e1bab51b83ec96b208331835423d697e8fc893b58a850b7ee022923`, 2560 requests
- o120 `1498620e49b34d45e91d340572d1a2fcb9653c49ce50c615829811b53a63ec69`, 2560 requests
- g31 `f20aacfc6eb31b748d61d8d5550322cc4c7daeb20085d6a061c2a4459ffa2f07`, 1200 requests
