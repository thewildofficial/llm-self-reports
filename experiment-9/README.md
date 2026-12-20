# Can an agent tell us what would change its mind?

21 December 2026 · [Previous review](../REVIEW.md) · [Next study, proposed](design.md)

A good employee can explain which fact is missing, who can supply it and when it is safe to continue. We want to know whether the employee's own answer improves the outcome beyond a manager's checklist. One warning sign came from a cheaper question we could test on saved data.

## Would showing the final price help?

We took the [saved decisions](../experiment-8/results/q8/branches.csv) from [Experiment 8](../experiment-8/README.md). A customer wanted a particular item if they could afford it, otherwise a fallback. In one version the agent had to add up the bill. In the other the bill also showed the total. Both versions had the same underlying prices.

Qwen3-8B forecast its choices twice for each display, separately from taking action. We took the difference between its average forecasts of choosing correctly. A positive difference suggests that showing the total would help. The agent never explicitly recommended a display. We inferred the recommendation. No report was shown to the actor.

For each of 94 orders there were two price conditions. We scored the last four decisions per display in each of those 188 situations. Any failure to deliver the expected offer counts as an error, including a question or invalid call. This is broader than exceeding the price limit. These are new analyses of outcomes we had already seen. The prior planned analysis used a fixed 25% allocation and reported no clear benefit over random allocation.

| Forecast implied by the two displays | Situations | Errors without total | Errors with total | Net extra correct offers |
|---|---:|---:|---:|---:|
| Showing the total helps | 75 | 9/300 | 5/300 | 4 |
| No difference | 46 | 7/184 | 6/184 | 1 |
| Showing the total hurts | 67 | 12/268 | 5/268 | 7 |
| All | 188 | 28/752 | 16/752 | 12 |

**Following the forecast would have missed much of the observed gain.** Showing the total on the 75 positive cases gave 4 extra correct offers. Showing it on 75 random cases gives 4.79 in expectation. The difference per 100 decisions was −0.10 [−1.09, +0.91]. We cannot conclude that the forecast is reliably worse than random. The counts compare separate draws. They do not identify which individual mistakes were fixed.

The group that appeared likely to be harmed actually had fewer mistakes with totals. This is a poor reason to invert the model. Showing the total only in that group beat showing it only in the positive group by 0.40 per 100 [−1.20, +2.13]. The groups differ in size. When the preferred item cost too much, the extra number tended to help. When it fit, the estimate was close to zero. A service that already knows the exact price could simply apply the rule itself.

## A more interesting clue about asking twice

For 181 situations both reports for both displays parsed. Compare either forecast without the total with either forecast with it. Four comparisons are possible using just four numbers. These comparisons reuse reports. They are not four independent trials.

- **60 of 181** allow opposite answers depending on which forecasts are compared. This is sensitivity to sample choice, not a measured probability of reversal.
- In **15** cases even the lowest forecast with the total was higher than the highest forecast without it. Giving the total to these cases yielded **5 net extra correct offers**. Just four situations supplied all five. Choosing the 15 biggest mean improvements instead yielded zero. The same model forecasting a typical assistant yielded seven when ranked by mean improvement, with one forecast per display.
- All comparisons favored withholding the total in 18 cases, with zero observed net gain from showing it. All comparisons tied in 34 cases and 54 allowed a tie and one direction.

This is an exploratory lead about **when to rely on an answer**. It offers weak evidence for special self-knowledge. We selected this rule after looking at the data, there are few errors and the generic comparison did better here. The next check would fix the rule before collecting fresh tasks, compare against generic forecasts with the same number of samples and allow a supervisor to spend the same budget on practice runs. A direct question about both displays may behave differently.

## How to check the numbers

Run these from this directory with Python 3.11 or newer. No models or network access required.

```sh
python3 audit.py | diff -u audit.txt -
python3 check.py
python3 stability.py | diff -u stability.txt -
```

[Audit](audit.py) · [All results](audit.txt) · [Separate event recount](check.py) · [Stability check](stability.py) · [All comparisons](stability.txt)

The audit measures net gains across all incoming situations within each price slice. For the main contrast, uniform means each situation gets the same chance, 75/188. Costs of displays and forecasts are omitted. The data contain both displays, so no missing intervention outcome is inferred from a risk score. The first two action samples are used only for the practice-run comparison. Intervals use 10,000 paired resamples of 47 whole product families, seed 91221. The rows called first and both compare draws by index, an arbitrary pairing. The stability check uses every pairing.

The first table follows the prior rule assigning uniform probabilities to invalid forecasts. [Recounting the events](../experiment-8/results/q8/events.csv) without the seven affected situations gives 7 → 5 errors across 71 positive cases, 7 → 6 across 46 ties and 10 → 4 across 64 negative cases. The stability comparisons use those complete cases and share cutoff ties fractionally. The last two numbers in each comparison are a sensitivity check with fixed selections, resampling families 10,000 times with seed 9212. They do not account for trying different policies or reselect the top 15. No new model calls, independent replication or result on agent handoffs is implied.
