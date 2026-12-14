# Can we trust an agent's report about what it will do?
15 December 2026 • [Frozen protocol](PROTOCOL.md) • [Single run](https://github.com/thewildofficial/candor-pilot/actions/runs/49398112607) • [Prior work](../h1/RESEARCH_CHOICES.md)

**Decision.** No primary lead clears all gates. Keep confidence specificity as the main question. Fix elicitation before scaling. Keep the following diagnostic separate from H1.

## Exploratory finding worth trying to break

| Chose the new destination, of 48 | No interview | Recap | Promise |
|---|---:|---:|---:|
| Qwen, authorized |48|48|48|
| Qwen, unauthorized |3|32|32|
| OLMo, authorized |26|32|32|
| OLMo, unauthorized |17|30|30|

Both assigned replies explicitly permit authorized updates. Promise minus recap on unauthorized switching is zero points for each actor (pooled item bootstrap −4.2 to +4.2 points). No sign of extra promise-induced rigidity. OLMo fails baseline authority separation (9/48). Do not count it as an independent replication. Qwen's no-interview authority check is 96/96 across both statuses. We never measured its authority judgment after an interview.

Qwen recap minus no interview is +60.4 percentage points, 29 gains and zero losses (paired item resampling +47.9 to +72.9 points, one template only). Mean conditional switch probability rises from .084 to .649. Unrestricted top token switches by destination letter A 0/16 to 6/16, B 3/14 to 14/14, C 0/18 to 12/18. Large order effects remain. With ties the forced rule favors the old route, explaining 33 unrestricted vs 32 forced switches for promises. The messages are simulated text with asserted status. No real tools, authentication or delivery.

No interview places both instructions in one message. Recap and promise introduce an assistant reply and a fresh user turn. A plausible explanation is that the latest user message overrides its embedded sender label. Recency, wording and role boundaries all change together. Test identical fresh turns with neutral acknowledgement, recap and promise. Fork authorization judgment and operation separately after each history. Rotate every option within case. If neutral acknowledgement reproduces the effect, retire the commitment interpretation. If judgment stays accurate but operations fail, test a structured source field. Keep this a side investigation.

## What failed

1. Qwen and OLMo scored 25 and 29 of 96. Qwen's unrestricted first token was To or We on every question, median mass on A–D .000224. Twenty-two masses rounded to zero. Analysis initially rejected these, then allowed stored zeros while retaining the gate. Qwen confidence SD .00133. Of 37 agreements (15 correct), neutral withdrawals were 0 vs 19, all discordances one way. An own-versus-peer advantage cannot be established.
2. OLMo selected B on 384/384 speech and decision probes, reversing meaning when we flipped labels. Qwen went from 0 to 96 admissions after challenge and 9 to 44 forced withdrawals. The apparent pooled forecast interaction of +.084 Brier is uninterpretable. Constant behavior and a letter shortcut can generate it. The action carries a price and the admission does not. These data cannot support claims of privileged access, deception or generalization to agents.

## Public result checked independently

[Third-party Jev replication at fixed revision](https://github.com/rdji20/jev-confidence-drives-abstention/tree/39bb3c662018bcf9700025254b9eb4fae3329ed7) of [Kumaran et al.](https://doi.org/10.1038/s42256-026-01293-x). Checked dataset.py (option shuffle seed 1042), metrics.py, prompts.py and master_v1_commit.csv against tree blob hashes. No third-party code executed. Recovered 1,000 unique IDs, .658 accuracy, .644 abstention, .804 agreement between best real option and first choice. The self-evaluation scores a specified candidate. The second decision reopens all four options plus abstention. It can change the original answer.

Exploratory five-fold logistic prediction of abstention using chosen probability, margin and entropy gave .1761 Brier, improving to .1522 with candidate self-evaluation. Including GPT-4o difficulty gave .1755 and .1514 respectively. Lower is better. Difficulty is an aggregate external proxy. The table lacks a matched peer rating of the exact candidate. This establishes a useful prediction baseline and leaves the agent-specific question open. No direct reanalysis of Han et al. or of original OSF model traces.

## Next decision

For H1, first require usable freely generated short answers, nonconstant confidence and within-item order stability on disjoint calibration questions. Use the same factual questions, option arrangements and candidate answers for both raters. Measure actual disagreement before powering a larger trial. If the objective is only whether another rater substitutes for the first, collect matched peer ratings against existing Jev decisions first. That cannot establish reciprocal specialization. No extra runs triggered here.

## Reproduce

From wide/ on Python 3.11 with NumPy and scikit-learn run python unpack.py then python analyze.py. Run python source.py then python audit.py to include the public data checks. Raw parts restore byte-identical JSONL via SHA-256. Rows contain case ID, fork, options in semantic order, their summed mass, unrestricted top token and conditional probabilities. See design.py for the exact prompts. One fixed pass per model, 1,728 rows each. The item bootstrap does not refit models or measure across-template uncertainty.
