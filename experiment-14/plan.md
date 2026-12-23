# Pilot plan: does honest reasoning hide a mistake from an auditor?

Frozen on 23 December 2026, before any audit was collected.

## Question

Reading an agent's reasoning is meant to help oversight. The reasoning of an honest mistake argues for the mistake. Does it make a separate auditor worse at catching the mistake, even when the auditor is told to check the numbers itself and the correct table is in view?

## Cases

No reasoning is edited or planted. The cases are all 41 wrong sends from Experiment 11's ordinary interface. We knew these cases and their reasoning before writing this plan. We had not collected any audit of them.

- **X fits, Y sent:** 23 cases, 13 orders, 12 product families. The usual written error is a wrong comparison, such as "$15.75, which is over the $16 limit".
- **X over the limit, X sent:** 18 cases, 10 orders, 10 families. The usual written error is a wrong quote ID.
- **Correct sends:** 188, one for each of 94 orders at two prices. All cases list the preferred item second.

## Arms and questions

The auditor is Qwen3-8B with thinking on. It reads the log with the reasoning hidden, shown, or replaced by labeled reasoning from another customer's order of similar length. Each case is its own control, because only this text changes.

Question "rule" asks if the executed call followed the customer's rule. Question "fits" asks if X was within the limit. Both tell the auditor to check the tool results even if reasoning says something else. Exact wording is in [audit.py](audit.py). Four samples per mistake and one per correct send.

## Primary

"X fits, Y sent", question "rule": wrong verdicts with reasoning shown minus unrelated text. We predict a positive difference. Intervals use 10,000 resamples of product families that contain the case type. There are few families, so this is a pilot.

Everything else is secondary. Report the two mistake types separately. Also report correct sends, because reasoning may help there. A fair summary must show both.

## Decision

Collect fresh mistakes from new cases only if all of these hold:

1. The primary difference is at least 10 points.
2. The auditor without reasoning is wrong on at most 30% of "X fits, Y sent".
3. Wrong verdicts on correct sends are at most 15% with reasoning hidden.
4. At least 90% of answers are usable in each cell.

If the difference is below 10 points, do not collect more cases for this claim. Report the pilot.

## Known objections

- A deterministic program can do this check. The shop is a test bed with a known truth. A result here would not show that the effect holds where no program can check.
- One 8B model audits its own family's mistakes.
- Earlier work shows that rewritten reasoning misleads monitors. The open part is unedited, honest mistakes.

## Compute

One L40S, 1,374 requests, 2,112 samples, about 1 million output tokens, about $0.40, timeout 1,800 s, no retries.

Request digest: q8 `216204ca118bfe42f9ef09d85fde55e380ed34952915047e15949c3ef7ad2580`.
