---
license: apache-2.0
base_model: openbmb/VoxCPM2
pipeline_tag: text-to-speech
language:
- en
tags:
- voxcpm2
- rageprompter
---

# RagePrompter

Give it a coding rant. It reads it out loud from text alone.

This is a synthetic voice inspired by xQc.

## Run it locally

[Install RagePrompter for Claude Code or Codex](https://github.com/bandr-ai/rageprompter#install) on an Apple Silicon Mac. The agent writes the text. The speech model runs locally.

The merged checkpoint includes the full-strength adapter. Load it once, without any additional LoRA or reference audio. The installer downloads this model for you. To install from a local copy instead, run the following from the RagePrompter repository.

```sh
RAGEPROMPTER_MERGED_DIR="/absolute/path/to/model" bash install.sh
```

## Run it on Linux, Windows or without a GPU

The `/rage` installer is Mac only. The model runs anywhere [VoxCPM](https://github.com/OpenBMB/VoxCPM) does. It uses an NVIDIA GPU if you have one (about 8 GB of VRAM) and falls back to the CPU, which is slower and needs about 10 GB of free memory.

```sh
pip install voxcpm==2.0.3 torch==2.8.0 torchaudio==2.8.0
```

On a minimal Linux install, also run `apt install libgomp1`.

```python
import soundfile as sf
from voxcpm import VoxCPM

model = VoxCPM.from_pretrained("bandr-ai/rageprompter", load_denoiser=False, optimize=False)
wav = model.generate(text="Bro, I asked you to rename one file. Why did you delete the whole folder?")
sf.write("rant.wav", wav, model.tts_model.sample_rate)
```

Keep each line under about 190 characters. If a take drops words, run it again. We tested this on a Mac and on ARM Linux with only a CPU. We haven't tested NVIDIA, Intel or AMD Linux, or Windows yet.

## Training

[OpenTrain](https://github.com/bandr-ai/opentrain#quickstart) trained a rank-16 LoRA on the language and diffusion components of [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2/tree/7936080b41163874f38610f46f438e2c0757f9fd). The dataset comprised 1,444 English speech clips from xQc stream recordings and transcripts, about 4.18 hours. Training used one H100 for 1,000 updates with an effective batch size of 16. The training loader reported zero reference batches and zero audio prompt tokens.

Short lines can lose opening sounds or change words. Different seeds can change the voice, background noise and delivery. Listen before sharing. The model produces speech only and cannot execute coding tasks.
