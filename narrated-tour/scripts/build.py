"""Fills a tour page with its narration and gathers what it publishes into one folder.
usage: build.py <tour.html> <script.txt> <narration dir> <img dir> <dist dir>
Writes <dist>/<name>.html (with __DURATIONS__ and __TEXT__ filled), copies the images the page
references into <dist>/img and the scene clips into <dist>/audio, and prints the `files` map for
the Artifact publish. Fails if a referenced image or a scene's clip is missing."""
import json, os, re, shutil, sys

page, script, narr, imgdir, dist = sys.argv[1:6]
src = open(page).read()
text = dict(l.rstrip("\n").split("|", 1) for l in open(script) if "|" in l and not l.startswith("#"))
dur = {}
for l in open(f"{narr}/durations.txt"):
    k, v = l.split(); dur[k] = round(float(v), 2)

scenes = re.findall(r'class="scene[^"]*"[^>]*data-id="([^"]+)"', src)
missing = [s for s in scenes if s not in dur]
if missing: sys.exit(f"no narration for scenes: {missing}")
extra = [s for s in text if s not in scenes]
if extra: print("warning: script lines with no scene:", extra)

os.makedirs(f"{dist}/img", exist_ok=True); os.makedirs(f"{dist}/audio", exist_ok=True)
files = {}
for name in sorted(set(re.findall(r'src="img/([^"]+)"', src))):
    shutil.copy(f"{imgdir}/{name}", f"{dist}/img/{name}"); files[f"img/{name}"] = f"img/{name}"
for s in scenes:
    shutil.copy(f"{narr}/{s}.mp3", f"{dist}/audio/{s}.mp3"); files[f"audio/{s}.mp3"] = f"audio/{s}.mp3"

out = src.replace("__DURATIONS__", json.dumps(dur)).replace("__TEXT__", json.dumps(text))
name = os.path.basename(page)
open(f"{dist}/{name}", "w").write(out)
total = sum(dur[s] for s in scenes)
size = sum(os.path.getsize(f"{dist}/{f}") for f in files) / 1e6
print(f"{dist}/{name}: {len(scenes)} scenes, {total / 60:.1f} min, {len(files)} files, {size:.1f} MB")
print(json.dumps(files))
