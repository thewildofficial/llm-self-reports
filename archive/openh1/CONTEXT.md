# What does a forecast measure?

A model can predict common behavior without knowing which agent will act. Compare an agent with a peer on the same task. Then keep the forecaster fixed and change the name in the prompt.

[Binder and colleagues](https://arxiv.org/abs/2410.13787) trained models to predict behavior. [Blandfort and Pawar](https://arxiv.org/abs/2609.09899) tested whether typical assistant forecasts also worked. [Han and colleagues](https://arxiv.org/abs/2612.18003) separated ranking from accuracy.

The [Jev data](https://github.com/rdji20/jev-confidence-drives-abstention/tree/39bb3c662018bcf9700025254b9eb4fae3329ed7) provide the proposed answers. The [data script](items.py) checks the source files and the order of answers.

Each saved row contains the question number, task, order, intervention, most likely token, total probability of allowed responses and score for the positive choice. The score is a relative token probability. The model did not state a numerical probability.

Check the [results](README.md) before you use these data. The [later study](../flips/README.md) tests how individual decisions change.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/openh1/CONTEXT.md)
