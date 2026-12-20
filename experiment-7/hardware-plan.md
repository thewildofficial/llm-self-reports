# Spending check

20 December 2026, India, while the main collection runs. This check changes only the requested hardware. Keep the model revisions, 16-bit weights, seeds, sampling, inputs, early termination, worker image and orchestration fixed. Save repeats separately. Do not combine them with the primary runs or treat them as independent products. The same seed does not guarantee the same token sequence on every accelerator.

| Model | Main device | Cheaper alternative | Main $/s | Alternative $/s | Break-even time ratio |
|---|---|---|---:|---:|---:|
| Qwen3-8B | H100 | L40S | 0.001192 | 0.000553 | 2.16 |
| Qwen3-32B | H200 | A100 80GB | 0.001386 | 0.000747 | 1.86 |

[Modal list rates](https://modal.com/pricing) and [GPU choices](https://modal.com/docs/guide/gpu), checked 20 December. [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) has 8.2 billion parameters and [Qwen3-32B](https://huggingface.co/Qwen/Qwen3-32B) has 32.8 billion. At two bytes per parameter they need about 16.4 GB and 65.6 GB for weights alone. Additional memory is needed for attention caches and runtime overhead. An A100 80GB has much less space for simultaneous 32B sequences than an H200.

Compare one end-to-end run each. Cap L40S at 1,100 seconds and A100 at 1,650 seconds. Combined GPU list cost for these two timeouts is about $1.84 plus overhead. Do not retry a hardware timeout just to improve the result. Report failures. Compare valid final actions, paths reached, output tokens, overall worker time including weight download, and warm generation time. Report metered amounts separately, including any CPU and memory charges. A single cold start can dominate a small job, so also compare warm throughput. Prefer the lower cost per valid action for similar jobs when both finish and quality is comparable. A different batch size or cached model can change that decision.

Run `hardware.py --collect q8` and `hardware.py --collect q32` only to commission paid repeats in a new checkout. The collector uses separate handle folders because the input digests must match the main jobs. Recompute the scores without GPUs using `analyze.py --folder hardware --out results/hardware` from this directory.

## Launch correction

The first two price checks failed to import a client-only collector on the remote worker. Neither entered the model workflow. A local help check had missed this error. Move those imports into the client entry point, verify an import with just the remote modules present and give the revised runs distinct handle paths. Keep both first-attempt charges in the spending record. The task duration caps, GPU choices and research data stay unchanged.
