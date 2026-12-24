# Working on this research

## Modal compute

Optimize for valid decisions per dollar and time to an interpretable answer. Check the [measured device comparison](experiment-7/hardware-results.md) before spending. Update this note as the workload changes.

- Replay saved responses and inspect local run handles first. Reconnect to a submitted call before considering a replacement. Do not commit handles, tokens or private billing records.
- Test the workflow, remote imports, parser and controls locally. Start new tasks with a small pilot. Check whether both actions occur before scaling a study of discrimination. Extra samples of a constant action cannot answer that question.
- Estimate the output tokens and startup time. Compare end-to-end cost per usable case, warm tokens per second, device memory and failure risk at the intended batch size. Use current [Modal rates](https://modal.com/pricing). Record why a faster device is worth its extra hourly cost.
- For short Qwen3-8B batches, start the comparison with L40S. Consider H100 for long, well-batched jobs. For Qwen3-32B, account for the A100 80 GB timeout on the retail workload. These observations apply to one workload.
- Batch compatible requests in one loaded worker. Parallelize independent work when it reduces turnaround at acceptable cost. Preserve the planned model, sampling, reasoning, context, seeds and scientific controls. Log cold and warm times, useful outputs, failures and actual metered cost separately. Bound paid runs and check the remaining budget before scaling.

## Google Colab compute

Checked on 24 December 2026 with a Google AI plan and the official [Colab CLI](https://github.com/googlecolab/google-colab-cli).

- **L4 (23 GB) starts reliably and costs 2.73 compute units per hour.** G4 (96 GB) and A100 were out of capacity in every attempt. H100 is not in this plan. Try G4 again before a job that needs more memory.
- Colab sets `UV_SYSTEM_PYTHON`. Unset it, or `uv pip install` ignores your virtual environment and reports success.
- `colab exec` can lose its connection in a long job. Start the job detached with `colab ssh -s NAME -- 'nohup COMMAND > LOG 2>&1 < /dev/null &'` and poll the log. Save results in parts and download them as they finish.
- Stop every session with `colab stop -s NAME`. Check `colab usage`. An idle machine still costs units.
- [experiment-21/setup_vm.sh](experiment-21/setup_vm.sh) installs a pinned vLLM and model. Setup took about 5 minutes and loading the model about 4.
