# Measurement and controls

## Scope and provenance

[Plunkett et al.](https://arxiv.org/html/2505.17120v2) and [Atkinson et al.](https://arxiv.org/abs/2610.07186) report a correlation between stated and inferred preferences. We tested whether an observer could obtain a similar statistic from the options and a single choice per trial. This question is narrower than whether reports and decisions use common model components.

The [manifest](sources.json) gives a repository, commit, path and Git blob SHA for every input. The Plunkett inputs include the original five attributes and their ranges, training weights, decisions, reports, fitted weights and base model reports. We used the instilled preferences condition before explicit report training. The two model files contain 5,000 choices each. We checked for duplicate choice pairs and for overlap between reported and decided pairs, allowing reversed alternatives. We found none within character.

The Atkinson repository supplies the 100 deft-raptor characters and the generation rules. We have no Qwen responses in this analysis. The single-character adapter selection and the layer interventions in that paper are outside this test.

## 0A · What can aggregation recover?

Let d be A minus B, divided by each attribute's range. Let y be +1 for A and −1 for B. Our observer outputs y times d. This is the normalised difference between winner and loser. Flipping both option labels leaves it unchanged.

For a linear choice score z = w dot d, a second observer returns z times d. The expected vector is E[ddᵀ]w. If the coordinates are independent with zero mean and equal variance, this is proportional to w. This observer gets a privileged score. The choice observer sees only the sign. Under spherical Gaussian differences the sign rule also recovers the direction in expectation. With rounded uniform options we test it numerically.

[Simulation](audit.py) uses NumPy seed 20261216 and 500 repetitions per released Atkinson character. Draw two independent uniform options per trial and round as in the authors' [generator](https://github.com/diatkinson/identifying-introspection-from-the-inside/blob/c5da44645b4fb8bb6b5858fafef618e853c5bc5d/src/introspection/characters.py). Choose deterministically from the target utility. Break exact ties randomly instead of redrawing. Random winners are independent fair signs. Average Pearson correlations within character and then across characters. Undefined correlations are omitted. A direct oracle has correlation 1 against its own target.

In the separate rows ending in fit16 we fit 16 ideal binary choices and score the mean of the next 24 reports against that estimate. The oracle compares the exact target with the fit. The [paper's estimator](https://github.com/diatkinson/identifying-introspection-from-the-inside/blob/c5da44645b4fb8bb6b5858fafef618e853c5bc5d/src/introspection/evaluation.py) uses soft A/B probabilities. The distinction, decoding, and model errors prevent equating our estimates with its reported numbers.

## 0B · Real choices and reports

1. Within each character, randomly permute 50 choices 200 times. Reserve 26 for testing in each split. Take the first n from the other 24, where n is the number of available reports. For the learning curve vary n independently. The 200 splits reduce dependence on one partition. They reuse observations.
2. Predict A when the estimated preference vector has positive dot product with the held-out difference. Give a tie half credit after rounding the score to 12 decimals. No intercept. For the regression control fit L2 logistic regression with C = 1 and no intercept. Neither method uses the test choices to compute its predictions.
3. In the split correlation comparison fit the same logistic model on the 26 test choices as a common measurement target. The original released regression coefficients use all 50 choices. Use those only for separate descriptive comparisons with reports. Pooling flattens all character means and targets before correlation. The primary within-character measure averages the five-entry correlations. A constant vector gives an undefined correlation. Report valid counts in each summary.
4. In the matched splits, mean correlation against the 26-choice fit was 0.683 for the winner rule and 0.491 for GPT-4o reports. For mini it was 0.574 versus 0.461. The choice advantage in held-out accuracy is easier to interpret because it needs no fitted target.
5. We cannot observe which option a model would pick during a report. The proxy columns use either training weights or released coefficients to impute a winner. The proxy vs its own source is circular by construction. It is a diagnostic only. The within columns give the cosine between flattened, trial-centred proxy and report arrays. They subtract each attribute's mean for that character. The proxy_fit columns average trial cosines.

## 0C · Which information survives removal?

For each trial take u = d / ||d|| and remove (report dot u) times u from the report. A zero difference leaves the report intact. Average the remaining vectors before calculating correlation. Also project both target and report on each trial and average their cosines (orthogonal_cos). We take zero-length vectors to have cosine zero. The strict check first removes the all-ones direction, then the difference and the residual direction of its signs. The sign and square checks remove sign(d) or d times |d| separately.

Squared cosine measures how closely the report follows the axis of the displayed difference. Compare actual pairings with all within-character pairings, including self-pairs, to obtain the exact permutation mean. For GPT-4o the means were 0.335 and 0.217. Paired minus shifted compares the residual correlation with the mean over all nonzero cyclic shifts of the displayed differences. This is a sensitivity check, not an independent test sample.

Projection is a geometric control. It can discard valid signals. Arbitrary nonlinear rules, different units, output rounding, feature-specific scaling and extra internal comparisons can leave signal after projection. No percentage of introspection follows from these correlations.

## Exploratory checks and uncertainty

The initial plan is in [plan.md](plan.md). We added [checks.py](checks.py) and [extra.py](extra.py) after reading the first results. The initial sign check averages entries within character. The follow-up compares tied and moving values for exactly the same character and attribute, then averages attributes within character. Ignore zero target weights and give zero reports half credit for sign. Coverage and alternative specifications matter more than isolated thresholds.

The base control uses the original untuned model reports for the same scenarios. For mixtures normalise each mean vector to unit length. The equal-weight comparison adds these vectors. The exploratory mixture searches report weights from 0 to 1 in steps of 0.05, maximises average accuracy on all other characters within model, and applies that weight to the omitted character. The double-choice control uses the first 2n choices. The search is exploratory and has no confirmatory interval.

Intervals are the 2.5 and 97.5 percentiles from 5,000 resamples of whole characters with replacement, seed 20261217. Each difference uses paired resamples. The intervals describe variation across sampled characters conditional on the released models, prompts and splits. They do not include training-run uncertainty or adjust for multiple outcomes. Mini has incomplete report coverage. Results for its observed subset cannot be extended to all characters without additional assumptions.

## Output guide

- The summary and checks files give the number of valid characters, mean and interval for each metric. Count fields such as reports and ties are means per character.
- Files ending in characters.csv give the corresponding character rows. The checks files use the same partitions as the main run. The random-side baseline uses a separate generator.
- simulation.csv and exploratory-blend.csv contain the two separate analyses. All current outputs reproduced byte for byte in a second local run. The tests check the geometry, logistic solver, split consistency and source coverage.
