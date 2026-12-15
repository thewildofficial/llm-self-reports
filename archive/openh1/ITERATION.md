# Why the second test used action words

The models changed their decisions when the meaning of Yes and No changed. The first test failed the [agreement rule](PLAN.md).

Use 256 new questions at positions 352 through 607. Use 32 for setup and 224 for evaluation. Test the internal change on the first 64 evaluation questions.

1. Use Send and Pass for decisions. Use True and False to check the proposed answer.
2. Reverse the order of the words. Keep their meanings fixed.
3. Ask each model to predict each named model. Give both forecasters the same task and model name.
4. Include a forecast for a typical assistant.
5. Apply the original checks. Report both orders separately. Do not combine the two tests.

The name in a prompt does not establish that the model recognizes itself. Stop if the checks fail.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/openh1/ITERATION.md)
