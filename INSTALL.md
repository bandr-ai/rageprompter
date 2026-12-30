## Installation for coding agents

1. Check `uname -sm` (Apple Silicon macOS only), room for roughly 5 GB of model weights plus dependencies, Git and `uv` (`brew install uv` if missing). If an audio error mentions FFmpeg, `brew install ffmpeg` and retry.
2. Warn the user that the spoken sample contains profanity, then run `bash install.sh` from this folder as the normal user. It sets up ~/.rageprompter, caches pinned [VoxCPM2 weights](https://huggingface.co/openbmb/VoxCPM2) from Hugging Face, renders and plays the SSD sample with the bundled V5 adapter at full strength and no reference recording, and installs the rage and rage-voice skills for Claude Code and Codex. Older skill folders go to ~/.rageprompter/backups. If any step fails, report the error and stop there.
3. On success, give the user the example the installer printed for their agent in a copyable code block and tell them to paste it into a fresh session. Never run `--do` as a demo.

How it behaves: a one-line status appears, the rant is spoken locally, and the text is printed only after playback ends. If playback fails, the agent says "Playback failed:" with the error. A leading --do also performs the coding task after the rant. Long rants can take a minute or more. Speech stays on this Mac; the coding agent still uses its own provider.

Replay: `afplay "$HOME/.rageprompter/last.wav"` (replaced on every run).

Uninstall: restore the backed up skills, or remove only the four installed skill folders if they were new, then remove ~/.rageprompter after saving any wanted backups. Shared Hugging Face and uv caches remain.

### Codex reports “Apple Silicon MPS required” on an Apple Silicon Mac

Run this in a regular Mac terminal to check GPU access:

```sh
"$HOME/.rageprompter/.venv/bin/python" -c 'import torch; print(torch.backends.mps.is_available())'
```

If Terminal prints True but the agent cannot access MPS, its sandbox may be blocking GPU access. Approve just the local renderer command if your client offers that option, or pipe your text to `"$HOME/.rageprompter/.venv/bin/python" "$HOME/.rageprompter/render.py"` in Terminal. The renderer also needs to save audio in ~/.rageprompter.
