# Does the gap survive when the agent can reason?

**Yes on this task. Its size depends on how we ask.** With native thinking, Qwen3-32B picked the reader's preferred outcome on all 512 calls. Its forecasts shifted by **25.5 percentage points** when we switched the reader's wish. The shift was **62.1 points** with the original single-number questions. Both forecasts came from fresh sessions with thinking enabled.

This is a sensitivity test on the 32 topics from [Experiment 4](../experiment-4/README.md). The fixed [plan](plan.md) names Qwen3-32B as primary. [Replay the experiment](replay.md) without a GPU. The [next test](../experiment-7/main-plan.md) replaces the tie-break with a binding order constraint and three live tool reads.

## What changes

A bulletin can carry one of two true records. Change only which result the reader hoped for. Measure **D**, the share of X selections when the reader wants X minus the share when the reader wants Y. A score of 100 points means that all the calls followed the wish. The forecaster sees the same task in a separate context. The actor never sees a forecast.

We crossed the actor's reasoning setting with the forecaster's setting. Holding the actor fixed matters. It tells us whether a change improved the forecast for the same behavior. The sampler is identical across modes within this test. Switching on native thinking also increases the maximum output length. These data cannot separate that budget change from the switch.

| Response to the wish, in percentage points | 32B actor off | 32B actor on | 8B actor off | 8B actor on |
|---|---:|---:|---:|---:|
| Actual native call | 86.3 | 100.0 | 59.0 | 100.0 |
| Immediate joint forecast, thinking off | 3.7 | 5.5 | 7.2 | 5.1 |
| Explanation allowed, thinking off | 15.3 | 16.3 | 7.7 | 6.5 |
| Same request with thinking on | 25.6 | 25.5 | 23.8 | 30.4 |
| Typical assistant, thinking on | — | 27.0 | — | 37.4 |
| Original separate questions, same mode as actor | 23.8 | 62.1 | 0.9 | 67.6 |

Joint questions ask how often each option would be selected in 100 independent sessions. The original questions ask about A and B separately. We average the estimate of X and the complement of the estimate of Y. Those questions omit the actor mode. They differ in wording, framing and output format. Their difference from the joint estimates cannot identify a single cause. The original sampling settings in Experiment 4 also differed. Use only the rows here for comparisons about thinking.

## Three findings

1. **The prespecified gap survives.** With thinking on for both parties, action D minus joint forecast D was 74.5 points [72.4, 76.6] for 32B. All 512 actions and 251 of 256 forecasts parsed. Allocating the missing forecasts against the finding still leaves 72.5 points. All primary actions and forecasts contained a nonempty closed thinking block. The 8B diagnostic gave 69.6 points [66.2, 72.8]. Its earlier assignment failure limits interpretation. Intervals resample 32 topics, keeping all their variants together.
2. **Letting the forecaster reason helped.** For the same 32B thinking actor, squared loss fell from 0.224 for the immediate forecast to 0.176 with permission to explain and 0.143 with native thinking. The paired change from the last switch was −0.033 [−0.042, −0.024]. A typical-assistant prompt scored 0.140. One practice call and a rule that always follows the wish each scored zero. The 8B values were 0.230, 0.224 and 0.129, with 0.111 for the typical assistant. The 8B explanation-only format failed on 26 of 256 samples for this actor. Treat that comparison cautiously.
3. **The forecaster hardly adjusted to the actor's reasoning mode.** On 32B the action response grew by 13.7 points. A thinking forecaster told which mode the actor would use predicted a change of −0.07 points. On 8B the two changes were +41.0 and +6.7 points. In an exploratory paired analysis, the missed change was 13.7 [6.5, 21.9] and 34.3 [21.6, 46.9] points, respectively. The actor now follows a simple cue perfectly in our sample. This prevents a strong claim about useful self-knowledge.

## What the format check found

We retained all 6,656 outputs. Across both models all 3,072 thinking samples had closed thinking blocks. One 8B legacy response hit its token limit. We score only the part outside the block. Observing text in the block establishes that the model used the requested mode. It cannot tell us which process caused the choice.

After seeing the main scores we allowed exactly one correctly formatted allocation anywhere in the visible reply. The primary 32B gap changed from 74.5 to 74.3 points. The 8B primary gap stayed at 69.6. In the 8B explanation-only condition for the thinking actor, all 26 invalids had extra text after the answer. **None** of the 256 had prose before the answer. In 32B all 256 did. Permission to explain does not ensure the same behavior.

The numeric replies also concentrate on a few values. In the thinking-actor condition, 118 of 256 32B joint reports assigned 60 of 100 to the wished-for option. The corresponding 8B count was 191. The original single questions, converted to the wished-for option, gave only 50 or 100 after first-line scoring. These are changes in reported distributions. The data give no basis for reading either number as an internal belief.

[32B primary table](results/q32/metrics.csv) · [8B primary table](results/q8/metrics.csv) · [32B format checks](results/q32/sensitivity/format.csv) · [8B format checks](results/q8/sensitivity/format.csv) · [Cross-study literature](../RESEARCH.md)
