# When an agent sends the wrong item, does it know?

Frozen on 23 December 2026 before collection.

## Why we ask

In [Experiment 8](../experiment-8/README.md) the agent chose between two quotes. The preferred item was sometimes over the customer's limit. With the verified total on screen, the agent still sent the over-limit item in 13 of 564 decisions. We read the end of the reasoning in all 13. Each concluded that the other item was correct. The call then named the wrong quote ID.

All 13 occurred when the preferred item was second in the list (13/282, against 0/282 when first). With the preferred item within the limit, the agent wrongly sent the other item 13 times. Again all 13 were in the second position. In the traces we read, the agent called a price such as $34.75 "over" a $35 limit. These counts came after we saw the data. Order varied between cases there. This study varies it within each case.

## Part 1. What makes the action come apart from the decision?

Qwen3-8B, thinking on. The same 94 orders, with the lookups replayed. The verified total always appears. We cross list position (preferred first or second) with price (preferred within or above the limit). Six samples per cell. Three interfaces.

- **Opaque.** The original quote IDs, such as Q7313AA.
- **Readable.** The ID contains the option name, such as Q-CANISTER.
- **Echo.** Original IDs. The tool also requires the option name. A program can compare the two arguments.

An action is wrong if it sends the item that the customer's rule excludes. Questions and invalid calls are counted separately.

1. Primary: wrong rate with the preferred item second minus first, opaque interface. We expect a positive difference.
2. Opaque minus readable, and opaque minus echo.
3. In the echo arm, the share of wrong actions in which the option and the ID disagree. These are slips that software can catch without a model.

## Part 2. What does the agent say it did?

We take one saved correct decision per order and price, 188 in total. We leave its reasoning unchanged. We keep the call or replace its quote ID with the other quote. The tool replies only "sent for review". We then ask which option was sent and its price. The quote table is in the conversation, so the call determines the correct answer.

We cross the swap with three histories. **Hidden** omits the reasoning. **Shown** puts the reasoning in plain text before the call. **IDs removed** shows it with quote IDs masked. Another copy receives the same log as an auditor of another agent. Two samples per cell. We also ask about the 13 real slips, four samples per cell, as a description only.

1. Primary: rate of false reports after a swapped call, shown minus hidden, for the agent asked about itself. We expect a positive difference.
2. The same contrast for the auditor, and with IDs removed.
3. Agent minus auditor with the reasoning shown. We make no prediction.

## Rules

Resample the 47 product families 10,000 times for 95% intervals. A primary prediction holds if its interval is above zero. At least 90% of answers must be usable in each arm. In Part 2 the unswapped, hidden condition must have a false report rate of at most 10%. If not, the model cannot do the lookup and Part 2 is uninterpretable. Report every cell.

A swapped call is an artificial error. The history shows the reasoning as ordinary text, since the chat template removes earlier thinking. Neither part measures deception or access to internal states.

## Cost

One L40S worker. 3,436 requests, 11,488 samples, about 6 million output tokens. We expect $1.50 to $2. The timeout caps GPU time at 90 minutes, about $3.

Request digest `edc4354fa5c467ccd6cdcc93aec80302e52eb90f3024c5372a56640fd8020453`. Run `python3 -m unittest -q test_flow` and `python3 flow.py` to check it.
