"""Shared vLLM engine for open auditors. Saves each part to a volume."""
import gzip
import hashlib
import json
import time
from pathlib import Path

import modal

MODELS = {
    "q8": ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218", {"think": {"enable_thinking": True}, "fast": {"enable_thinking": False}}),
    "o20": ("openai/gpt-oss-20b", "6cee5e81ee83917806bbde320786a8fb61efebee", {"think": {"reasoning_effort": "medium"}, "fast": {"reasoning_effort": "low"}}),
    "o120": ("openai/gpt-oss-120b", "b5c939de8f754692c1647ca79fbf85e8c1e70f8a", {"think": {"reasoning_effort": "medium"}, "fast": {"reasoning_effort": "low"}}),
    "g31": ("google/gemma-4-31B-it", "842da3794eaa0b77d5f08bae87a17459d91ff475", {"think": {"enable_thinking": True}, "fast": {"enable_thinking": False}}),
}
image = (modal.Image.debian_slim(python_version="3.12").pip_install("vllm==0.35.0", "huggingface_hub[hf_xet]")
         .env({"HF_HUB_DISABLE_PROGRESS_BARS": "1", "HF_XET_HIGH_PERFORMANCE": "1", "VLLM_WORKER_MULTIPROC_METHOD": "spawn",
               "VLLM_NO_USAGE_STATS": "1", "TOKENIZERS_PARALLELISM": "false"}))
volume = modal.Volume.from_name("reports-open-weights", create_if_missing=True)


def run(key, compressed, step=None):
    import torch
    import vllm
    from vllm import LLM, SamplingParams
    start = time.monotonic()
    rows = json.loads(gzip.decompress(compressed))
    model, rev, modes = MODELS[key]
    extra = {"limit_mm_per_prompt": {"image": 0, "video": 0, "audio": 0}} if key == "g31" else {}
    llm = LLM(model=f"/w/{key}/{rev}", max_model_len=max(r.get("context", 8192) for r in rows), enforce_eager=True, gpu_memory_utilization=0.93, enable_prefix_caching=True, seed=4711, **extra)
    tok, base, ready = llm.get_tokenizer(), llm.get_default_sampling_params(), time.monotonic()
    sampling = {"temperature": base.temperature, "top_p": base.top_p, "top_k": base.top_k}
    print("loaded", key, round(ready - start), sampling, flush=True)

    def batch(rows):
        prompts, params = [], []
        for r in rows:
            text = tok.apply_chat_template(r["messages"], add_generation_prompt=True, tokenize=False, tools=r.get("tools"), **modes[r["mode"]])
            prompts.append({"prompt_token_ids": tok.encode(text, add_special_tokens=False)})
            p = llm.get_default_sampling_params()
            p.n, p.max_tokens, p.seed, p.skip_special_tokens = r["n"], r.get("limit", 3072), r["seed"], False
            params.append(p)
        out = llm.generate(prompts, params, use_tqdm=False)
        return [[r["id"], len(o.prompt_token_ids), [[s.text, s.finish_reason, len(s.token_ids)] for s in o.outputs]] for r, o in zip(rows, out, strict=True)]

    # Stop before the main cost if this model's answers cannot be read. A caller that sets the part size has checked the format before.
    if not step:
        small = [r for m in modes for r in [x for x in rows if x["mode"] == m][::97][:12]]
        probe = batch(small)
        good = sum("Final:" in s[0][-60:] and s[1] == "stop" for r in probe for s in r[2])
        total = sum(len(r[2]) for r in probe)
        print("probe", good, "of", total, "readable;", repr(probe[0][2][0][0][-300:]), flush=True)
        if good < 0.8 * total:
            raise RuntimeError("Unreadable answers: " + repr([s[0][-200:] for r in probe for s in r[2]][:6]))
    # Save each part, so that a timeout or a lost client does not waste the finished ones.
    sha, done, step = hashlib.sha256(gzip.decompress(compressed)).hexdigest(), [], step or (500 if all("limit" not in r for r in rows) else 160)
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
