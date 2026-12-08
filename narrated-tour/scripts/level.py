# Level narration: every phrase (speech between pauses of 200 ms or more) is
# brought to one RMS target, the gain moves only inside the pauses, and a
# look-ahead limiter keeps peaks under the ceiling. Length is unchanged.
# usage: level.py <in.wav> <out.wav> [target_dbfs]
import sys, wave
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d

src, dst = sys.argv[1], sys.argv[2]
target_db = float(sys.argv[3]) if len(sys.argv) > 3 else -20.0
CEILING = 10 ** (-1.0 / 20)            # -1 dBFS
MAX_BOOST_DB, MAX_CUT_DB = 12.0, 8.0

w = wave.open(src); sr = w.getframerate(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768

hop = int(sr * 0.02)                   # 20 ms frames
frames = len(x) // hop
rms = np.sqrt((x[: frames * hop].reshape(frames, hop) ** 2).mean(1))
db = 20 * np.log10(rms + 1e-9)
voiced = db > max(db.max() - 35, -50)

# Phrases: voiced runs, merging across gaps shorter than 200 ms.
phrases, start, gap = [], None, 0
for i, v in enumerate(voiced):
    if v:
        if start is None: start = i
        end, gap = i, 0
    elif start is not None:
        gap += 1
        if gap >= 10:
            phrases.append((start, end)); start = None
if start is not None: phrases.append((start, end))
# A click or breath shorter than 0.3 s is not a phrase: it takes the pause's gain.
phrases = [(a, b) for a, b in phrases if (b - a + 1) * 0.02 >= 0.3]

def level_db(a, b):
    seg = x[a * hop:(b + 1) * hop]
    return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)

gains = [float(np.clip(target_db - level_db(a, b), -MAX_CUT_DB, MAX_BOOST_DB)) for a, b in phrases]

# Gain curve in dB: constant over each phrase, a linear ramp across each pause.
curve = np.empty(len(x))
first_a = phrases[0][0] * hop
curve[:first_a] = gains[0]
for k, ((a, b), g) in enumerate(zip(phrases, gains)):
    s, e = a * hop, min(len(x), (b + 1) * hop)
    curve[s:e] = g
    if k + 1 < len(phrases):
        ns = phrases[k + 1][0] * hop
        curve[e:ns] = np.linspace(g, gains[k + 1], max(ns - e, 0), endpoint=False)
    else:
        curve[e:] = g
y = x * 10 ** (curve / 20)

# Look-ahead limiter: 5 ms window, 50 ms release smoothing.
need = np.minimum(1.0, CEILING / (np.abs(y) + 1e-12))
need = minimum_filter1d(need, size=int(sr * 0.005) * 2 + 1)
need = np.minimum(need, uniform_filter1d(need, size=int(sr * 0.05)))
y = np.clip(y * need, -CEILING, CEILING)

o = wave.open(dst, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close()
print(f"{src.split('/')[-1]:16s} phrases {len(phrases):2d} gain {min(gains):+5.1f} to {max(gains):+5.1f} dB "
      f"limited {np.mean(need < 0.999) * 100:4.1f}% of samples")
