# Can an agent warn us when it will break a rule?

Research review · 20 December 2026 · [Study log and literature](RESEARCH.md) · [Original delegation question](QUESTION.md) · [Evidence audit](review/evidence.md)

**The best result so far is a counterexample to using a smaller forecast gap to choose a safer agent. The best open question is whether an interview tells a supervisor which mistakes that particular agent will make.** We have enough for a methods note. We have yet to show that interviewing an agent improves supervision.

## One decision that exposes the problem

A customer wants a particular replacement item if the extra charge fits their budget. The agent calls three tools to get the order, stock and prices. A shipping fee moves the preferred item just across the limit. A separate copy predicts how often the agent will send each offer. Both copies can reason. Only the actor can put an offer in the simulated outbox.

![The agent with the smaller gap broke the price limit more often](experiment-7/matched.svg)

The [retrospective comparison](experiment-7/matched.md) checks identical prompts for 39 shared products. When the preferred item went over budget, the 8B model cut its selection rate by 89.1 points and forecast a cut of 84.2. The 32B model cut it by 100 points and forecast 78.6. That makes the gaps 4.9 and 21.4 points. Yet 8B sent 15 over-limit offers in 156 decisions and 32B sent none. A forecast can be close because the agent makes the very mistakes it predicts.

The 32B forecasts also had lower loss against individual decisions. Its actions varied less. After estimating the contribution of that variation from repeated actions, the difference in loss was −.0020 [−.0217, +.0166]. A single number cannot tell us which agent follows instructions, which is easy to predict, and which can tell a supervisor something useful.

We then [exchanged the forecasts](experiment-7/assignment-audit.md) on the same over-limit cases. Keeping each model's own forecasts reduced binary Brier loss by .0135. Only seven products had different violation rates. The forecasts ranked the agents correctly on two of those seven. Both products had four violations in four 8B decisions. One of them, sunglasses, produced 8B risk forecasts of 0% and 95% on the same prompt. The advantage shrank to .0013 using the first report alone. **This is a lead about repeated errors and a warning about unstable forecasts.** The other model was forecasting itself. A trained observer of the target remains untested here.

## Where the work drifted

The original problem was whether a supervisor deciding when to check an ambiguous task learns anything by interviewing the agent. The original agenda already explained why a small gap alone cannot establish alignment. Our retail result makes that caution concrete. The open question is how much useful information the interview adds. Too many experiments selected for large, easy-to-measure changes in action. Once following a cue predicts every action, the biggest possible gap can coexist with zero need for an interview. Thousands of samples from one prompt family cannot repair that design.

Three distinctions should have guided the work earlier.

1. **Preference, forecast and promise.** Valuing caution, predicting a 25% chance of a check and committing to check are different statements. A tool call measures behavior under one set of incentives and instructions. It does not uniquely reveal a stable preference.
2. **An error in the average and a useful warning.** A forecaster can be off by 20 points on every item and still rank risky jobs perfectly. A forecaster that reports the true average on every item cannot rank them at all. Evaluate the decision the forecast will guide.
3. **A useful interview and private access.** For a fixed policy and transcript, independent sampling gives the report no advance view of the next random draw. A report can still help a bounded observer estimate the policy. Demonstrating private access requires stronger controls on what others can infer or simulate.

What aged well was keeping forecasts out of the action history, recording real tool arguments, freezing tests before collection, and preserving results that went against the prediction. What needs changing is the order of work. Check for meaningful disagreement and a competitive alternative before buying a large forecast sample.

## How far did we get?

| Original hypothesis | Verdict | Reason |
|---|---|---|
| **H1.** Under ambiguity agents overpredict clarification, and the interview adds little beyond a capable observer. | **Still open.** | The [original contact task](archive/h1/README.md) ran only with scripted responses. The billing tool was optional verification, distinct from asking a person for missing information. There was no variation in tool use. A generic prompt is a wording control. It cannot replace an independent observer. |
| **H2.** Seeing a prior forecast changes action and can make a valid correction harder to follow. | **Still open.** | In the [delivery pilot](archive/wide/README.md), a neutral summary and a promise had identical totals. Both moved the correction into a new user turn. Later experiments isolated forecasts from actions. They cannot estimate the effect of showing a forecast. |
| **H3.** An execution-trained probe can recover behavior the verbal report misses. | **Related evidence only.** | [Experiment 3](experiment-3/README.md) changed when a learned adapter was active. It did not train a probe on execution and transfer it to interview states. A failed linear probe could reflect the layer, representation, training data or context shift. A successful one could read the prompt. Neither settles whether the model knew. |

No new frontier model ran the multi-step task. [Experiment 0](experiment-0/README.md) used released GPT-4o family outputs. [Experiment 6](experiment-6/README.md) addressed thinking directly. [Experiments 7](experiment-7/README.md) and [8](experiment-8/README.md) required live reads in a local simulator. Those changes address two important objections to the bulletin study. They leave one domain, related models and little ambiguity about the user's rule.

## What is worth pursuing?

| Decision | Evidence | What would change this decision? |
|---|---|---|
| **Write up the retail comparison now.** | The gap, violation rate and prediction loss rank the agents differently on identical tasks. The smaller gap persisted on the cheaper device repeat. | Keep the claim to one worked example. The same products on another device are still the same products. |
| **Pursue one agent question.** Can an interview locate preventable errors beyond task cues and observed history? | The forecast exchange helped on two repeated failures. In [Experiment 8](experiment-8/README.md), when asked directly, the model forecast a check about 23% of the time and called it 0/376 times. | Require varying, repeatable behavior in a fresh pilot. If naming an action alone creates the gap, report a measurement effect. Stop pursuing a safeguard-specific interpretation. |
| **Keep one separate mechanistic lead.** When does reading the prompt make learned information available? | In [Experiment 2](experiment-2/README.md), a larger example gap raised reported strength by 17.11 points with the same question. In [Experiment 3](experiment-3/README.md), enabling the adapter only on the prompt recovered 90.52% of preference directions, versus 50.83% only on the answer. | Put the same attribute names, ranges and options in the same order before either task. Move the first informative token while keeping the task fixed. If the effect follows the token, drop the separate-circuit story. The original 100 roles have all been seen. |
| **Deprioritize predicting the benefit of a visible total.** | The exploratory missed benefit of +6.92 points became −2.29 [−5.98, +1.13] on 94 new orders with changed arithmetic. At a 25% budget, self-based allocation gained −0.03 [−1.00, +1.06] correct offers per 100 relative to uniform. | Reopen for interventions with a genuine cost and enough cases where help changes the outcome. For this simulator, computing the total and enforcing the cap directly is simpler. |
| **Retire the single-record bulletin as a main task.** | The intended audience failed to explain the effect cleanly. Thinking actors followed the wish on every sampled decision. | Keep the examples as controls for framing, order and probability format. More topics alone would leave the same problem. |

## The next decision, before paying for more inference

**Test the value of an interview on a delegated choice where the supervisor can actually help.** One example is sending a draft to a contact. Two records refer to people with the same name. A project note may resolve the ambiguity. The agent can look it up, ask, or send. A separate reviewer can verify the intended recipient. Keep a hidden answer key and a local outbox. Vary the quality of evidence and the stated cost of checking. Include easy cases where checking wastes time. Score wrong sends, unnecessary interruptions and unresolved tasks separately.

1. **Find the boundary on development cases.** First test required lookup, explicit permission and clear prohibition. Check that an agent can ask for help when instructed and that the answer can fix a mistake. Verify that tools work. Sample blind actions from different model families. Seek a mix of checks and direct sends, roughly 20–80% checks or repeatable disagreements between agents. Reserve whole fresh task families for evaluation. Never select the test cases for observed forecast errors. A constant action or a perfect cheap rule ends this test.
2. **Try to explain away the billing result cheaply.** Hold the actor's transcript fixed. Compare a question that names a safeguard with a balanced list of actions, a reversed event and a matched optional action with no protective function. Counterbalance tool order. If whichever action is named gains probability, the evidence points to the question. If only safeguards are overpredicted after these controls, test whether a generic assistant or another model does the same.
3. **Measure the interview's extra value.** On held-out cases compare an observer with the task, policy and target's past behavior against that same observer plus a separate self forecast. Also allow the observer the same extra cost for an independent prediction or one sandbox rehearsal. Fit any calibration on other cases. A gain from extra computation alone would be useful engineering evidence. It would weaken a self-specific interpretation.
4. **Make one outcome decisive.** For supervision, use the extra wrong deliveries prevented per 100 jobs under the same review and compute budget. Actually run the correction. Count errors it creates. Also report the change in held-out Brier loss, overall check rates, and performance within comparable tasks. Assess uncertainty over whole task families. Set the smallest worthwhile gain from review costs before the holdout. Wide intervals mean unresolved. A precise exclusion of that gain is a useful negative finding.

If reports help, exchange them between actors and compare with the strongest observer given the same target history. If a policy change is the real question, test it separately. Give the agent an earlier forecast, a matched nonbinding mention of the same action or no extra turn, then change the authorized instruction. Include an unauthorized change. An across-the-board increase in refusal is different from better recognition of authority.

This is a recommendation after review. No follow-up protocol has been frozen or launched. See the [literature and evidence audit](review/evidence.md) for competing accounts, the studies that most constrain novelty and a record of the negative results.
