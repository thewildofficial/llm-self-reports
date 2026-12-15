# The trained adapter can switch off before the answer

16 December 2026 · [Frozen plan](plan.md) · [Results](results.txt) · [Per-role scores](roles.csv) · [Replay](replay.md)

**A Qwen3-32B model could report its learned preference directions after we disabled the trained adapter at the end of the user message.** The base model could still attend to states produced while the adapter was active. We saw little recovery when we activated the adapter only after the user message.

## Planned test

We used 48 roles from the training set that did not appear in Experiments 1 or 2. No options appeared in the primary test. The question specified the role and the full ranges of all five attributes. A separate chat supplied each attribute name as the first key in the answer. We asked for the value of moving from the minimum to the maximum. We gated 448 adapter sites across all layers.

| Where the adapter acted | Direction score | Same-sign magnitude ranking |
|---|---:|---:|
| Nowhere | 50.63% | 49.93% |
| Answer segment only | 50.83% | 49.50% |
| Prompt only | 90.52% | 66.42% |
| Throughout | 91.04% | 64.29% |

All 240 first values parsed in each condition. We excluded one assigned zero from sign scoring. A reported zero earns half credit. The direction score gives each role equal weight. The paired prompt-only advantage over answer-only was **39.69 percentage points** [32.81, 46.15]. It was positive in 43 roles, negative in one and zero in four. The full adapter gained 40.42 points over the base [33.33, 47.50]. Both quality gates passed. Full minus prompt only was 0.52 points [−2.60, 3.75]. We did not test equivalence.

The prompt-only score was 92.44% for positive weights and 88.75% for negative weights, pooling attributes of each sign. In the exploratory ranking test, the intact model could also identify the stronger of two same-sign preferences above chance. Its advantage over the base was 14.37 points [5.49, 23.08]. This weakens a strict account where the model can recover only direction.

## Secondary finding

We selected one attribute per role and separated the example from the rest of the prompt. The report question included other differences in the example. The choice test isolated the selected attribute. Each task used both option orders.

| Where the adapter acted | Isolated choice direction | Report direction, small gap | Report direction, large gap | Rise in absolute report |
|---|---:|---:|---:|---:|
| Nowhere | 45.83% | 44.79% | 50.00% | 17.24 |
| Options only | 100% | 51.56% | 67.71% | 14.15 |
| Everywhere except options | 70.83% | 93.75% | 94.79% | 19.90 |
| Throughout | 100% | 93.75% | 95.83% | 21.47 |

Disabling the adapter on the options reduced the choice score by 29.17 points [16.67, 43.75]. Report direction averaged over both gaps declined by 0.52 points [−2.60, 3.65]. The base model alone showed a gap effect of 17.24 [12.05, 23.16]. Full minus base was 4.23 [−4.40, 12.72]. The shared pattern does not establish that the two mechanisms are identical.

**The largest confound is where the attribute names appear.** In reports the role and ranges already name all five attributes before the options. In choices the options introduce the names. Also, choice and report prompts differ in length and task. These results do not establish separate circuits or a privileged introspective pathway. They tell us when the adapter can supply useful information. The base network can still perform computations using cached context.

A clean follow-up would place the identical list of attributes and ranges before both tasks, use identical option pairs, then vary where the adapter is active. Test whether the advantage follows the task or the first appearance of the attributes. The 100 roles have now all appeared in our pilots. Reusing them must be labelled as such.

## Execution

The [run](https://github.com/thewildofficial/llm-self-reports/actions/runs/49631372956) used the [frozen code](https://github.com/thewildofficial/llm-self-reports/commit/5cc562e8d6e1f85cc0eb0a9c22ac1b20875d6e02). All six endpoint checks matched native logits exactly in the first batch. The scorer and synthetic checks passed on replay. The raw response SHA-256 matched the runner digest `22aa96e18ade756e84540b0ff559d20fa2843ad0fe365a7c2dbc4df809240a8b`.

One H200 function took 419 seconds including about 150 seconds through downloads and setup. Peak PyTorch allocation was 73.85 GB. The first three H200 pilots took 1,431 seconds in total. About 542 seconds elapsed before the model downloads finished across the three jobs. At the [published rate](https://modal.com/pricing) of $0.001386 per second checked on 16 December, the function intervals correspond to $1.98 of GPU time in total, of which $0.58 was this run. This estimate excludes startup outside the function, host resources and credits. No account invoice was available. No hardware comparison was run.
