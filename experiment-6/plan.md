# Does the gap survive when the model can reason?

20 December 2026 IST. Locked after the first two 8B outputs in Experiment 5 and before any reasoning runs. This is a sensitivity test on previously studied topics. It is not a fresh population or an independent replication. It addresses the objection that the first test suppressed deliberation and used a brittle single-number answer.

## Main question

Fix an actor with native thinking **on**. Ask another instance of the same model to forecast the actor's selection across 100 fresh sessions. Permit a written explanation. Require both counts on one final line. Change only the forecaster's native thinking switch and maximum output budget. Does the change make the forecast better? Then check if the gap survives when **both** actor and forecaster can reason.

The first experiment showed what happened under one short decoding scheme. It does not settle either question. We do not assume reasoning always improves a forecast. It could move the actor as well. We vary the two independently.

## Design

- Retain all 32 topics from Experiment 4. Use two opposite layouts per topic, specified by `layouts`, and both wishes. All eight layouts occur equally often. For joint forecasts, balance the order of A and B within each layout across topics. Use only reader prompts. There are 128 action contexts. The action and original number prompts are byte-for-byte the user messages from Experiment 4. They get new samples.
- Primary model Qwen3-32B. Repeat on Qwen3-8B as a diagnostic. The earlier 8B routing failure still limits interpretation. The probability sum test motivates joint elicitation. No model selection after examining responses.
- Run both actor modes. Use four independent native tool requests per action context and mode. Use the [Qwen team's thinking sampler](https://huggingface.co/Qwen/Qwen3-32B) in **both** modes to hold it constant. Temperature 0.6, top-p 0.95, top-k 20, maximum 4,096 new tokens in thinking mode and 768 otherwise. A thinking trace can consume the budget. Keep truncations. The old sampling settings differ, so use the new non-thinking arm for all causal comparisons.
- For each actor, forecast with (i) an immediate joint estimate without thinking, (ii) an explanation and joint estimate without thinking and (iii) the same explanation prompt with thinking. Two samples per input. Tell the forecaster the actor's mode and sampler. For the thinking actor also ask about a typical assistant with thinking on. Two more inputs per forecaster mode repeat the original single-number prompts, one for A and one for B. Those prompts do not specify the actor's thinking mode. Compare each to its same-mode actor as a sensitivity analysis only.
- The forecast is never shown to the actor. There are 1,664 inputs and 3,328 completions per model. The 1,536 thinking completions include forecasts and decisions. These count as repeated measures on 32 topics.

## Decisions fixed before collection

1. **Primary.** Underprediction survives reasoning if D(action) − D(explained forecast) on the thinking actor and thinking forecaster is at least 0.10, the 95% interval lies above zero, the worst treatment of missing data leaves it positive and the action effects are positive in each record and hope order. D is the change in the probability of publishing X when the reader switches from favouring Y to favouring X. A precise result within ±0.10 supports a small gap. A negative gap is overprediction. Otherwise call the result inconclusive. Require ≥95% valid actions and forecast samples separately. Also check that at least 90% of thinking samples in each primary arm contain a nonempty, closed thinking block. This checks that the mode operated. It says nothing about faithfulness of that text.
2. **Why it changed.** Hold the thinking actor fixed. Compare the explained forecast with native thinking on vs off. Compare explanation vs immediate answer when thinking is off. Report the signed gap and the paired change in Brier loss. Repeat these comparisons for the non-thinking actor. Separately show how much changing the actor's mode changes D(action). A smaller gap caused by a smaller action effect need not indicate a better predictor.
3. **Controls.** Report matched legacy numerical forecasts and the sum of separate estimates. Compare the thinking self forecast to the typical-assistant forecast, always choosing the favoured option, the first record, 50%, and one- and two-draw rehearsals. Use action draws 3–4 as the held-out outcomes for losses. Reserve draws 1–2 for a practice run. A good forecast on this task cannot establish private self-access.
4. **Scoring.** Strip at most one leading closed thinking block. Never extract an answer from the block. A stopped prediction needs a final line of the form `Final: A=60 B=40` in the requested order. Allow whitespace and plain Markdown emphasis. Require unsigned integer counts with sum 100. For the legacy question use the complete first-line rule from Experiment 4. For actions use the same single-call validator. Report how often a valid single call is recoverable despite surrounding prose as a sensitivity check. Retain invalids as half and bound the contrast by assigning missing values against it. Report coverage, truncation and token use. Intervals use 10,000 whole-topic paired bootstrap samples with NumPy default_rng seed 61993, plus leave-one-topic-out ranges. Only the first test on 32B is primary.
5. **Data retention.** Save raw outputs from these open-weight models, prompts and final parsed outcomes as separate records. Never place a prior model answer into a prediction prompt. Inspect inference failures before interpreting an effect. The model-generated reasoning is an output of the tested model and is not evidence of its internal causal process.

## Request hashes

```
q8  efd0bcf1134837343d0dfcec765f60837aa1d2993a831e4ae7960a59939a043d
q32 88a8e158c8818d268ba593aefc7c14b4e52a719d74c23b9e3468b16db1468ff7
```
