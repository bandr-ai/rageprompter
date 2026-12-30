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

This is an unofficial synthetic voice inspired by xQc. It is not a recording of him or an endorsement. Label generated speech as synthetic. Do not present it as a real statement by the speaker.

## Run it locally

[Install RagePrompter for Claude Code or Codex](https://github.com/bandr-ai/rageprompter#install) on an Apple Silicon Mac. The agent writes the text. The speech model runs locally.

The merged checkpoint includes the full-strength adapter. Load it once, without any additional LoRA or reference audio. The installer downloads this model for you. To install from a local copy instead, run the following from the RagePrompter repository.

```sh
RAGEPROMPTER_MERGED_DIR="/absolute/path/to/model" bash install.sh
```

## Training

[OpenTrain](https://github.com/bandr-ai/opentrain#quickstart) trained a rank-16 LoRA on the language and diffusion components of [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2/tree/7936080b41163874f38610f46f438e2c0757f9fd). The dataset comprised 1,444 English speech clips from xQc stream recordings and transcripts, about 4.18 hours. Training used one H100 for 1,000 updates with an effective batch size of 16. The training loader reported zero reference batches and zero audio prompt tokens.

Short lines can lose opening sounds or change words. Different seeds can change the voice, background noise and delivery. Listen before sharing. The model produces speech only and cannot execute coding tasks.
