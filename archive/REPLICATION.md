# How to repeat the test with another model

The team chose OLMo-2-1124-7B-Instruct to check whether the Qwen result occurred in another model family.

Use the same five groups in the [plan](PLAN.md). Record the model revision and the chat template. Match the prompts by ID. Do not change the prompts or the sampling rules between runs.

Compare the number of valid responses, the direct answers and the effect of order. Report each model separately. Compare token scores within a model. Different models can use different scales.

Use the [saved data and commands](RESULTS.md) to check the published counts without a GPU.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/REPLICATION.md)
