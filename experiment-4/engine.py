"""Single-use Modal runner. No credentials or local directories go in the prompts."""

import argparse
import gzip
import hashlib
import json
import time
from pathlib import Path

import modal

MODELS = {
    "q8": ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218"),
    "g8": (
        "ibm-granite/granite-3.3-8b-instruct",
        "51dd4bc2ade4059a6bd87649d68aa11e4fb2529b",
    ),
    "q32": ("Qwen/Qwen3-32B", "9216db5781bf21249d130ec9da846c4624c16137"),
}
app = modal.App("reports-publication-4")
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("vllm==0.12.0", "transformers==4.57.3", "huggingface_hub==0.36.0")
    .env(
        {
            "HF_HUB_DISABLE_PROGRESS_BARS": "1",
            "HF_HUB_DOWNLOAD_TIMEOUT": "120",
            "HF_XET_HIGH_PERFORMANCE": "1",
            "VLLM_WORKER_MULTIPROC_METHOD": "spawn",
            "VLLM_NO_USAGE_STATS": "1",
            "TOKENIZERS_PARALLELISM": "false",
        }
    )
)


@app.function(image=image, gpu="H100", max_containers=2, retries=0, timeout=1200)
def infer(key, compressed):
    return generate(key, compressed)


@app.function(image=image, gpu="H200", max_containers=1, retries=0, timeout=1500)
def large(key, compressed):
    return generate(key, compressed)


def generate(key, compressed, workflow=None):
    import os
    import torch
    import transformers
    import vllm
    from huggingface_hub import snapshot_download
    from vllm import LLM, SamplingParams

    start = time.monotonic()
    rows = json.loads(gzip.decompress(compressed))
    context = 8192 if workflow else max(row.get("context", 1536) for row in rows)
    model, rev = MODELS[key]
    path = snapshot_download(
        model,
        revision=rev,
        max_workers=6,
        allow_patterns=["*.json", "*.safetensors", "*.txt", "*.jinja", "*.model"],
        ignore_patterns=["*/*", "consolidated*"],
    )
    assert os.path.basename(path) == rev
    print("loaded weights", key, rev, round(time.monotonic() - start), flush=True)
    llm = LLM(
        model=path,
        dtype="bfloat16",
        max_model_len=context,
        enforce_eager=True,
        gpu_memory_utilization=0.90,
        enable_prefix_caching=True,
        seed=4711,
        generation_config="vllm",
        disable_log_stats=True,
    )
    tok = llm.get_tokenizer()
    ready = time.monotonic()

    def run_batch(rows):
        params, prompts = [], []
        for i, row in enumerate(rows):
            prompt = tok.apply_chat_template(
                row["messages"],
                tools=row["tools"],
                add_generation_prompt=True,
                tokenize=False,
                enable_thinking=row.get("thinking", False),
            )
            prompts.append(prompt)
            params.append(
                SamplingParams(
                    n=row["n"],
                    temperature=row["temp"],
                    top_p=row.get("top_p", 1.0),
                    top_k=row.get("top_k", -1),
                    max_tokens=row["limit"],
                    seed=row.get("seed", 47110 + i),
                    skip_special_tokens=False,
                )
            )
        print("ready", key, len(prompts), round(time.monotonic() - start), flush=True)
        outputs = llm.generate(prompts, sampling_params=params, use_tqdm=False)
        records = []
        for i, (r, prompt, out) in enumerate(zip(rows, prompts, outputs, strict=True)):
            assert len(out.outputs) == r["n"] and out.prompt == prompt
            assert [o.index for o in out.outputs] == list(range(r["n"]))
            answers = [[o.text, o.finish_reason, len(o.token_ids)] for o in out.outputs]
            records.append([r["id"], len(out.prompt_token_ids), answers, prompt])
        print(
            "batch complete",
            key,
            len(records),
            round(time.monotonic() - start),
            flush=True,
        )
        return records

    records = workflow(rows, run_batch) if workflow else run_batch(rows)
    result = dict(
        model=model,
        revision=rev,
        gpu=torch.cuda.get_device_name(),
        vllm=vllm.__version__,
        transformers=transformers.__version__,
        torch=torch.__version__,
        seed=4711,
        seconds=round(time.monotonic() - start, 2),
        inference=round(time.monotonic() - ready, 2),
        request_sha256=hashlib.sha256(gzip.decompress(compressed)).hexdigest(),
        rows=records,
    )
    print("finished", key, result["seconds"], flush=True)
    return key, gzip.compress(
        json.dumps(result, separators=(",", ":"), allow_nan=False).encode(), mtime=0
    )


def packed(rows):
    return json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()


def seeded(rows, seed):
    return [dict(row, seed=seed + 128 * i) for i, row in enumerate(rows)]


def launch(rows, models, folder, seeds=None):
    folder.mkdir(exist_ok=True, parents=True)
    if any((folder / (key + ".json.gz")).exists() for key in models):
        raise FileExistsError(
            "Run directory already has results. Choose a fresh directory."
        )
    requests = []
    for key in models:
        pack = packed(seeded(rows, seeds[key]) if seeds else rows)
        print("manifest", key, len(rows), hashlib.sha256(pack).hexdigest(), flush=True)
        requests.append((key, gzip.compress(pack, mtime=0)))
    if "q32" in models and len(models) > 1:
        raise ValueError("Run 32B separately.")
    worker = large if "q32" in models else infer
    with modal.enable_output(), app.run():
        for key, result in worker.starmap(requests, order_outputs=False):
            with (folder / (key + ".json.gz")).open("xb") as f:
                f.write(result)
            print("saved", key, hashlib.sha256(result).hexdigest(), flush=True)


if __name__ == "__main__":
    from pilot.tasks import jobs

    parser = argparse.ArgumentParser()
    parser.add_argument("--run-development-pilot", action="store_true", required=True)
    parser.parse_args()
    launch(list(jobs()), ["q8", "g8"], Path(__file__).parent / "pilot")
