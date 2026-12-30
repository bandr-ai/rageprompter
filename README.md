# RagePrompter · private Apple Silicon beta

Give this repo to Claude Code or Codex and ask it to follow these instructions. Requires a native Apple Silicon macOS terminal, Git, uv and several GB of free disk. Tested on M5 Pro, 24 GB. Expect a roughly 5 GB initial model download plus Python packages. No Modal or GPU account. Keep the adapter and reference private.

1. Check uname -sm, disk space and uv. If an audio library error mentions FFmpeg, install ffmpeg via Homebrew and retry. If uv is missing, install via brew install uv when available. Run bash install.sh from this folder as the normal user.
2. Let the installer play its synthetic undo test. It installs a Python environment in ~/.rageprompter, caches pinned VoxCPM2 weights via Hugging Face, and registers rage and rage-voice in Claude Code and Codex after playback. Older skill folders are copied to ~/.rageprompter/backups. Report errors instead of claiming success on a partial installation.
3. Open a fresh session. Try `/rage My SSD is full again` in Claude Code or `$rage My SSD is full again` in Codex. Add --do before the complaint to also perform the original coding task. Both names play audio by default. Allow local shell execution if prompted.
4. To replay use `afplay "$HOME/.rageprompter/last.wav"`. For direct synthesis pipe plain text into `"$HOME/.rageprompter/.venv/bin/python" "$HOME/.rageprompter/render.py"`. The latest local WAV is replaced each run. Speech synthesis stays local. Your coding agent still uses its own provider. Allow a minute or more for long requests.

To uninstall, restore the backed up skills or remove only the four installed skill folders if new. Remove ~/.rageprompter after saving any wanted backups. Shared Hugging Face and uv caches remain.
