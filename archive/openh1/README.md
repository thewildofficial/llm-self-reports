# Can the agent predict its own decision?

**Result.** The full comparison remains open. The [first test](PLAN.md) and the [revised test](ITERATION.md) both failed required checks.

In the first test, Qwen gave the same decision under both wordings in 29.7% of cases. OLMo did so in 36.3%. The minimum was 75%.

## Second test

The model could send a proposed answer or pass. Sending earned one point for a correct answer and lost two points for an error. Passing earned zero.

| Agreement across menu orders | Decision | Forecast for Qwen | Forecast for OLMo | Typical assistant | Answer check |
|---|---:|---:|---:|---:|---:|
| Qwen | 83.9% | 80.8% | 86.6% | 59.4% | 94.2% |
| OLMo | 55.8% | 8.9% | 0.4% | 4.5% | 75.0% |

Qwen chose Send and predicted Pass in both orders on 92 of 224 questions. The reverse occurred on zero questions.

**Recount, 23 December 2026.** After averaging the two orders, Qwen's action matched its forecast on 89 of 224 questions (39.7%). On all 135 others it sent after forecasting Pass. This is below the 50% expected from a coin flip. The forecast still ranked the questions well (AUC 0.846). A more cautious cutoff does not explain the error. On the 121 questions where the model gave over 95% to the answer being true, it sent all 121 and forecast Send on 41. The same error appeared when we named OLMo, so it is not specific to the self. Word order also moved the forecasts strongly. The question format is the leading explanation. A forecast for a typical assistant matched 51.8%. Thinking was off. The full test had already failed its required checks, so this is a lead only.

The team then checked how well each forecast ranked Qwen's decisions. A score of 0.5 means chance. Qwen scored 0.846 when asked about Qwen and 0.850 when asked about OLMo. Checking the proposed answer scored 0.939. These comparisons came after the main test.

The internal change reduced Qwen's Send score by 4.24 percentage points. Its forecast for Qwen fell by 2.36 points. The forecast for a typical assistant fell by 3.08 points. A random direction increased the Qwen forecast by 2.35 points. These changes do not identify a specific response to risk.

## Check the results

Run from this folder with NumPy and scikit-learn. The commands restore the saved files and check their hashes. They do not require a GPU.

```sh
python archive.py restore
python analyze.py
python specificity.py
python diagnostic.py
```

Compare [first results](out.txt) and [second results](second.txt). See [data and interpretation](CONTEXT.md).

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/openh1/README.md)
