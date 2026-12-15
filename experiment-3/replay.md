# How to reproduce the segment test

From the repository root use Python 3.11 and NumPy 2.3.5. The first command verifies or fetches the public data. Only experiment-0/data/deft.json is needed here.

```sh
(cd experiment-0 && python fetch.py)
cd experiment-3
python probe.py
python checks.py
python score.py
```

The last three commands run offline. The scorer writes roles.csv. The [workflow](../.github/workflows/segments.yml) documents the paid inference environment. Running run.py requires Modal credentials and replaces responses.json. Use a separate copy. Keep the files under experiment-2 because probe.py reuses its prompt components, attribute grid and role selection. The released [adapter](https://huggingface.co/datkinson/identifying-introspection) and Qwen3-32B revisions are pinned in run.py.

## Data layout

Each of the three groups in responses.json has a list of indices into the sequence from probe.cases(). Each three-digit code gives outputs in that order. For example, 100 enables the adapter only at positions in the first segment. Zeroes disable only the low-rank update. The frozen base transformer operates at every position.

- P covers the system message, instructions, character and question. Reports also include the five full ranges. Decisions use the original choice format without ranges.
- E covers both options with their leading separator. When no options appear the second bit is always zero.
- R starts at the end of user content and includes chat delimiters, the assistant prompt and any answer tokens. Each report begins with the JSON opening, a supplied attribute name and a colon. The model continues for up to seven tokens. We parse only the first numeric value up to a comma or closing brace. The next key is never scored. Invalid values count as half credit for sign. A zero training weight has no sign and is excluded.
- The hook multiplies each LoRA A output by a binary mask before LoRA B. The mask uses character offsets in the tokenizer. Positions already read remain available through attention. We compare the gated logits at both extremes with native PEFT at the first output position. The check covers the first 32 prompts per task. It does not validate every generated token.

A choice stores the A minus B logit and combined A/B probability. For the two orders we subtract the reversed margin from the first and orient the result toward the higher attribute value. The sign of this quantity is the model's behavioural direction. Same-sign rank compares absolute reported values within each role. We omit pairs with a zero target, equal target magnitude, opposite signs or invalid values. Equal reports earn 0.5. We average eligible pairs within each role before resampling.

## Related work

[Atkinson, Plunkett and Bau](https://arxiv.org/html/2610.07186v1) ablate adapter layers in section 4 and sum attribution across token positions in Appendix F. This test varies the positions where the adapter acts across all layers. It uses their multi-role adapter. It does not reproduce the single-role attribution experiment. [Activated LoRA](https://papers.nips.cc/paper_files/paper/2025/file/4d0b6303d4a4811445f69f357bf6def5-Paper-Conference.pdf) also uses token-dependent activation of an adapter. Here we gate an existing adapter at inference without training it for switching.

## Limits

P includes the full list of attributes in the report condition. R includes the selected key. A comparison between them concerns two opportunities for the learned update to act. Their token counts and information differ. In particular, R can attend to earlier base activations. An adapter active only on P cannot see the future choice options, but later base layers can process the options using P's cached states. These interventions leave both simulated choices and reporting conventions possible.
