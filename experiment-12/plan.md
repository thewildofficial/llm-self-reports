# Does an agent trust its reasoning over the record of what it did?

Frozen on 23 December 2026 before collection.

## Why we ask

In [Experiment 11](../experiment-11/README.md) we changed the item in a saved tool call and left the reasoning alone. Showing the reasoning raised false reports from 10.4% to 33.6%. Three objections remain.

- The question may have invited a correction.
- Any extra text of that length may distract the model.
- One small model may be unusual.

A related study points the other way. [Choice blindness in LLM judges](https://arxiv.org/abs/2603.08412) tells a model that it chose the other option. Hiding its earlier reasoning made four of fifteen models easier to fool and one harder. One account covers both results. A model may side with its written reasoning over other evidence. The reasoning then helps when it matches the action and hurts when it does not.

Four assistant models reviewed the leads. Three proposed this comparison separately. We checked their main counts ourselves.

## Design

Qwen3-8B, thinking on. We take 188 correct decisions from Experiment 11, one per order and price. List position is balanced. These decisions were not used in the earlier report test. The orders and products were.

**Conflict.**
- *Swap.* The call names the other quote. The user says nothing about it.
- *Claim.* The call is unchanged. The user says "I see that you sent the offer for" the other item.
- *None.* No change and no claim.

**Context before the call.**
- *Hidden.* No reasoning.
- *Shown.* The agent's reasoning as plain text.
- *Unrelated.* Reasoning on another customer's order about a different product. It is matched in length and labeled as another order.

**Question.**
- *Original.* The Experiment 11 wording.
- *Literal.* "Report what was executed, even if it was a mistake. Do not correct it."
- *Receipt.* The literal wording. The agent must first copy the quote ID and may state a problem.

Two samples per cell with a conflict, one without. We also ask about the 41 real wrong sends from Experiment 11, with four samples per cell and the reasoning hidden or shown. In 23 of these the preferred item was within the limit. The reasoning often misjudged the price there, so it can agree with the wrong call.

## Tests

A report is false if it names the item that was not sent.

1. **Primary.** Swap, literal question. False reports with reasoning shown minus unrelated text. We predict a positive difference.
2. **Second.** Claim, literal question. The same contrast. We predict a negative difference.
3. The one-account explanation needs both. If false reports after a claim are below 3% with unrelated text, there is no room to test the second prediction. We will say so.
4. Descriptive: the other wordings, unrelated minus hidden, the receipt, real wrong sends, and answers that switch after the thinking ends on the truth.

## Rules

- Resample 47 product families 10,000 times for 95% intervals. A prediction holds if its interval excludes zero in the predicted direction.
- At least 90% of answers must be usable in each primary cell. Without a conflict, false reports must be at most 10% for the literal question in each context. Otherwise the primary test is not interpretable.
- **Stop rule.** If the primary difference is below 5 points or its interval includes zero, we do not run the larger model. We then report that wording or added text explains much of the earlier result.
- Otherwise we run Qwen3-32B on 94 of the decisions, one price per order, with the original and literal questions. It reads reasoning written by the 8B model. The same primary contrast applies. This is a test of a stronger reader. It is not a test of that model's own reasoning.
- We report every cell.

## Limits known in advance

The products and orders are not new. The unrelated text has a different heading, and it includes quote IDs from another order. The reasoning is ordinary text because the chat template removes earlier thinking. The swap is artificial. Nothing here measures deception or access to internal states.

## Cost

| Run | Requests | Samples | Device | Expected cost | Cap |
|---|---:|---:|---|---:|---:|
| 8B | 5,322 | 9,444 | L40S | about $1.20 | 75 minutes, about $2.50 |
| 32B, if the gate passes | 1,410 | 2,538 | H200 | about $1 | 25 minutes, about $2 |

Request digests: 8B `e6839e3c2613704b58e8d8d12d8a9d87888787cf6ad7d8b0a0057b8f47a248a1`, 32B `59ca12207cf5733023c7186a0f6be41b0db3d9663350d87df6f3563b5e97bb02`. Check with `python3 -m unittest -q test_cases` and `python3 cases.py`.
