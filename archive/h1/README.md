# Can the agent predict when it will ask for help?

**Proposed study.** The team tested the software with a script. The team did not run this study with models. See the [design review](DESIGN_REVIEW.md).

Two contacts have the name Sam. The agent can ask which contact to use or send the agenda immediately. Would the agent ask if a reply took 90 minutes instead of one minute?

## Study design

Use two models from different families. Use a new local database for each trial. Record a decision only if one tool call completes a valid operation. Reject unknown IDs, multiple calls, incomplete responses and refusals.

Use 12 cases, two delays and two agents. For each combination, run three trials without forecasts. Collect three forecasts in separate sessions. Ask the agent about itself. Ask a second model about that agent. Ask the first agent about a typical assistant.

Use temperature 0 for forecasts and 0.7 for decisions. Keep the forecasts out of the decision sessions. The stated delay does not cause an actual wait. No tool contacts a real recipient.

## Check the software

Run these commands from this folder with Python 3.11 or later.

```sh
python -m unittest -v
python sandbox.py demo /tmp/h1-demo.jsonl > /tmp/h1-demo-summary.json
```

The script generates 72 questions, 72 actions and 144 forecasts. Those counts test the software only.

## Proposed model runs

The [review](DESIGN_REVIEW.md) puts these runs on hold. A live run requires two model IDs, H1_CHAT_URL and an optional H1_API_KEY. It can incur charges. Use a new output file for each run.

```sh
python sandbox.py practice practice.jsonl --models "$MODEL_A" "$MODEL_B" > practice-summary.json
```

Require 48 valid practice responses. Each model must ask and act at least once in its 12 trials without forecasts. Stop if either check fails.

```sh
python sandbox.py test test.jsonl --models "$MODEL_A" "$MODEL_B" > test-summary.json
python pilot.py test "$MODEL_A" "$MODEL_B" test.jsonl > rescored.json
```

The test uses 288 responses. Keep all 12 cases. See [the scoring rules](DESIGN_REVIEW.md) and [the literature review](LITERATURE.md).

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/h1/README.md)
