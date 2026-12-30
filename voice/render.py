import json, re, os, sys, subprocess, hashlib, tempfile, shlex
from pathlib import Path

AFPLAY = '/usr/bin/afplay'
DEMO_INPUT = 'I’m trying to save SSD space and you keep fucking it up. Also Siri is dumb and stupid.'
DEMO_TEXT = "My SSD space. I'm trying to save it, I'm trying to use as little as possible, and you keep fucking it up! It's like I'm on a tiny little boat, I'm scooping water out with my hands, and I look over and you've got a bucket. Finally, thank god, he's got a bucket. And you're pouring it IN. Why are you pouring it in? We're in the same boat! As little as possible. Please. That's all I want, just use as little as possible. And Siri. Siri's dumb. No, dumb AND stupid, I need both, I tried it with just the one and it felt like I was letting her off easy."


def say(*args):
    print(*args, flush=True)


def play(out, after=()):
    """Play the saved WAV, then print `after`. Nothing in `after` reaches stdout before afplay returns."""
    replay = 'Replay: afplay ' + shlex.quote(str(out))
    say('Playing synthetic voice:', out)
    try:
        code = subprocess.run([AFPLAY, str(out)]).returncode
    except KeyboardInterrupt:
        sys.exit(f'Playback interrupted. Audio saved at {out}\n{replay}')
    except OSError as e:
        sys.exit(f'Playback failed to start ({e}). Audio saved at {out}\n{replay}')
    if code:
        sys.exit(f'Playback failed (afplay exit {code}). Audio saved at {out}\n{replay}')
    say('Playback completed')
    for line in after:
        say(line)


V5_SHA = 'f817d0809f8219d9e0e2682268ca6460a404e6e4b91dbdca6fec7bd26a38e57e'


CONFIG = Path('model.json')


def overrides():
    return {key: os.environ['RAGEPROMPTER_MERGED_' + key] for key in ('DIR', 'REPO', 'REVISION')
            if os.getenv('RAGEPROMPTER_MERGED_' + key)}


def save_model():
    settings = overrides()
    if not settings:
        CONFIG.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile('w', dir='.', delete=False) as tmp:
        json.dump(settings, tmp)
    os.replace(tmp.name, CONFIG)


def resolve_model(setup):
    settings = overrides()
    if not settings and not setup and CONFIG.exists():
        settings = json.loads(CONFIG.read_text())
    local = settings.get('DIR')
    repo = settings.get('REPO')
    revision = settings.get('REVISION')
    if local:
        folder = Path(local).expanduser()
        if not folder.is_absolute() or not (folder / 'model.safetensors').is_file():
            sys.exit('RAGEPROMPTER_MERGED_DIR must be an absolute path to a merged snapshot')
        return str(folder), False
    use_adapter = not (repo or revision)
    if use_adapter:
        repo = 'openbmb/VoxCPM2'
        revision = '7936080b41163874f38610f46f438e2c0757f9fd'
        weights = Path('adapter/lora_weights.safetensors')
        if not weights.is_file() or hashlib.sha256(weights.read_bytes()).hexdigest() != V5_SHA:
            sys.exit('Missing or invalid V5 adapter. Run bash install.sh again.')
    elif not repo or not re.fullmatch('[0-9a-f]{40}', revision or ''):
        sys.exit('Set RAGEPROMPTER_MERGED_REPO and RAGEPROMPTER_MERGED_REVISION (full commit SHA)')
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import LocalEntryNotFoundError
    try:
        path = snapshot_download(repo, revision=revision, ignore_patterns=['*.md'], local_files_only=not setup)
    except LocalEntryNotFoundError:
        sys.exit('Model cache missing. Run bash install.sh again with internet access.')
    return path, use_adapter


def main():
    os.chdir(Path(__file__).resolve().parent)
    os.environ['VOXCPM_MPS_DTYPE'] = 'float32'
    setup = sys.argv[1:] == ['--setup']
    if not setup: os.environ['HF_HUB_OFFLINE'] = '1'
    import torch, fcntl
    if not torch.backends.mps.is_available(): sys.exit("Apple Silicon MPS required")
    lock = open('.play.lock', 'a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        say('Waiting for another rant to finish')
        fcntl.flock(lock, fcntl.LOCK_EX)
    path, use_adapter = resolve_model(setup)
    text = DEMO_TEXT if setup else sys.stdin.read().strip()
    if not 1 <= len(text) <= 1200: sys.exit('Expected 1 to 1200 characters on stdin')
    from speech import speech_text
    text = speech_text(text)
    say('Rendering a sample rant locally. Check your volume.' if setup else 'Rendering locally. Long rants can take a minute or more.')
    import numpy as np, soundfile as sf
    from voxcpm import VoxCPM
    options = {'lora_weights_path': 'adapter'} if use_adapter else {}
    model = VoxCPM.from_pretrained(path, load_denoiser=False, optimize=False, device='mps', **options)
    tm = model.tts_model
    if use_adapter:
        layers = [m for m in tm.modules() if hasattr(m, '_base_scaling') and hasattr(m, 'scaling')]
        if len(layers) != 192: sys.exit('Wrong LoRA layer count')
        model.set_lora_enabled(True)
    with torch.inference_mode():
        parts = []
        for word in text.split():
            if not parts or len(parts[-1]) + len(word) > 190 or (len(parts[-1]) > 100 and parts[-1][-1] in '.?!'):
                parts.append(word)
            else: parts[-1] += ' ' + word
        audio = []
        for i, part in enumerate(parts):
            cap = max(80, len(part.split()) * 5)
            chunks = [item[0].squeeze().float().cpu().numpy() for item in tm.generate_with_prompt_cache_streaming(target_text=part, prompt_cache=None, min_len=2, max_len=cap, inference_timesteps=10, cfg_value=2., retry_badcase=False, seed=1000 + i)]
            if len(chunks) >= cap: sys.exit('Generation did not stop normally')
            audio.extend(chunks)
        wav = np.concatenate(audio)
        if not np.isfinite(wav).all() or abs(wav).max() < .001: sys.exit('Invalid audio')
        out = Path('last.wav').resolve()
        with tempfile.NamedTemporaryFile(dir='.', suffix='.wav', delete=False) as tmp:
            sf.write(tmp.name, wav / max(1, abs(wav).max() / .98), tm.sample_rate)
        os.replace(tmp.name, out)
    play(out, ['Demo input  → ' + DEMO_INPUT, 'Sample rant → ' + DEMO_TEXT] if setup else ())
    if setup: save_model()


if __name__ == '__main__':
    main()
