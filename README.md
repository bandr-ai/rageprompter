# RagePrompter

Turn a one-line coding complaint into a full-blown spoken meltdown.

RagePrompter runs inside **Claude Code** and **Codex**. Your agent writes the rant, your Mac reads it out loud, and with `--do` the agent gets to work on your original request.

https://github.com/user-attachments/assets/ed8a7245-37c2-40cf-92fd-efc5d95844e9

## Install

Paste this into Claude Code or Codex.

```text
Install https://github.com/bandr-ai/rageprompter following INSTALL.md.
Play the SSD demo and give me a command to try in a fresh session.
```

You’ll need an Apple Silicon Mac, access to this repo and room for a 5 GB model plus dependencies. Speech runs locally. Tested on an M5 Pro with 24 GB of unified memory. Other M-series Macs are unverified. [Manual setup and troubleshooting →](INSTALL.md)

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

Your coding agent handles the writing. [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) generates speech on your Mac with the V3c LoRA adapter at half strength. Longer rants can take a minute or more to render.
