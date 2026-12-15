# Experiment 0 · analysis plan

Recorded locally before scoring on 16 December 2026. This is an exploratory analysis. The team had already inspected the file layouts, coverage and published results. This file is not a public preregistration.

1. Use the original Plunkett instilled preference data. GPT-4o has full coverage. Use mini as a sensitivity check with missing scenarios. Check exact matches across choice and report stimuli before inferring any choice.
2. Compare real mean reports with released behavioural coefficients and with random training weights. Show pooled Pearson correlation and mean within-character Pearson correlation separately.
3. Construct a winner-minus-loser reporter from recorded choices. Estimate the target on disjoint choices for the comparison. Match the number of reports. Compare forecasts of held-out decisions as a second endpoint. Never give a baseline credit for predicting trials it saw.
4. Use the Atkinson character generator to check ideal linear choices and margins at 1, 2, 4, 8, 10, 16, 24 and 48 reports. Include a random winner. An ideal margin is privileged. This simulation cannot reproduce Qwen.
5. Test dependence on the displayed options within character. Remove the component parallel to the normalised differences on each trial before averaging. Compare against both targets and against shuffled pairings. Check sign recovery where an attribute is identical, and test stronger nuisance controls. Treat choices on report trials as unobserved unless matched.
6. Bootstrap whole characters. Separate evidence against an exact reporting rule from evidence about internal mechanisms. No GPU or model calls.
