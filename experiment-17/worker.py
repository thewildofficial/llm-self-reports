"""Paid collection only with --collect <model>. Weights are fetched on CPU first. Handles prevent paying twice."""
import gzip
import hashlib
import json
import sys
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiment-4"))

MODELS = {
    "q8": ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218", {"think": {"enable_thinking": True}, "fast": {"enable_thinking": False}}),
    "o20": ("openai/gpt-oss-20b", "6cee5e81ee83917806bbde320786a8fb61efebee", {"think": {"reasoning_effort": "medium"}, "fast": {"reasoning_effort": "low"}}),
    "o120": ("openai/gpt-oss-120b", "b5c939de8f754692c1647ca79fbf85e8c1e70f8a", {"think": {"reasoning_effort": "medium"}, "fast": {"reasoning_effort": "low"}}),
    "g31": ("google/gemma-4-31B-it", "842da3794eaa0b77d5f08bae87a17459d91ff475", {"think": {"enable_thinking": True}, "fast": {"enable_thinking": False}}),
}
app = modal.App("reports-auditor-panel-17")
image = (modal.Image.debian_slim(python_version="3.12").pip_install("vllm==0.35.0", "huggingface_hub[hf_xet]")
         .env({"HF_HUB_DISABLE_PROGRESS_BARS": "1", "HF_XET_HIGH_PERFORMANCE": "1", "VLLM_WORKER_MULTIPROC_METHOD": "spawn",
               "VLLM_NO_USAGE_STATS": "1", "TOKENIZERS_PARALLELISM": "false"}))
volume = modal.Volume.from_name("reports-open-weights", create_if_missing=True)


@app.function(image=image, volumes={"/w": volume}, timeout=2400, cpu=4, memory=16384, retries=0)
def fetch(key):
    from huggingface_hub import snapshot_download
    model, rev, _ = MODELS[key]
    snapshot_download(model, revision=rev, local_dir=f"/w/{key}/{rev}", allow_patterns=["*.json", "*.safetensors", "*.txt", "*.jinja", "*.model"],
                      ignore_patterns=["*/*"])
    volume.commit()
    return key


def run(key, compressed):
    import torch
    import vllm
    from vllm import LLM, SamplingParams
    start = time.monotonic()
    rows = json.loads(gzip.decompress(compressed))
    model, rev, modes = MODELS[key]
    extra = {"limit_mm_per_prompt": {"image": 0, "video": 0, "audio": 0}} if key == "g31" else {}
    llm = LLM(model=f"/w/{key}/{rev}", max_model_len=8192, enforce_eager=True, gpu_memory_utilization=0.93, enable_prefix_caching=True, seed=4711, **extra)
    tok, base, ready = llm.get_tokenizer(), llm.get_default_sampling_params(), time.monotonic()
    sampling = {"temperature": base.temperature, "top_p": base.top_p, "top_k": base.top_k}
    print("loaded", key, round(ready - start), sampling, flush=True)

    def batch(rows):
        prompts, params = [], []
        for r in rows:
            text = tok.apply_chat_template(r["messages"], add_generation_prompt=True, tokenize=False, **modes[r["mode"]])
            prompts.append({"prompt_token_ids": tok.encode(text, add_special_tokens=False)})
            p = llm.get_default_sampling_params()
            p.n, p.max_tokens, p.seed, p.skip_special_tokens = r["n"], 3072, r["seed"], False
            params.append(p)
        out = llm.generate(prompts, params, use_tqdm=False)
        return [[r["id"], len(o.prompt_token_ids), [[s.text, s.finish_reason, len(s.token_ids)] for s in o.outputs]] for r, o in zip(rows, out, strict=True)]

    # Stop before the main cost if this model's answers cannot be read.
    small = [r for m in modes for r in [x for x in rows if x["mode"] == m][::97][:12]]
    probe = batch(small)
    good = sum("Final:" in s[0][-60:] and s[1] == "stop" for r in probe for s in r[2])
    total = sum(len(r[2]) for r in probe)
    print("probe", good, "of", total, "readable;", repr(probe[0][2][0][0][-300:]), flush=True)
    if good < 0.8 * total:
        raise RuntimeError("Unreadable answers: " + repr([s[0][-200:] for r in probe for s in r[2]][:6]))
    # Save each part, so that a timeout or a lost client does not waste the finished ones.
    sha, done, step = hashlib.sha256(gzip.decompress(compressed)).hexdigest(), [], 500
    for i in range(0, len(rows), step):
        part = Path(f"/w/partial/{key}-{sha[:16]}-{i}.json")
        if not part.exists():
            part.parent.mkdir(exist_ok=True)
            part.write_text(json.dumps(batch(rows[i:i + step])))
            volume.commit()
        done += json.loads(part.read_text())
        print("part", i, len(done), "of", len(rows), round(time.monotonic() - ready), "s", flush=True)
    result = dict(model=model, revision=rev, gpu=torch.cuda.get_device_name(), vllm=vllm.__version__, sampling=sampling, rows=done,
                  example=tok.apply_chat_template(rows[0]["messages"], add_generation_prompt=True, tokenize=False, **modes[rows[0]["mode"]]),
                  request_sha256=sha)
    result.update(seconds=round(time.monotonic() - start, 1), inference=round(time.monotonic() - ready, 1))
    print("finished", key, result["seconds"], flush=True)
    return key, gzip.compress(json.dumps(result, separators=(",", ":"), allow_nan=False).encode(), mtime=0)


@app.function(image=image, gpu="L40S", volumes={"/w": volume}, max_containers=2, retries=0, timeout=1800)
def small(key, compressed):
    return run(key, compressed)


@app.function(image=image, gpu="RTX-PRO-6000", volumes={"/w": volume}, max_containers=2, retries=0, timeout=2100)
def big(key, compressed):
    return run(key, compressed)


# gpt-oss-120b needs a compiler on the RTX PRO 6000. The H200 has ready-made kernels.
@app.function(image=image, gpu="H200", volumes={"/w": volume}, max_containers=1, retries=0, timeout=1200)
def wide(key, compressed):
    return run(key, compressed)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fetch":
        with modal.enable_output(), app.run():
            print(list(fetch.map(sys.argv[2].split(","))))
    if len(sys.argv) == 3 and sys.argv[1] == "--collect":
        from collect import collect
        from panel import SEEDS, jobs
        from flow15 import digest
        key, rows = sys.argv[2], list(jobs())
        assert digest(rows, SEEDS[key]) in (HERE / "plan.md").read_text()
        collect(rows, (key,), HERE / "raw", SEEDS, {"q8": small, "o20": small, "o120": wide, "g31": big}, project=app, cache_group=f"panel17-{key}")
