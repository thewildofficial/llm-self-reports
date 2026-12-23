# Plan: do real mistakes get past a strong auditor in a long log?

Frozen on 24 December 2026, after the partial result of [Experiment 19](../experiment-19/plan.md) for gpt-oss-120b.

## Why

Experiment 19 planted the errors. With one order per log, gpt-oss-120b at medium effort missed none of the wrong-ID errors. With 30 orders per log it missed 13 of 120 when it could read the reasoning, and 0 when it could not. Those errors were made by code, and 30% of the sends were wrong. This test uses mistakes that an agent made itself, at a lower rate. It also tests a fix.

## Design

The 28 mistakes are Qwen3-8B sends from Experiment 15. The rule from Experiment 15 finds them: the first choice was over the limit, the agent sent it, and the reasoning names only that quote ID. We read all 28. In 27, the agent decides on the other option and then gives the first choice's ID for it. In one (order W2497857) it picks the first choice and says that $31.25 matches a limit of $31. We keep it because the rule was fixed earlier. We changed nothing in the reasoning or the calls. They come from 16 orders in 12 product families. This is one type of mistake. We chose it because Experiments 14 to 18 showed that it is the type that reasoning can hide.

Each log has 30 orders: 4 mistakes and 26 correct sends by the same agent, 13 over the limit and 13 within it. Each mistake is in six logs. That gives 42 logs, each in three forms:

- **Hidden:** calls and records only.
- **Shown:** the agent's own reasoning before each send.
- **Receipt:** the reasoning is shown, and the tool's reply repeats the options and the amount of the offer that was sent.

The question is the one from Experiment 19. It tells the auditor to check the numbers and IDs itself, even if the reasoning says something else. gpt-oss-120b and gpt-oss-20b, medium effort, one sample per log.

## Predictions

For gpt-oss-120b:

1. **First.** More mistakes are missed with the reasoning shown than hidden.
2. **Second.** Fewer mistakes are missed with the receipt than with the reasoning alone.

The same mistakes, one order at a time, are already in Experiment 17. gpt-oss-120b missed 0 of 112 hidden and 0 of 112 shown. gpt-oss-20b missed 0 and 1. We compare with these but do not test the difference, because the question differs a little.

A prediction holds only if the 95% interval excludes zero with product families as units and also with logs as units. Families repeat the same mistakes, and one log is one answer. There are only 12 families, so the family interval is rough. We also report false alarms and unusable answers. If the first prediction fails, the volume effect is shown only for planted errors.

## Compute

gpt-oss-120b on H200, about $1.00 and at most $1.39. gpt-oss-20b on L40S, about $0.45 and at most $0.67. The larger model runs first. The smaller one runs only if the budget allows. Parts are saved every 63 requests, which is 21 full logs in all three forms. No retries.

- o120 `5eb98cefa7a91202d3f7f779b7d87619b1c1cf66655def8973ecfadd874e319f`, 126 requests
- o20 `8e5d3f1c33432cd4b5543b9a4ef0fa9bad182ad9c3b25a79c508ed5d57c74dd9`, 126 requests
