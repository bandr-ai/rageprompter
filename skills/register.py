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
        text=Path(__file__).with_name('template.md').read_text().replace('name: rage\n',f'name: {name}\n')
        if agent=='claude': text=text.replace('---\nname:', '---\ndisable-model-invocation: true\nname:')
        (dest/'SKILL.md').write_text(text)
        if agent=='codex':
            (dest/'agents').mkdir(exist_ok=True)
            (dest/'agents/openai.yaml').write_text(f'interface:\n  display_name: "{name}"\n  short_description: "Speak a coding rant locally, then print it"\n  default_prompt: "Use ${name} to speak my complaint."\npolicy:\n  allow_implicit_invocation: false\n')
        print('Installed',dest)
print('Prior skills backed up at',backup)
