"""Runs on the Colab machine: /content/v/bin/python engine.py JOBS.json.gz OUT CONTEXT. Saves every part, so a lost machine wastes little."""
import gzip
import hashlib
import json
import sys
import time
from pathlib import Path

STEP = 24


def main(jobs, out, context):
    import torch
    import vllm
    from vllm import LLM
    start = time.monotonic()
    raw = gzip.decompress(Path(jobs).read_bytes())
    rows, out = json.loads(raw), Path(out)
    out.mkdir(exist_ok=True)
    llm = LLM(model="/content/m15", max_model_len=context, max_num_seqs=16, gpu_memory_utilization=0.95, language_model_only=True,
              enable_prefix_caching=True, seed=4711)
    tok, base, ready = llm.get_tokenizer(), llm.get_default_sampling_params(), time.monotonic()
    render = lambda r: tok.apply_chat_template(r["messages"], add_generation_prompt=True, tokenize=False, reasoning_effort=r["mode"])
    info = dict(gpu=torch.cuda.get_device_name(), vllm=vllm.__version__, sampling={k: getattr(base, k) for k in ("temperature", "top_p", "top_k")},
                request_sha256=hashlib.sha256(raw).hexdigest(), example=render(rows[0]))
    print("loaded", round(ready - start), "s", info["gpu"], info["sampling"], flush=True)
    for i in range(0, len(rows), STEP):
        part = out / f"{i:05d}.json"
        if part.exists():
            continue
        t, prompts, params = time.monotonic(), [], []
        for r in rows[i:i + STEP]:
            prompts.append({"prompt_token_ids": tok.encode(render(r), add_special_tokens=False)})
            p = llm.get_default_sampling_params()
            p.n, p.max_tokens, p.seed, p.skip_special_tokens = r["n"], r["limit"], r["seed"], False
            params.append(p)
        done = [[r["id"], len(o.prompt_token_ids), [[s.text, s.finish_reason, len(s.token_ids)] for s in o.outputs]]
                for r, o in zip(rows[i:i + STEP], llm.generate(prompts, params, use_tqdm=False), strict=True)]
        spent = time.monotonic() - t
        part.write_text(json.dumps(dict(info, seconds=round(spent, 1), rows=done)))
        n = sum(s[2] for r in done for s in r[2])
        print("part", i, "of", len(rows), round(spent), "s", n, "output tokens", round(n / spent), "per s, cut off", sum(s[1] != "stop" for r in done for s in r[2]), flush=True)
    print("finished", round(time.monotonic() - start), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
