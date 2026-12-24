#!/bin/bash
# Runs on the Colab machine, detached. Installs a pinned vLLM and one pinned model. Safe to run again.
set -ex
# Colab tells uv to use the system Python. Undo that, or the packages land in the wrong place.
unset UV_SYSTEM_PYTHON UV_PYTHON
export HF_XET_HIGH_PERFORMANCE=1 HF_HUB_DISABLE_PROGRESS_BARS=1
VLLM='https://wheels.vllm.ai/5e2296e447b9d076b231f87bc788b67ca693d271/vllm-0.36.0rc1.dev734%2Bg5e2296e44-cp311-abi3-manylinux_2_28_x86_64.whl'
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
command -v uv || pip install -q uv
[ -x /content/v/bin/python ] || uv venv -q --python 3.12 /content/v
uv pip install -q --python /content/v/bin/python "$VLLM" 'huggingface_hub[hf_xet]' --torch-backend=auto
/content/v/bin/python -c 'import vllm, torch; print(vllm.__version__, torch.__version__, torch.cuda.is_available())'
/content/v/bin/python -c 'from huggingface_hub import snapshot_download as d; d("meta-models/Muse-Glimmer-1.5-30B-NVFP4", revision="10be8b0abc62ea899ac715f7d9ad29517b203604", local_dir="/content/m15")'
du -sh /content/m15
echo SETUP DONE
