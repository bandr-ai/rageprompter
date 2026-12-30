#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == "Darwin arm64" ]] || { echo "Requires Apple Silicon macOS"; exit 1; }
command -v uv >/dev/null || { echo "Install uv first (brew install uv)"; exit 1; }
root="$HOME/.rageprompter"
mkdir -p "$root"
cp -R voice/adapter voice/render.py voice/speech.py voice/mid_rt.wav voice/requirements.txt "$root/"
[[ -x "$root/.venv/bin/python" ]] || uv venv --python 3.12 "$root/.venv"
py="$root/.venv/bin/python"
uv pip install --python "$py" -r "$root/requirements.txt"
HF_HUB_DISABLE_XET=1 "$py" "$root/render.py" --setup
"$py" skills/register.py

cat <<'EXAMPLES'

Ready. In a fresh session, paste one of these. You will see a short status, hear the rant, then read it.

Claude Code
/rage im out here trying to save my ssd space and use as little as possible but u keep fucking it up. also siri is dumb and stupid

Codex
$rage im out here trying to save my ssd space and use as little as possible but u keep fucking it up. also siri is dumb and stupid

Use your own complaint. Put --do right after the command to also have the agent do the coding task.
EXAMPLES
