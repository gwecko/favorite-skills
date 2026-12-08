#!/bin/zsh
# Checks everything the narrated tour needs and says how to fix what is missing.
# usage: doctor.sh [work dir]   (with a work dir, also checks its tool/ install)
W=${1:-}
VENV=${TTS_VENV:-$HOME/tts-venv}
HF=${HF_HOME:-$HOME/.cache/huggingface}/hub
bad=0
ok()   { print "  ok    $1" }
miss() { print "  MISS  $1\n        fix: $2"; bad=$((bad + 1)) }

print "machine"
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] && ok "Apple Silicon Mac" \
  || miss "not an Apple Silicon Mac: mlx-audio (the voices) needs one" "use a Mac with an M-series chip"

print "tools"
command -v ffmpeg >/dev/null && ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libmp3lame \
  && ok "ffmpeg with MP3 encoder" || miss "ffmpeg with libmp3lame" "brew install ffmpeg"
command -v ffprobe >/dev/null && ok "ffprobe" || miss "ffprobe" "brew install ffmpeg"
v=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null)
[[ -n $v && $v -ge 20 ]] && ok "node $v" || miss "Node 20 or later" "brew install node"
command -v python3 >/dev/null && ok "python3 $(python3 -V | cut -d' ' -f2)" || miss "python3" "brew install python"

print "voice (TTS venv at $VENV)"
[[ -x $VENV/bin/mlx_audio.tts.generate ]] && ok "mlx-audio" \
  || miss "mlx-audio" "python3 -m venv $VENV && $VENV/bin/pip install mlx-audio"
$VENV/bin/python -c 'import misaki, num2words' 2>/dev/null && ok "Kokoro text front end (misaki)" \
  || miss "misaki / num2words (Kokoro)" "$VENV/bin/pip install --only-binary=:all: spacy && $VENV/bin/pip install misaki num2words && $VENV/bin/pip install --only-binary=:all: phonemizer-fork espeakng-loader"
$VENV/bin/python -c 'import numpy' 2>/dev/null && ok "numpy" || miss "numpy" "$VENV/bin/pip install numpy"
for m in Qwen3-TTS-12Hz-0.6B-CustomVoice-bf16 whisper-large-v3-turbo-asr-fp16; do
  [[ -d $HF/models--mlx-community--$m ]] && ok "model $m cached" \
    || print "  note  model $m not downloaded yet; the first narrate.sh run fetches it"
done
[[ -d $HF/models--mlx-community--Qwen3-TTS-12Hz-1.7B-Base-bf16 ]] && ok "voice-clone model cached" \
  || print "  note  voice-clone model (Qwen3-TTS 1.7B Base, about 8.5 GB) downloads on first 'clone' use"

print "browser"
CHROME_FOUND=$(ls -d $HOME/Library/Caches/ms-playwright/chromium-*/chrome-mac*/*.app 2>/dev/null | tail -1)
[[ -n ${CHROME:-$CHROME_FOUND} ]] && ok "Chromium for screenshots" || miss "Chromium" "npx playwright install chromium"
if [[ -n $W ]]; then
  [[ -d $W/tool/node_modules/playwright-core ]] && ok "playwright-core in $W/tool" \
    || miss "playwright-core in $W/tool" "see the skill's setup step 4"
fi

if [[ -n ${VOICE_REF:-} ]]; then
  print "your voice"
  [[ -s $VOICE_REF ]] && ok "VOICE_REF $VOICE_REF" || miss "VOICE_REF file" "record one: see the skill's 'Your own voice'"
  [[ -s ${VOICE_REF_TEXT:-} ]] && ok "VOICE_REF_TEXT" || miss "VOICE_REF_TEXT (exact words of the recording)" "write them to a .txt file"
fi

(( bad )) && { print "\n$bad thing(s) to fix"; exit 1 } || print "\nready"
