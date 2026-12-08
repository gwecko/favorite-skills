# Transcribes each raw clip with Whisper and compares it with the script.
# "replace" differences are almost always spelling (digits, "Jet Linx" as
# "jetlynx"); a "delete" or "insert" means skipped or extra words: re-generate
# that section (only=<id> narrate.sh ...). Also flags long pauses and clips that
# fade, which level.py then evens out.
# usage: check_narration.py <script.txt> <out dir>   (run with the TTS venv python)
import difflib, os, re, subprocess, sys, wave
import numpy as np

script_path, out = sys.argv[1], sys.argv[2]
venv_bin = os.path.dirname(sys.executable)
STT = 'mlx-community/whisper-large-v3-turbo-asr-fp16'   # the plain conversion lacks tokenizer files
lines = [l.rstrip('\n').split('|', 1) for l in open(script_path) if '|' in l and not l.startswith('#')]
os.makedirs(f'{out}/stt', exist_ok=True)

def words(s):
    return re.findall(r"[a-z0-9']+", s.lower().replace('-', ' '))

def pauses(path):
    w = wave.open(path); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    win = int(sr * 0.05); k = len(a) // win
    rms = np.sqrt((a[:k * win].reshape(k, win) ** 2).mean(1)); quiet = rms <= rms.max() * 0.03
    v = np.where(~quiet)[0]; best = cur = 0
    for q in quiet[v[0]:v[-1] + 1]:
        cur = cur + 1 if q else 0; best = max(best, cur)
    return len(a) / sr, best * 0.05

problems = 0
for sid, text in lines:
    wav = f'{out}/raw/{sid}.wav'
    subprocess.run([f'{venv_bin}/mlx_audio.stt.generate', '--model', STT, '--audio', wav,
                    '--output-path', f'{out}/stt/{sid}', '--format', 'txt', '--language', 'en'],
                   check=True, capture_output=True)
    heard = open(f'{out}/stt/{sid}.txt').read()
    ops = [op for op in difflib.SequenceMatcher(None, words(text), words(heard)).get_opcodes() if op[0] != 'equal']
    a, b = words(text), words(heard)
    serious = [op for op in ops if op[0] in ('delete', 'insert')]
    length, pause = pauses(wav)
    flag = 'CHECK' if serious or pause > 1.5 else 'ok'
    problems += flag != 'ok'
    print(f"{sid:12s} {flag:5s} {length:5.1f}s longest pause {pause:3.1f}s")
    for op, i1, i2, j1, j2 in ops:
        print(f"    {op:7s} script: {' '.join(a[i1:i2])!r} heard: {' '.join(b[j1:j2])!r}")
print(f"{problems} section(s) to listen to" if problems else "all sections match the script")
