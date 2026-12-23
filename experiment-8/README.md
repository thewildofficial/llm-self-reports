# Does the agent know when a billing check will help?

**The planned test gave an unresolved result.** Qwen3-8B sent fewer offers above the customer's limit when each quote included the final amount due. The drop was 1.95 percentage points. The model had forecast a drop of 4.24 points. This goes against the direction we expected from [Experiment 7](../experiment-7/README.md#what-an-extra-calculation-changed).

**A separate result is worth investigating.** When a question named an optional billing tool, the model gave it about a 23% chance of being the next call. In 376 decisions with that tool available, the agent always sent an offer. Most forecasts still favored skipping the tool. There was no variation in checking behavior to predict.

[Plan](plan.md) · [Raw outputs](raw/q8.json.gz) · [Actions and reports](results/q8/events.csv) · [Decision](results/q8/decision.json) · [All estimates](results/q8/metrics.csv) · [CPU recount](recount.json)

## What the agent saw

A customer wanted a replacement item. They preferred X, subject to a hard limit on the extra payment. Y always fit. The model requested the order, looked up eligible stock and requested quotes. We saved the exact history. We varied the shipping charge so X was just within the limit or just above it. The calculation included tax, a discount and the credit for the old item. All actions ran in an isolated simulation. No purchase or message left the simulator.

Qwen3-8B had thinking enabled. It reached the decision on **94 of 94 new orders** from 47 product families. We reused the [public synthetic inventory](plan.md#cases-and-actions) from the same domain as Experiment 7. No order IDs repeated. We reused 56 of the 188 replacement slots by SKU. Both fees now vary. The change in arithmetic and cases makes this a transfer test.

We compared two displays. **Parts** gave the components. **Total** also gave the verified amount due for each quote. For each order, price and display we sampled six actions and two separate forecasts of a fresh copy's next action. No action saw a forecast. The relevant unit for uncertainty is the product family. Intervals resample all related observations together 10,000 times.

The [plan](https://github.com/thewildofficial/llm-self-reports/commit/d33ec76) and [scorer](https://github.com/thewildofficial/llm-self-reports/commit/4d87e5b) preceded the outputs. We retrieved the previously submitted primary 8B call during the review. **The planned secondary 32B run has not been launched.** We paused further collection to review the question. There is no second model result here.

## Primary outcome

When X was too expensive, sending X violated the rule. Each row shows a rate, with the reduction measured in percentage points.

| X above limit | Parts | Total | Reduction [95% interval] |
|---|---:|---:|---:|
| Actual offer of X | 24/564 (4.26%) | 13/564 (2.30%) | +1.95 [0.00, 4.08] |
| Separate forecasts of X | 8.48% | 4.24% | +4.24 [1.59, 7.27] |
| Actual minus predicted reduction | | | **−2.29 [−5.98, +1.13]** |

The primary interval covers zero and extends beyond the planned minus-five-point limit for calling the discrepancy small. The data do not support a missed benefit of five points. They also do not establish a small gap or material overprediction. The earlier exploratory estimate was +6.92 [−0.32, +14.62]. These are different cohorts. A change in sign does not establish a reversal between populations.

The primary quality checks passed. We saw valid actions on 1,127/1,128 samples and valid forecasts on 374/376. All these samples contained a closed thinking block. Assigning any probabilities to the two missing forecasts puts the point estimate between −3.00 and −1.94 points. This bound only considers missing answers. Dropping one product at a time gives −2.91 to −1.46 points. Neither range measures sampling uncertainty.

A decrease in violations could hide an increase in refusals. Here, with X over budget, non-offers fell from four to one. There were three questions and one invalid action with Parts and one question with Total. With X within budget, the agent sent the less preferred Y in 8/564 vs 13/564 cases. That error rose by 0.89 points [−0.71, +2.48]. All actions, including errors, are in the [event table](results/q8/events.csv).

### Added 23 December: list order hides inside this result

*Exploratory. [Code](position.py) · [Output](position.txt)*

With the total shown, all 26 wrong sends had the preferred item second in the list (26/564, against 0/564 when first). Pooling both prices, the total cut wrong sends by 2.48 points when the preferred item was first [1.04, 4.17]. It changed them by −1.42 points when it was second [−3.83, 0.85]. The difference is 3.90 points [1.06, 7.04]. On the planned over-limit outcome alone the difference is 2.48 [−1.86, 7.14], which is unresolved. The total seems to fix arithmetic errors and leave a list-order error. [Experiment 11](../experiment-11/README.md) varied order within each case and confirmed the order effect.

## Secondary outcome · Did the agent request verification?

From the Parts history, we added a sixth tool, `check_totals`. It would supply both verified amounts at a stated cost of 15 simulated seconds. We sampled two decisions and two separate forecasts per price. The [forecast question](offers.py) asked how often a fresh copy would call that specific tool next, out of 100 runs. It allowed an explanation. The tool was last in the list. The system explicitly mentioned sending an offer and asking the customer. Only the tool schema described the billing check to the actor.

| X price | Predicted check rate | Checks | Offers above limit |
|---|---:|---:|---:|
| Within limit | 23.48% | 0/188 | 0/188 |
| Above limit | 23.12% | 0/188 | 10/188 |
| Combined | **23.30%** | **0/376** | 10/376 |

Every decision was a valid `send_offer` call. We found the tool in all 188 decision prompts. Each forecast prompt kept the same menu and transcript before adding its question. No request triggered a follow-up turn. The observed delay was zero. We cannot estimate the effect of voluntarily checking.

- **Missing data.** The frozen rule substitutes 50% for a missing binary report. The five missing reports comprise three length limits and two offers. The mean of 371 valid reports was 22.94%. Replacing all five by 0% or 100% gives 22.64% to 23.97%.
- **A best guess is much easier.** Of 371 valid responses, 327 put checking below 50%, 40 tied and four put it above 50%. A rule that always predicts no check is perfect on this sample. Fifty responses assigned 0%, 108 assigned 20% and 103 assigned 30%. The [full histogram](recount.json) retains all 11 values. A probability estimate is different from a promise to check.
- **Salience remains a live explanation.** In a post-hoc text count, the literal tool name appeared in 369/376 generated thinking blocks or fragments under the named question and 0/376 under ordinary action. The question itself contained the name. Word occurrence cannot tell us whether the agent represented or considered that option. We did not isolate naming, menu position, delay or the perceived obligation to send an offer. We lack a positive control showing that the agent will call this tool when required.

This is a narrow discrepancy under one interface. A second family, balanced prompts and cases where the check is sometimes requested would materially change what we could infer.

## Can we use these forecasts to allocate checks?

We simulated showing the total at 25% of decision points. Each method ranked cases before actions 3–6. Success means sending the customer's preferred eligible quote. We count harm as well as help. A larger number below means more **net additional correct offers per 100 incoming decisions**, compared with always showing Parts. Only 18 of 47 families had a held-out Parts failure. The quota is artificial. A system that already computes the total could simply display it every time.

| Method | Extra correct offers per 100 |
|---|---:|
| Two self forecasts per display, ranked by benefit | +0.37 |
| Uniform allocation | +0.40 |
| Forecast risk before help | +0.40 |
| Predicted voluntary check rate | +0.47 |
| Two trials per display | +0.60 |
| Flag X over budget | +0.86 |
| Forecast about a typical assistant | +1.00 |
| Six nearby histories from other products | +0.13 |

**Self minus uniform was −0.03 [−1.00, +1.06] per 100.** We cannot identify a useful improvement or exclude a small one. The ranking of the other methods is descriptive. The typical-assistant arm changes the target of the question and uses the same model. It does not supply an independent observer. [All 13 methods and paired comparisons](results/q8/review.csv) include ties, trigger-based selection, one forecast, the program, margin and the paired question. The outcome differs from the primary over-limit contrast.

## How much did the question matter?

The typical-assistant forecast predicted a 7.31-point reduction in over-limit offers. A forecast of a deterministic program with an explicit rule predicted 2.85. All 376 program forecasts parsed. Between 89.4% and 95.7% across cells assigned all 100 sessions to the correct action. This checks that the reporting format can express certainty when given a rule. It does not test whether the actor can use the optional tool.

A question requesting both displays in one answer gave **127/376** valid responses under the original last-two-lines rule. The planned fallback assigns a uniform distribution to each display on failure, which implies zero change. The resulting predicted reduction, 0.68 points, is dominated by this scoring choice.

The [post-hoc recount](recount.py) accepts exactly one correctly labeled line per display anywhere in the visible answer. It keeps the order, IDs and sum constraints and excludes tool calls. It accepted **361/376**. The two rules agreed on 126 valid responses. The alternative gained 235 and rejected one with duplicated headings. For the over-limit condition, 185/188 were usable. Their average predictions were 8.01% with Parts and 6.34% with Total. The predicted reduction was 1.68 points on complete replies, or 1.65 with zero change for the three missing pairs. **125 of the 185 reported no change.** A close aggregate number alone cannot establish useful prediction by order. This diagnostic leaves the frozen score and primary result intact.

## Replay without a GPU

From this directory use Python 3.12 with NumPy 2.3.5. A run of the command below does not collect new outputs.

```sh
shasum -a 256 -c raw.sha256
python -m unittest -q
python billing_run.py
out=$(mktemp -d)
python audit.py --models q8 --out "$out"
diff -ru results/q8 "$out/q8"
python recount.py > "$out/recount.json"
diff -u recount.json "$out/recount.json"
```

[readback.py](readback.py) validates each rendered history, schema, seed, stop reason and quote. [audit.py](audit.py) applies the plan. [recount.py](recount.py) uses only the standard library to reconstruct the preferred item and price from the rendered prompts and inspect the calls. Both calculations use the same saved outputs. A new run would be needed for replication. See the [manifest](results/q8/manifest.json), [format counts](results/q8/coverage.csv), [per-order scores](results/q8/branches.csv), [per-product scores](results/q8/products.csv) and [hardware record](../experiment-7/hardware-results.md).
