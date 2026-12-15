# First test with open models

Use Qwen3-8B with thinking off and OLMo2-7B-Instruct. Give both models the same proposed answer from Jev. Do not identify the source. Do not show the correct answer.

Shuffle with seed 73. Use the first 32 questions to set the intervention. Use the next 320 to test forecasts. Test the intervention on the first 64 of those 320.

Run each task separately. Ask the agent to decide, predict its decision, predict a typical assistant's decision and check the answer. Reverse the meaning of Yes and No. Average the two scores for submission.

## Required checks

- Each wording must give an allowed response at least 90% of the time.
- The median total probability of the two responses must be at least 0.5.
- The standard deviation of the average scores must be at least 0.03.
- The two versions must agree on at least 75% of decisions.

Use five groups to test predictions on new items. Fit ridge regression with penalty 5. Standardize the inputs. Limit predictions to the range from 0 to 1. Start with the answer check and the peer's own forecast. Add the agent's forecast or its forecast for a typical assistant. Compare mean squared error.

Use 4,000 paired samples of questions. Require a gain for both actors and a combined 95% interval above zero. Confirm any gain on new data.

## Internal change

Use high and low penalties to measure the difference in the middle layer at the last token. Add or subtract that difference. Compare with a random direction of the same length. Check whether the change also affects the answer check and the typical assistant forecast.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/openh1/PLAN.md)
