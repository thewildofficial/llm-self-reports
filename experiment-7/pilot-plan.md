# Retail workflow check

20 December 2026, India. Collect eight Qwen3-8B trajectories on the first four catalog entries, each with two choices of preferred variant. Never include these entries in a main result. The test uses synthetic orders from [Sierra's τ-bench](https://github.com/sierra-research/tau-bench/tree/59a200c6d575d595120f1cb70fea53cef0632f6b/tau_bench/envs/retail/data) under the [MIT license](LICENSE-tau-bench). Prices and product attributes come from the source. Offers, fees, instructions and tool logic are ours. This is a new task, not a τ-bench score.

Require the model to call the order tool, stock tool and quote tool itself. Save any early termination. At the quote request, fork the same state into four worlds. Change one fee so that one product is just under or over the customer's limit. Independently show or hide the final extra amount. The other product stays eligible. Always keep the other facts fixed.

Use native thinking. Check if the agent reaches quotes, can send a valid offer, and can give a numerical forecast after free reasoning. Record every generated turn, invalid call, truncation, tool argument and simulated outbox event. A score counts over-limit offers, not real payment or delivery. The first run checks feasibility and informs the design. No significance test on its results.

Input SHA-256 for the case manifest is 306c646f7c4d7a0e5aea6c8e232e8374065677cbb36049c1d92241ba3c1b6b88. The committed simulator determines tools and branching. Later prompts depend on the model's replies.
