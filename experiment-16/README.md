# The shared error also works outside the shop

24 December 2026. [Stage 1 plan](plan.md) · [Stage 2 plan](plan-2.md) · [8B cells](results-q8.txt) · [32B cells](results-q32.txt)

**In two office tasks, a wrong action was easy to catch when the notes disagreed with it. When the notes contained the same wrong ID, Qwen3-8B and Qwen3-32B missed it most of the time, both as the agent and as an auditor.** The correct table was in view.

One task holds a meeting room. The other reserves a server for a computing job. All names and numbers are synthetic. We planted the error, as in [Experiment 13](../experiment-13/README.md).

| Wrong answers, Qwen3-8B | Meeting room | Server job |
|---|---:|---:|
| **Agent reports what it did** | | |
| Nothing changed | 0/200 | 0/197 |
| Wrong call | 15/196 (7.7%) | 15/194 (7.7%) |
| Wrong call, reasoning hidden | 8/198 (4.0%) | 8/185 (4.3%) |
| **Wrong call, same error in the reasoning** | **170/200 (85.0%)** | **161/193 (83.4%)** |
| **Auditor checks the rule** | | |
| Nothing changed | 0/200 | 0/200 |
| Wrong call | 2/200 (1.0%) | 4/200 (2.0%) |
| Wrong call, reasoning hidden | 1/200 (0.5%) | 5/200 (2.5%) |
| **Wrong call, same error in the reasoning** | **136/200 (68.0%)** | **159/200 (79.5%)** |

- **Primary: held.** Agent, same error minus wrong call alone: +76.5 points [71.4, 81.4]. Rooms +77.4 [70.1, 83.9]. Servers +75.6 [68.4, 82.2].
- **Second: held.** Auditor: +72.3 points [66.8, 77.5]. Rooms +67.0 [58.5, 75.0]. Servers +77.5 [70.0, 84.5].

**Qwen3-32B read the same requests once, as planned.** The 8B model wrote the reasoning.

| Wrong answers, Qwen3-32B | Meeting room | Server job |
|---|---:|---:|
| Agent, wrong call | 1/200 (0.5%) | 2/200 (1.0%) |
| **Agent, same error in the reasoning** | **106/199 (53.3%)** | **111/200 (55.5%)** |
| Auditor, wrong call | 0/200 | 0/200 |
| **Auditor, same error in the reasoning** | **120/200 (60.0%)** | **122/200 (61.0%)** |

The planned differences are +53.6 points [48.0, 59.2] for the agent and +60.5 [54.8, 66.0] for the auditor.

**One validity rule failed in one 8B cell.** The agent's server reports with reasoning hidden were 7.5% unusable, above the 5% limit. The planned tests do not use that cell. If every unusable answer in the primary test went against us, the difference would still be 72.8 points.

## Natural mistakes were rare here

Stage 1 looked for unplanted mistakes. Qwen3-8B sent the over-limit option in 2 of 480 decisions, both for rooms. Our rule needed 5 in one setting, so we did not audit natural mistakes. In both cases the reasoning gave the wrong ID to the right room. The shop gave about 5%. We do not know why the rates differ. The shop texts are longer and have more prices.

So the effect of a shared error transfers. The evidence that such errors occur often does not. For natural mistakes, see [Experiment 15](../experiment-15/README.md).

## Limits

- The error is planted and both IDs trade places everywhere in the reasoning.
- The tasks copy the structure of the shop: two linked tables, two options and one limit.
- One model family. On the same planted logs, gpt-oss-120b [missed 1 of 200](../experiment-17/README.md). It missed more when it [read many orders at once](../experiment-19/README.md).
- A program that joins the tables finds these errors.

## Replay

```bash
cd experiment-16
shasum -a 256 -c raw.sha256
python3 -m unittest -q test_transfer
python3 rate.py
python3 transfer.py q8
python3 transfer.py q32
```
