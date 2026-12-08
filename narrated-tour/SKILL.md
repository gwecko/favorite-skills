---
name: narrated-tour
description: Make a narrated, animated presentation (a "tour") of a system, repo, setup or product area, published as a private Artifact page that plays like a voiced slide deck, with real screenshots of the running apps, builds that animate in time with the narration, captions and chapters. Use when asked for a narrated presentation, an animated deck, a voiced walkthrough of how something is set up, an onboarding tour, or "a presentation like the Goodwin on One Laptop one", even if the word "narrated" is missing. Not for PR proof videos of terminal sessions.
---

# Narrated tour

A five-to-eight-minute presentation that plays in the browser: one scene per narration clip, each scene's
elements appearing as the voice reaches them, screenshots of the real apps changing on cue, captions,
chapter links. The reference result is "Goodwin on One Laptop", a tour of goodwin-monorepo's local stack;
its page is `assets/example-tour.html` and its script `assets/example-script.txt`.

What makes it good is the process, not the template. In order of how much they matter:
1. **Every screen is real.** Screenshots come from the actual apps running with known data, signed in as
   real (test) people, at a crisp resolution. Never mock up a UI that exists.
2. **Every claim comes from a source.** Read the repo's own docs before writing a word, and keep a figure
   in the narration only if you saw it in a doc, a command's output or a screen.
3. **A story arc.** Why it matters, what it is, how it connects, see it working, how it is tested, how to
   use it day to day, why it matters again.
4. **Narration written to be heard**, then checked word for word by a transcriber.
5. **Checked before publishing:** every scene looked at once, playback tested, phone width looked at.

`SKILL` = this folder. `W` = a `tour/` directory in the session scratchpad.

## 0. Setup (once per machine)

Run `zsh $SKILL/scripts/doctor.sh` first. It checks all of the below and prints the fix for anything missing.

1. **An Apple Silicon Mac.** The voices run locally with mlx-audio, which needs an M-series chip.
2. **Command-line tools:** `brew install ffmpeg node python`. ffmpeg must include the MP3 encoder
   (Homebrew's does). Node 20 or later.
3. **The voice environment**, a Python venv at `~/tts-venv` (or set `TTS_VENV`):
   ```bash
   python3 -m venv ~/tts-venv
   ~/tts-venv/bin/pip install mlx-audio numpy
   ~/tts-venv/bin/pip install --only-binary=:all: spacy
   ~/tts-venv/bin/pip install misaki num2words
   ~/tts-venv/bin/pip install --only-binary=:all: phonemizer-fork espeakng-loader
   ```
   Install spaCy and the phonemizer as binaries, as above: on Homebrew's Python 3.14,
   `pip install 'misaki[en]'` fails because an add-on forces a source build.
   Models download from Hugging Face on first use into `~/.cache/huggingface`: the Qwen3-TTS 0.6B preset
   voices (about 4.7 GB), Whisper large-v3-turbo for the word check (about 3 GB), and only if you use
   them, Kokoro (about 0.7 GB) and the Qwen3-TTS 1.7B clone model (about 8.5 GB). Leave 10 GB free, or
   18 GB to clone your voice. The first narration run takes longer for that reason; run it
   in the background.
4. **The screenshot browser**, per tour, in `W`:
   ```bash
   mkdir -p $W/tool $W/shots $W/narration $W/prev && cp $SKILL/scripts/*.mjs $W/tool/
   cd $W/tool && npm init -y >/dev/null && npm i playwright-core
   npx playwright install chromium     # once per machine; skip if doctor.sh found one
   ```
   The scripts run from `$W/tool` so they find `playwright-core` there; nothing is installed in the repo.
5. **The apps you will show, running locally** with seeded or demo data and test logins. In
   goodwin-monorepo: `scripts/scenario-env.sh up` (stack, operators app, reseeded); every seeded account's
   password is in `seed/README.md`.

### Voices

`narrate.sh` takes the voice as its third argument:

| Voice | Argument | Notes |
|---|---|---|
| Qwen3 presets (default) | `qwen:Aiden`, `qwen:Ryan` | Native English, natural, copes with product names |
| Kokoro | `kokoro:am_michael`, `kokoro:af_heart` | Fast and small, but fails ("unsupported operand type(s) for +: 'NoneType'") on any word outside its dictionary, such as "localaws": spell those as spoken or use Qwen |
| Designed | `design:"A calm, friendly American narrator ..."` | Built from a description |
| Your own voice | `clone` with `VOICE_REF` and `VOICE_REF_TEXT` | See below |

Clone only your own voice, never a colleague's or a public figure's, even from a recording you have.
Avoid models whose weights are non-commercial (Fish Audio S2 Pro, Voxtral, XTTS v2) for work.

### Your own voice

Record about 30 seconds of yourself reading a paragraph in a quiet room, in the tone you want the tour
in (QuickTime → New Audio Recording works). Keep the exact words in a text file. Then make the
reference the clone uses: trimmed, mono, 24 kHz, peak at -1 dB:
```bash
ffmpeg -i my-voice.m4a -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm" -ac 1 -ar 24000 ~/voice-samples/me-clean.wav
export VOICE_REF=~/voice-samples/me-clean.wav VOICE_REF_TEXT=~/voice-samples/me.txt
```
If the text file does not match the recording word for word, the clone mumbles. When a tour uses your
cloned voice, say so in the page's footer.

## 1. Learn the subject from its sources

Read the docs the repo keeps for this (AGENT.md / CLAUDE.md, READMEs, a roadmap, architecture notes) and
list the folders. Note the real names, ports, commands, counts and people, because these are what make
the tour specific. Find existing evidence: test-run reports and screenshots (in goodwin-monorepo,
`runs/*/frames.tsv` captions each screenshot in `runs/*/evidence/`).

## 2. Plan the story

Twelve to sixteen scenes, 15 to 30 seconds each. A shape that works for "how this is set up":

| Scene | Job |
|---|---|
| Opening | What it is, in one line; the parts lighting up |
| Why (before) | The concrete pains of life without it |
| What you get (after) | The one command, and three promises |
| Layout | What lives where, and what it is not for |
| Architecture | An animated diagram: boxes, wires drawing in, data moving |
| How it starts | The tool or command, with the files it reads |
| The data | The known cast and records everyone starts from |
| One scene per UI | Signed in as a real test person, 4 or 5 screens each |
| End to end | One journey across the apps, as a strip of real screens |
| Tests | The layers, fastest first |
| Day to day | The handful of commands, and the workflow for a change |
| Closing | Why use this instead of your own setup; the first command to run |

Put the value case at both ends: the opening pair and the closing scene. Tell the user the scene list in
a few lines before building when the angle is not obvious.

## 3. Capture the screens

```bash
cd $W/tool
CAPTURE_PASSWORD=<test password from the seed> OUT=$W/shots node capture.mjs \
  --login http://localhost:3000/login dana@skyline-demo.test home=. trips=http://localhost:3000/quoterequests
OUT=$W/shots WAIT=2500 node capture.mjs dash-outbox='http://localhost:4566/_localaws/#Outbox'
node sheet.mjs $W/shots/sheet.png 5 $W/shots/*.jpg
```
`capture.mjs` prints each page's links, so the first run tells you which pages to capture next. Look at
the contact sheet and drop screens that are empty, loading, or on an onboarding page. Generate some
activity first if a dashboard is empty (in goodwin-monorepo, `make flows` fills localaws's Lambda runs,
outbox and queues; reseed afterwards with `make seed`). Enter only local test credentials, only on
localhost. Copy the chosen images into `$W/img`.

## 4. Write the narration

`$W/narration/script.txt`, one `id|text` line per scene, ids matching the page's `data-id`s.
- Relaxed and neutral. Say what the viewer is seeing and why it matters; no hype.
- Short sentences. Name what is on screen, in the order it appears.
- Say numbers and codes the way they are spoken: "twenty-seven thousand, seven hundred eighty-five
  dollars", "S Q S", "e two e", "compose dot goodwin". The screen keeps the exact values.
- Every figure must match the screen or a source. If you have not verified something (a startup time,
  say), leave it out.

```bash
zsh $SKILL/scripts/narrate.sh $W/narration/script.txt $W/narration/out qwen:Aiden
```
Run it in the background. It writes `<id>.mp3` and `durations.txt`, and reports Whisper's differences:
`replace` lines are usually spelling ("localaws" heard as "local os"); a `delete` or `insert` means a
skipped or repeated word, so re-generate that scene with `only=<id> zsh narrate.sh ...`.

## 5. Build the page

Copy `assets/example-tour.html` to `$W/<name>.html` and replace the scenes; keep the CSS tokens,
the controls and the script at the bottom. How it works:
- Each `<section class="scene" data-id data-title>` plays `audio/<id>.mp3`. `data-title` is its chapter name.
- Any element with `data-at=".4"` fades up when the narration is 40% through. Time the cues to the words:
  if the sentence naming a box starts halfway through the clip, give the box `data-at=".5"`.
- A browser frame with `<img data-shot=".3" data-u="localhost:3000/x">` switches screens and its address
  bar at those points; `data-cap` items beside it highlight in step.
- A `[data-cards]` strip with `data-card` cues and a `[data-rail]` of step names walks through a journey.
- SVG diagrams: `.wire` paths draw in, `animateMotion` circles move data along them.
- Before anyone presses Play, every scene shows fully built, so a paused or linked scene is readable.
  `#<id>` in the link opens that scene.
- Change the header, the gallery `<title>` (a short name), the footer (where the screens came from, and
  the voice used), and the palette tokens to suit the subject.

```bash
python3 $SKILL/scripts/build.py $W/<name>.html $W/narration/script.txt $W/narration/out $W/img $W/dist
```
It fills in the durations and caption text, copies only the images the page uses and every clip,
and prints the `files` map for publishing.

## 6. Check, once

```bash
cd $W/tool && node preview.mjs $W/dist/<name>.html $W/prev
node preview.mjs $W/dist/<name>.html $W/prev play <a scene id with screenshots>
```
Read `$W/prev/sheet.png` (every scene at rest) and `$W/prev/phone.png`. Fix overlaps, headings hidden
behind frames, text that runs off a scene, and scenes that leave the bottom third empty (the `mid`
class centers a text scene vertically). Rebuild and look once more at what changed, no more. The `play`
check should show the button as "Pause", the clock moving and a caption from that scene.

## 7. Publish

Publish `$W/dist/<name>.html` with the Artifact tool: `root` set to `$W/dist`, `files` from `build.py`'s
map, `icon` "video", a one-sentence `description`. Audio must be `.mp3` (artifacts do not serve `.m4a`).
To change a scene later, re-run `narrate.sh` with `only=<id>`, rebuild, and publish the same file path.

## Reporting

Lead with the link and say it is private until shared. List the scenes in a short table, say what was
checked (word check, playback, every scene looked at) and what was not (nobody has listened to it all the
way through), and name any scene Whisper flagged so the user can listen to it.
