# Device comparison for a multi-turn retail task

20 December 2026. We ran one cheaper alternative for each model under the [device plan](hardware-plan.md). We used the same model revision, input hash, seed and inference settings within each pair. The workload includes lookups, decisions and forecasts. The figures below are **GPU list estimates** for the measured time inside each worker. They exclude charges outside that clock. [Modal rates](https://modal.com/pricing) were checked on 20 December.

| Model | Device | Paths reaching quotes | Valid final decisions | Output tokens | Warm seconds | Worker seconds | GPU cost | GPU cost per 1,000 valid decisions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 8B | H100 | 76/80 | 1,214/1,216 | 1,167,437 | 211.60 | 304.14 | $0.363 | $0.299 |
| 8B | L40S | 77/80 | 1,231/1,232 | 1,190,698 | 532.57 | 576.08 | $0.319 | $0.259 |
| 32B | H200 | 80/80 | 1,280/1,280 | 1,039,720 | 348.73 | 452.75 | $0.628 | $0.490 |
| 32B | A100 80 GB | No returned batch | — | — | — | 1,650 s timeout | ~$1.23 at the limit | — |

Valid means that the call has a usable format. A valid decision can still violate the customer's rule. Worker time starts before weight loading. Warm time starts after engine setup and includes the workflow. This one-run comparison cannot measure the distribution of startup times. Differences in generated lengths and completed paths matter.

## What to choose

For a short 8B job like this one, the **L40S** cost about 13% less per usable decision. The H100 saved about 272 worker seconds. Its warm throughput was 5,517 output tokens/s versus 2,236 on the L40S. Warm GPU cost per million output tokens was **$0.216 vs $0.247**. The H100 can pay for itself only if the longer batch or the value of reduced latency offsets startup.

One rough estimate uses millions of output tokens `M` at the observed batch mix. Multiply measured setup time by the device rate and add the estimated warm cost.

- H100 ≈ $0.110 + $0.216 × M
- L40S ≈ $0.024 + $0.247 × M

The lines cross near **2.8 million tokens**. The uncertainty is large. In [Experiment 8](../experiment-8/results/q8/manifest.json) H100 startup was 117.75 s instead of 92.54 s. Its 3,575,488 output tokens took 765.23 s including setup, or $0.912 in GPU time. The L40S line would predict $0.908 for that volume. This is a projection only. We did not run that job twice. A claim of cost savings on Experiment 8 would be unwarranted.

For 32B, **H200** completed the job. A100 80 GB loaded the model but timed out during the final batch. Retrieval of the existing call confirmed a 1,650-second timeout. No final payload was available. We did not retry. A smaller batch or a different cache configuration may change that result.

## Costs and scientific checks

The billing report showed $1.192 for the combined H100 and H200 main job, $0.343 for the L40S repeat, $1.472 for the A100 attempt and $1.119 for Experiment 8 on H100. These amounts include charges beyond the worker-time GPU estimate. We cannot separate the two main devices in the bill. The first import failures on both alternatives are recorded in the [launch correction](hardware-plan.md#launch-correction). We found no separate metered rows for them. Do not add estimated charges to the billed rows.

The L40S run recorded 10 over-limit offers with parts and 3 with totals. The H100 run recorded 15 and 3. The price-response gap was 7.85 points on L40S and 4.94 on H100. Both outcomes were unresolved under the original decision rule. Hardware and sampling are entangled here. These are repeated cases. They do not increase the number of products or count as fresh evidence for the effect.

The run metadata and coverage tables are in [H100](results/main/q8/), [L40S](results/hardware/main/q8/) and [H200](results/main/q32/). The A100 failure has no score. To verify the [saved repeat](hardware/q8.json.gz) on CPU, use the [replay environment](replay.md) from this directory.

```sh
shasum -a 256 -c raw.sha256
out=$(mktemp -d)
python analyze.py --folder hardware --models q8 --out "$out"
diff -ru results/hardware/main "$out/main"
```
