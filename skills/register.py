import os,shutil,time
from pathlib import Path
home=Path.home()
backup=home/'.rageprompter/backups'/str(time.time_ns())
for agent,key in [('codex','CODEX_HOME'),('claude','CLAUDE_CONFIG_DIR')]:
    for name in ['rage','rage-voice']:
        dest=Path(os.getenv(key,home/('.'+agent)))/'skills'/name
        if dest.is_symlink(): raise SystemExit(f'Refusing symlink {dest}')
        if dest.exists(): shutil.copytree(dest,backup/agent/name)
        dest.mkdir(parents=True,exist_ok=True)
        text=Path(__file__).with_name('template.md').read_text().replace('name: rage\n',f'name: {name}\n').replace('Rewrite a coding request as a frustrated spoken rant.', 'Write and play a synthetic rant locally with V3 LoRA.').replace('No heading, explanation, code changes or tool calls.', 'Display it and run local playback below. No code changes.')
        if agent=='claude': text=text.replace('---\nname:', '---\ndisable-model-invocation: true\nname:')
        text+="""
## Required local playback
Keep visual emphasis in the displayed rant. For playback only, read the same words in context and use normal sentence case. Preserve technical names. Use spaced letters for deliberate spelling or an ambiguous initialism ("the IT department" becomes "the I T department", "pour IT IN" becomes "pour it in"). Keep SSD as SSD. Use punctuation for stress. Never change numbers, negations, wording or the original coding request. Do this in the same writing pass.
For every invocation, write the rant yourself, show it and immediately run this exact shell pattern, replacing the sample line with just the rant (under 1200 characters). Use a quoted heredoc with a unique delimiter absent from the rant. Never interpolate text into commands. No Modal, external TTS or separate skill. Use only non-sensitive speech. With --do start playback in background if available and continue the original task. Check the exit status before claiming playback. Report failures and the WAV path if available.

    "$HOME/.rageprompter/.venv/bin/python" "$HOME/.rageprompter/render.py" <<'RAGE_END_84'
    finished rant here
    RAGE_END_84
"""
        (dest/'SKILL.md').write_text(text)
        if agent=='codex':
            (dest/'agents').mkdir(exist_ok=True)
            (dest/'agents/openai.yaml').write_text(f'interface:\n  display_name: "{name}"\n  short_description: "Write and play a synthetic coding rant locally"\n  default_prompt: "Use ${name} to speak my complaint."\npolicy:\n  allow_implicit_invocation: false\n')
        print('Installed',dest)
print('Prior skills backed up at',backup)
