# What can this study add?

[Binder and colleagues, section 3.4](https://arxiv.org/pdf/2410.13787) changed the behavior of a model trained to predict itself. GPT-4o predicted its new behavior with 35.4% accuracy. It predicted its old behavior with 21.7% accuracy.

[Introspective Coupling](https://arxiv.org/pdf/2606.32038) examined individual examples where behavior changed during training. Earlier explanations could help a model describe its current behavior.

[Representational Control](https://psychology-of-ai.github.io/representational-control.html) applied the same internal change to decisions and survey responses. Some changes affected only one of the two tasks. The choice of words also mattered.

[Research on detecting internal changes](https://arxiv.org/abs/2607.14111) identified a bias toward affirmative replies. [Research on steering](https://arxiv.org/abs/2604.15557) measured when an intervention works across layers.

## The remaining question

Can a model without special training identify which decisions will change? Compare its forecast with a forecast about a typical assistant. Also compare both forecasts with the original decision scores.

These papers already show that forecasts can track changes. The team did not establish that the narrower question is new. A positive result would still need tests for shared response bias.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/flips/REVIEW.md)
