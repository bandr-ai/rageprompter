# RagePrompter

Turn a one-line coding complaint into a full-blown spoken meltdown.

RagePrompter runs inside **Claude Code** and **Codex**. Your agent writes the rant, your Mac reads it out loud, and with `--do` the agent gets to work on your original request.

It’s a synthetic voice inspired by xQc. We trained the voice entirely with **[OpenTrain](https://github.com/bandr-ai/opentrain)**. [Train your own model →](https://github.com/bandr-ai/opentrain#quickstart)

## Install

Paste this into Claude Code or Codex.

```text
Install RagePrompter from https://github.com/bandr-ai/rageprompter. Follow INSTALL.md, download the model, play the SSD demo and give me one command to try in a fresh session.
```

You’ll need an Apple Silicon Mac, access to this repo and room for a 5 GB model plus dependencies. Speech runs locally. [Manual setup and troubleshooting →](INSTALL.md)

On Linux or Windows? The `/rage` command is Mac only for now, but you can [run the voice model yourself](https://huggingface.co/bandr-ai/rageprompter#run-it-on-linux-windows-or-without-a-gpu).

## Hear it

Click the demo to play it with sound. This is the model you’ll install, reading from text alone. The installer plays the same rant.

[![RagePrompter reading the SSD rant. Click to play with sound.](assets/demo.gif)](https://github.com/bandr-ai/rageprompter/blob/main/assets/demo.mp4)

## Examples

### Let it rip

Type `/rage` in Claude Code or `$rage` in Codex. By default, it writes and plays the rant without touching your code.

```text
/rage im out here trying to save my ssd space and sue aas littel as possieb l but u keep fuckign it up

also siri is dumb and stupid
```

**What came out**

> It’s like I’m on a tiny little boat, I’m scooping water out with my hands, and I look over and you’ve got a bucket.
>
> Finally, thank god, he’s got a bucket.
>
> **And you’re pouring it IN.** Why are you pouring it in? We’re in the same boat!

And about twenty seconds in, it remembers Siri.

> And Siri. Siri’s dumb. No, dumb AND stupid, I need both. I tried it with just the one and it felt like I was letting her off easy.

### Put it to work

```text
$rage --do Find out what’s eating my SSD space. Show me the biggest folders. Don’t delete anything.
```

The agent plays the rant first and starts on the request once playback ends. The original request sets the limits. Here it can report folder sizes and leave every file in place.

### Keep the surprise

The rant reaches the speech renderer as a normal, visible shell command. If you expand that tool call, for example the Bash preview in Claude Code, it shows the full text before you hear it. Leave it collapsed to hear it first.

### Replay the last rant

```sh
afplay "$HOME/.rageprompter/last.wav"
```

## Under the hood

Your coding agent handles the writing. [RagePrompter](https://huggingface.co/bandr-ai/rageprompter), our fine-tune of [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2), generates speech on your Mac. You don’t need a voice recording or a hosted inference account. Longer rants can take a minute or more to render.

## How we trained it

Six speech models, roughly 196 hours of xQc recordings, and one question. Can you teach a model the difference between a pause and someone trying to get the next word out?

Our first dataset had 17.7 hours of distinct clips. We filtered noise, caught reuploads leaking into validation and kept the stutters. We tried pause annotations, oversampled 96 clips with shifts in delivery and trained a separate variant to nail the first three seconds using 87 short openings. We also tested splitting rants by thought instead of sentence.

An earlier version heard the same 7.76-second voice clip before every rant. What happens when you take that clip away? The speaker could change halfway through the script.

For the current model, we started again from VoxCPM2. We gave [OpenTrain](https://github.com/bandr-ai/opentrain#quickstart) **1,444 clips (4.18 hours)** and their transcripts. It trained a LoRA for **1,000 steps on one H100** in about 38 minutes. We checked every batch to make sure the model never got a second recording to copy.

We tried five takes each of ten lines. One of the hardest was a single word. Ask for “Bro.” and one take came back as “Well.” Very short lines can still go off script.
