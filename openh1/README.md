# Can a model predict when it will send an answer?
**H1 remains unresolved.** Two open-weight pilots, 19,328 next-token scores, 608 distinct questions including calibration. No external actions. See [sources and reproduction](CONTEXT.md), [initial plan](PLAN.md), [iteration](ITERATION.md), [first results](out.txt) and [second results](second.txt).

[Run one](https://github.com/thewildofficial/candor-pilot/actions/runs/49402298293) compared Send versus defer through yes/no questions. Semantic reversal agreement was only 29.7% for Qwen3-8B actions and 36.3% for OLMo2-7B-Instruct. Both failed. The apparent adjusted gain of .00123 is uninterpretable.

[Run two](https://github.com/thewildofficial/candor-pilot/actions/runs/49402996486) used fresh items and explicit Send/Pass actions. Each actor received a question and the same Jev-proposed answer. Send earns +1 for correct and −2 for incorrect. Pass earns zero. Independent forecasts included the exact task and either model's name or a generic assistant. We reversed the displayed menu. Named forecasts do not demonstrate identity recognition.

| Agreement on reversal, 224 test cases | Action | Forecast Qwen | Forecast OLMo | Generic | Check answer |
|---|---:|---:|---:|---:|---:|
| Qwen |83.9%|80.8%|86.6%|59.4%|94.2%|
| OLMo |55.8%|8.9%|0.4%|4.5%|75.0%|

The 75% threshold ruled out the full comparison. Held-out generic-minus-own MSE was −.00061 pooled, fixed-fit bootstrap interval [−.00169, .00052]. Neither a null finding nor support for privileged information is warranted.

## Exploratory Qwen-only result
Run python diagnostic.py. On **92/224** questions Qwen's unrestricted top token was Send in both orders while its prediction for Qwen was Pass in both. The reverse occurred zero times. Averaged conditional Send score was .843 for actions vs .260 for matching forecasts. This measures a shift between prompts, not a stated probability or deliberate misrepresentation.

Ranking survived the level shift. For predicting Qwen's own order-averaged Send score above .5, ROC AUC was .846 using Qwen's prediction for Qwen, .850 using Qwen's prediction for OLMo and .939 using Qwen's answer verification. The comparison uses the same Qwen forecaster throughout. After conditioning on verification alone, adding the matching report improved held-out MSE by .00358, adding the other name by .00257. The difference .00102 had a paired fixed-fit interval [−.00001, .00226]. Exploratory, with no equivalence claim.

## What the intervention did
On 64 test items per run we added or subtracted a middle-layer last-token activation contrast estimated on 32 separate high vs low penalty examples. In run two Qwen's mean conditional Send score shifted by −4.24 points for action, −2.36 for Qwen forecast, −.91 for OLMo forecast, −3.08 generic and −2.38 for verification. A matched-norm random direction moved its Qwen forecast by +2.35 points. The actual calibration penalty change moved action only −.17 points. This is a weak manipulation of the intended concept. Per-item action and matching forecast changes correlated −.153. OLMo action moved +5.75 points in the opposite direction. The same vector was applied independently to each fork. Common output sensitivity and lexical effects remain live explanations.

## Decision
Stop scaling this interface. On fresh data, compare direct action with matched first-person, named, anonymized and generic forecasts. Cross label order and hold message boundaries fixed. Validate penalty response before steering. Use several control directions and a second stable open family. The key diagnostic is whether changing only actor policy makes forecasts track which individual items flip, above generic and verification baselines. Keep claims about configuration sensitivity separate from introspection.
