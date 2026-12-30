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

cat <<'EXAMPLES'

Ready. Open a fresh session and paste one of these to hear a new rant.

Claude Code
/rage I turned off notifications. I just got a notification telling me notifications are off.

Codex
$rage I turned off notifications. I just got a notification telling me notifications are off.

Replace the complaint with your own. Add --do after the command only if you want code changes.
EXAMPLES
