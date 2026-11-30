---
name: openmontage
description: Make full videos with OpenMontage (calesthio/OpenMontage), an agentic video studio built on Remotion, Piper voice, HyperFrames and ffmpeg. Use when the user asks for a produced video, explainer, trailer, reel or montage from an idea or script, or mentions OpenMontage. Sets it up first when it is missing.
---

# OpenMontage

OpenMontage lives outside this repo (AGPL-3.0, about 1 GB once set up) at
`/home/user/tools/OpenMontage`. Work inside that folder and follow its own
`AGENT_GUIDE.md` and `CLAUDE.md`; they define the pipelines.

## Set up (when the folder is missing)

```bash
mkdir -p /home/user/tools && cd /home/user/tools
git clone --depth 1 https://github.com/calesthio/OpenMontage.git
cd OpenMontage && make setup
```

Piper voices normally download from Hugging Face, which cloud sessions
block. Get them from the sherpa-onnx GitHub release instead:

```bash
mkdir -p ~/.piper/models /tmp/piper && cd /tmp/piper
curl -sSL -o en.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-en_US-lessac-medium.tar.bz2
curl -sSL -o ar.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-ar_JO-kareem-medium.tar.bz2
tar -xjf en.tar.bz2 && tar -xjf ar.tar.bz2
cp vits-piper-*/*.onnx vits-piper-*/*.onnx.json ~/.piper/models/
```

## Run

Put the virtual environment first on PATH in every command, or the `piper`
voice is reported as unavailable:

```bash
cd /home/user/tools/OpenMontage && export PATH="$PWD/.venv/bin:$PATH"
make preflight        # lists which tools are available
```

Voices: `en_US-lessac-medium` (English) and `ar_JO-kareem-medium` (Arabic).
For Arabic narration, write the text with tashkeel; pronunciation is much
better.

## What works without keys

3D worlds (three.js), character animation, video editing and stitching,
subtitles, colour grading, audio mixing, reframing, Piper voice, Remotion
and HyperFrames rendering. AI images, AI video clips, music and premium
voices need provider keys in `.env` (fal, Replicate, Kling, ElevenLabs,
Pexels, Pixabay ...), and their hosts must be allowed in the environment.
Ask the user before adding any paid provider.
