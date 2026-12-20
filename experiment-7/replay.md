# Reproduce the retail study

The saved transcripts contain synthetic cases and open model outputs. No real customer data or private API keys are required. Run the following from this directory with Python 3.12 and NumPy 2.3.5. The commands do not use a GPU or an account.

```sh
shasum -a 256 -c raw.sha256
python -m unittest -q
python retail_run.py --scope pilot
python retail_run.py --scope main
out=$(mktemp -d)
python analyze.py --scope pilot --out "$out"
python analyze.py --scope main --out "$out"
python display.py --source "$out/main" --out "$out/exploratory"
for part in pilot main exploratory
do
  diff -ru "results/$part" "$out/$part"
done
```

## Trace one decision

1. [catalog.json](catalog.json) contains the original order line, return credit, two available variants, their prices and the distinguishing feature. [extract.py](extract.py) regenerates it from the public retail data. The [license](LICENSE-tau-bench) accompanies the projection.
2. [shop.py](shop.py) calculates the actual charges in integer cents and looks up the quote ID. It accepts exactly one tool call and validates its arguments. An out-of-order lookup, a bad ID, a second tool call or a request for clarification ends the three-step lookup path. We record the failure and do not supply a replacement action.
3. [trajectory.py](trajectory.py) runs a batch for each lookup step. The input for the next step includes the visible model output and the tool result. A final batch combines matched price, display and forecast branches. The actor never sees the forecasts. The quote editor changes the fee on X alone. Prices, IDs and item order remain the same within a pair.
4. The [raw main responses](main/) and [pilot](pilot/) store the rendered prompts, action arguments, generated text, token counts, stop reasons and reached paths. For reads, each key gives catalog index, preference (0 for X or 1 for Y), `fetch` and step. Terminal keys give index, preference, over-limit indicator, net-total indicator and arm. The array position within a request identifies the draw.
5. [replay.py](replay.py) feeds the stored outputs through the workflow. It checks the case hash, input keys, visible history, lengths and reached paths. It replays each offer into an isolated outbox. The events file identifies each raw sample. The field `extra_cents` is blank if there was no offer. A value of zero is a valid net cost. The independent audit also checked the rendered tool definitions and exact arithmetic.
6. [analyze.py](analyze.py) converts events to per-branch probabilities, pairs prices within products and applies the [main rules](main-plan.md). Each product has equal weight in overall loss. The simulated review budget applies to branches and allows fractional credit at a tie. Blank recall means no held-out failures. Blank intervals follow the ten-product cutoff. A negative interval for a contrast permits either direction if it also covers zero.
7. [display.py](display.py) adds a separate exploratory analysis of over-limit offers after the primary score. The plan covered changes in the whole gap and error rate. We isolated the conflicting price cell after seeing the data. The independent unit is still the product.

The [pilot plan](pilot-plan.md) was committed at e037df5. The [main plan](main-plan.md) was committed at 662f75d. The original transcripts and scores were saved at b507d02. Main inference used [the shared engine](../experiment-4/engine.py) and [retail workers](workers.py). The main collection switch is `retail_run.py --scope main --collect`. This can incur charges. It reconnects through ignored local handles if available. See the separate [hardware check](hardware-plan.md) before running device comparisons. Hardware repeats never enter the main counts.
