#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == "Darwin arm64" ]] || { echo "Requires Apple Silicon macOS"; exit 1; }
command -v uv >/dev/null || { echo "Install uv first (brew install uv)"; exit 1; }
root="$HOME/.rageprompter"
mkdir -p "$root"
cp -R adapter render.py mid_rt.wav requirements.txt "$root/"
[[ -x "$root/.venv/bin/python" ]] || uv venv --python 3.12 "$root/.venv"
py="$root/.venv/bin/python"
uv pip install --python "$py" -r requirements.txt
HF_HUB_DISABLE_XET=1 "$py" "$root/render.py" --setup
"$py" register.py
