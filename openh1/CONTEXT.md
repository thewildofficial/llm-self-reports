# What counts as evidence for H1?

Our original question concerns a supervisor deciding whether to rely on an agent's forecast of its behavior. Here a supervisor sees a candidate answer and must anticipate whether the agent will send or decline it. The decision is a literal simulated action, with no network effect. The candidate comes from a third party. A one-token forecast is a policy over forecast answers, not an explicit numerical probability estimate.

## What the papers resolve

- [Binder et al.](https://arxiv.org/abs/2410.13787) train models to predict a specific actor's behavior, including comparisons with peers trained on the same actor. Self advantages are possible after training. This is a stronger learning setup than spontaneous reports.
- [Blandfort & Pawar](https://arxiv.org/abs/2609.09899) find generic and swapped forecasts competitive on behavioral rates. Their [code](https://github.com/PredictablyWeird/strangers-to-themselves) already tests identity transfer, partial correlations and generic-agent framing. Repeating a diagonal heatmap alone adds little.
- [Han et al.](https://arxiv.org/pdf/2612.18003), sections 3–4, compare named behavior against three external predictors from other families. Relative discrimination favors self more consistently than accuracy. Different targets, aggregation and comparator explain why these two findings can coexist.
- [Moran & Whiting](https://arxiv.org/abs/2605.24299) show why strong absolute confidence calibration need not identify which model performs better. [Kumaran et al.](https://doi.org/10.1038/s42256-026-01293-x) investigate confidence and abstention. We ask about willingness to act at fixed candidate content, not relative accuracy.
- [Representational Control over Self-Report & Behavior Coherence](https://psychology-of-ai.github.io/representational-control.html) already compares steering effects on risk reports and actions across open models. Shared movement alone is insufficient.

Our narrow question is whether an actor-specific forecast continues to add value when we change the internal state of the actor and hold the forecaster's weights, inputs and scoring interface as constant as possible. A model can reproduce its tendencies even when asked about a different agent. We therefore compare same-forecaster forecasts for different names as well as different forecasters for the same name. The procedure steers each forecast fork independently. It cannot establish that a model noticed a change in itself.

## Reproduce

Read PLAN.md then ITERATION.md. Use Python 3.11, NumPy and scikit-learn. From this directory run python archive.py restore, python analyze.py and python specificity.py (includes score2.py). Archives contain model outputs, no benchmark text. Each row stores shuffled index local to run, task, reversal flag, intervention arm, top token, menu mass, and conditional positive token probability. A tie at .5 is counted as negative. The named variants are q8 and o7. The generic prompt does not name either model.

[Data release](https://github.com/rdji20/jev-confidence-drives-abstention/tree/39bb3c662018bcf9700025254b9eb4fae3329ed7) uses [Kumaran et al. data](https://osf.io/resw4/). items.py uses pinned Git blob checks and question/label alignment. Second workflow selects the next 256 cases. For exact inference environments, model hashes, layers and prompts see run.py, probes.py, rerun.py and second.py. GPU calls are unnecessary to reproduce scores. For both runs CIs use 4000 item resamples, fixed fitted predictions, fixed models, no multiple-testing correction. They exclude prompt and training uncertainty. Positive gains indicate lower error with the matching forecast.
