#!/usr/bin/env bash
# One-time setup on the server: Python environment, libraries, Jupyter kernel, checks.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
PY="${PYTHON:-python3}"
command -v nvidia-smi >/dev/null || { echo "nvidia-smi not found: this server has no NVIDIA driver / GPU"; exit 1; }
nvidia-smi -L
py_new() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; }   # the pinned libraries need Python 3.11+
if [ ! -x .venv/bin/python ] || ! py_new .venv/bin/python; then
  rm -rf .venv
  if py_new "$PY"; then
    $PY -m venv .venv
  else
    echo "$($PY -V) is too old for the libraries -> installing Python 3.12 for this folder with uv (no admin rights needed) ..."
    UV="$(command -v uv || true)"
    if [ -z "$UV" ]; then rm -rf .uvtool; $PY -m venv .uvtool && .uvtool/bin/python -m pip install -q uv && UV="$PWD/.uvtool/bin/uv"; fi
    "$UV" venv --seed --python 3.12 .venv
  fi
fi
source .venv/bin/activate
python -m pip install -q -U pip
gpu_ok() {   # torch sees the GPU AND has kernels for it (new torch builds dropped older GPUs such as the V100)
  python -c "import torch, sys; x = torch.randn(64, 64, device='cuda', dtype=torch.float16); sys.exit(0 if torch.isfinite(x @ x).all() else 1)" >/dev/null 2>&1
}
if ! gpu_ok; then
  echo "installing PyTorch with CUDA ..."
  python -m pip install -q torch
fi
for idx in cu126 cu124 cu121 cu118; do                       # fallback builds that still support the GPU
  gpu_ok && break
  echo "this torch build does not run on this GPU -> trying the $idx build ..."
  python -m pip install -q --force-reinstall torch --index-url "https://download.pytorch.org/whl/$idx" || true
done
gpu_ok || { echo "PyTorch cannot use the GPU (see the messages above)"; exit 1; }
TORCH_VER=$(python -c "import torch; print(torch.__version__.split('+')[0])")
python -m pip install -q -r requirements.txt "torch==$TORCH_VER"     # keeps the working torch build
python -m ipykernel install --user --name thesis --display-name "Python (thesis)" >/dev/null
mkdir -p data/engsaf results outputs logs
python - <<'PY'
import torch, transformers, peft, bitsandbytes, datasets, pandas, numpy, statsmodels, papermill
print("torch", torch.__version__, "| CUDA available:", torch.cuda.is_available(), "| GPUs:", torch.cuda.device_count())
assert torch.cuda.is_available(), "torch does not see the GPU: the CUDA driver may be too old for this torch version"
for i in range(torch.cuda.device_count()):
    p = torch.cuda.get_device_properties(i)
    print(f"  GPU {i}: {p.name}, {p.total_memory / 1e9:.0f} GB")
x = torch.randn(64, 64, device="cuda"); assert torch.isfinite(x @ x).all()
import bitsandbytes.functional as F
q, s = F.quantize_4bit(torch.randn(64, 64, device="cuda", dtype=torch.float16), quant_type="nf4")
print("transformers", transformers.__version__, "| peft", peft.__version__, "| bitsandbytes", bitsandbytes.__version__,
      "| pandas", pandas.__version__, "| numpy", numpy.__version__)
print("OK: the environment works")
PY
missing=0; for f in train.csv val.csv unseen_answers.csv unseen_question.csv; do
  [ -f "data/engsaf/$f" ] || { echo "MISSING: data/engsaf/$f"; missing=1; }; done
[ $missing -eq 1 ] && echo "-> copy the 4 EngSAF CSV files into data/engsaf/ before the run"
python -c "import urllib.request; urllib.request.urlopen('https://huggingface.co', timeout=10); print('OK: huggingface.co is reachable')" \
  || echo "WARNING: huggingface.co is not reachable from this server; models and datasets cannot be downloaded"
echo "setup finished. Start the study with: bash run_server.sh"
