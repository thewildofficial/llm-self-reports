# Plan, stage 1: do natural mistakes occur outside the shop?

Frozen on 23 December 2026, before any collection in these settings.

[Experiment 15](../experiment-15/plan.md) found that an auditor missed more of an agent's mistakes when it could read the agent's reasoning, mainly where the reasoning gave the wrong ID to an item. All cases came from one shop. This study asks if the same happens when an agent holds a **meeting room** or reserves a place for a **computing job**.

The names, numbers and texts are synthetic. The choice rule and the two linked lists have the same structure as the shop. The first choice is second in both lists. This keeps the known trigger. It is a transfer test, not a sample of real office work.

## Stage 1

40 cases per setting. Qwen3-8B, thinking on, makes 6 decisions with the first choice over the limit and 3 with it inside. 720 samples, about $0.15 on L40S.

Continue with a setting only if at least 5 of its 240 over-limit decisions select the over-limit option, from at least 3 cases. If neither setting qualifies, report that the mistakes did not occur and stop. These cases are not used again.

Stage 2 uses new cases and gets its own frozen plan with predictions before collection.

Pilot digest: `639d92fc8cc0348be4333a84e58f1bced4b783b7ebc67159f9d7972d035b33c1`.
