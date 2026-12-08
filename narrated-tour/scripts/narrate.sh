#!/bin/zsh
# Voices a narration script (one "id|text" line per scene), checks every clip
# against its text with Whisper, levels it, and writes <out>/<id>.mp3 plus
# <out>/durations.txt. Apple Silicon only (mlx-audio).
# usage: narrate.sh <script.txt> <out dir> [voice]
#   voice: qwen:<Speaker> (default qwen:Aiden)   kokoro:<voice> e.g. kokoro:am_michael (fast, but
#          fails on words outside its dictionary, such as product names)
#          design:"<voice description>"
#          clone   your own voice: set VOICE_REF (a clean wav of you, 10-30 s) and
#                  VOICE_REF_TEXT (a file with its exact words). Only ever your own voice.
#   only=<id,id> in the environment re-generates just those scenes.
set -e
SCRIPT=${1:A}; OUT=${2:A}; VOICE=${3:-qwen:Aiden}
VENV=${TTS_VENV:-$HOME/tts-venv}
HERE=${0:A:h}
[[ -x $VENV/bin/mlx_audio.tts.generate ]] || { print -u2 "no TTS venv at $VENV: see the skill's setup section"; exit 1 }
mkdir -p $OUT/raw $OUT/logs
cp $SCRIPT $OUT/script.txt && SCRIPT=$OUT/script.txt   # a frozen copy: edits mid-run would shift the reader
gen() {  # gen <id> <text>
  local -a args
  case $VOICE in
    clone)
      [[ -s ${VOICE_REF:-} && -s ${VOICE_REF_TEXT:-} ]] || { print -u2 "clone needs VOICE_REF and VOICE_REF_TEXT"; return 1 }
      args=(--model mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16 --lang_code en --ref_audio $VOICE_REF --ref_text "$(<$VOICE_REF_TEXT)") ;;
    kokoro:*) args=(--model mlx-community/Kokoro-82M-bf16 --lang_code a --voice ${VOICE#kokoro:}) ;;
    qwen:*)   args=(--model mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-bf16 --lang_code en --voice ${VOICE#qwen:}) ;;
    design:*) args=(--model mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-bf16 --lang_code en --instruct "${VOICE#design:}") ;;
    *) print -u2 "unknown voice: $VOICE"; return 1 ;;
  esac
  $VENV/bin/mlx_audio.tts.generate "${args[@]}" --text "$2" --output_path $OUT/raw \
    --file_prefix $1 --join_audio > $OUT/logs/$1.log 2>&1 < /dev/null
  [[ -s $OUT/raw/$1.wav ]] || { print -u2 "$1: no audio, see $OUT/logs/$1.log"; return 1 }
}
while IFS='|' read -r id text; do
  [[ -z $id || $id == \#* ]] && continue
  [[ -n $only && ",$only," != *",$id,"* ]] && continue
  gen $id "$text"
  print "$id generated"
done < $SCRIPT
$VENV/bin/python -I $HERE/check_narration.py $SCRIPT $OUT
: > $OUT/durations.txt
while IFS='|' read -r id text; do
  [[ -z $id || $id == \#* ]] && continue
  $VENV/bin/python -I $HERE/level.py $OUT/raw/$id.wav $OUT/$id.wav
  # MP3: artifact pages serve .mp3 but not .m4a.
  ffmpeg -y -loglevel error -i $OUT/$id.wav -codec:a libmp3lame -q:a 4 $OUT/$id.mp3
  print "$id $(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/$id.mp3)" >> $OUT/durations.txt
done < $SCRIPT
cat $OUT/durations.txt
