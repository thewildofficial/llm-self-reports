# How to check the run

Use Python 3.11. From the root, use the following commands. The first command downloads all Experiment 0 inputs and verifies the files. This experiment reads only deft.json. The script checks its Git hash again.

```sh
(cd experiment-0 && python fetch.py)
cd experiment-1
python -m pip install numpy==2.3.5
python checks.py
python score.py
python controls.py
```

The checks use synthetic answers. The first simulated model always reports the correct preference. The second assigns zero on tied values only for current questions. The expected interactions are zero and 50 percentage points. The checks also compare the options in every matched pair.

The raw file uses the order from design.questions(). Each choice contains the logit for A minus the logit for B and the probability mass of A and B together. Each report contains the full text with its opening JSON prefix. Each CSV lists signed report values for one character per row. The order is tie then gap, current then general then local then usual, original order then reverse within each prompt. Positive values agree with the training sign. The score table calls this signed value magnitude. The C and G columns average both wording pairs.

For a new inference run, install Modal as in the workflow and configure credentials outside the repository. Run `python run.py` in a fresh copy. This uses a paid GPU and replaces responses.json. The first run resolves the public model revisions at download time. For an exact input replay, pass the two revision hashes from responses.json as revision arguments to snapshot_download in run.py. Batch size, hardware and software can affect greedy decoding.

No model sees another model's answers. The script loads the early adapter, switches to the late adapter and then removes both adapters without merging. The base model controls for semantic guesses. It has no training on these assigned weights in this experiment. Every report starts a separate chat with an assistant prefix. The choice prompt ends at the generation marker. Both use the tokenizer with thinking disabled.
