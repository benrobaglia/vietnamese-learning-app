"""Outline a pronunciation tape: drill announcements and the speech islands inside each drill.
usage: outline.py <16k wav> <words json> [from_s to_s]   (with a range: print every island)"""
import sys, json, re, wave
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
import pitch, tonelib as T

wav, wj = sys.argv[1], sys.argv[2]
rng = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else None
w = wave.open(wav, "rb"); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0; w.close()

def islands(a, sr, merge=0.12, minlen=0.10):
    hop = sr // 100; n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12))
    thr = max(np.percentile(db, 10) + 14, -46.0)
    act = db > thr; out = []; i = 0
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]: j += 1
            out.append([i / 100, j / 100]); i = j
        else: i += 1
    m = []
    for s, e in out:
        if m and s - m[-1][1] < merge: m[-1][1] = e
        else: m.append([s, e])
    return [(s, e) for s, e in m if e - s >= minlen]

def is_beep(s, e):
    seg = a[int(s * sr):int(e * sr)]
    if len(seg) < 800 or e - s > 1.6: return False
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr); pk = f[sp.argmax()]
    return T.is_beep(a, sr, s, e)

segs = json.load(open(wj, encoding="utf-8"))["segments"]
ANN = re.compile(r"(?i)\b(tone|drill|chart|tape|familiar|mimic|recogni|discrim|expansion|sequence)")
ann = [(s["start"], s["end"], s["text"]) for s in segs if ANN.search(s["text"])]
words = [x for s in segs for x in s["words"] if x["w"]]
isl = islands(a, sr)
if rng:
    for s, e in isl:
        if not (rng[0] <= s <= rng[1]): continue
        beep = is_beep(s, e)
        ws = " ".join(x["w"] for x in words if s - 0.05 <= max(x["s"], x["e"] - 0.06) <= e + 0.05)
        c = None if beep else pitch.contour(a[int(max(0, s - 0.05) * sr):int((e + 0.05) * sr)], sr, points=5)
        cs = " ".join(f"{h:3.0f}" for h in c["hz"]) if c else "-"
        print(f"{s:8.2f} {e - s:5.2f}s  {'BEEP' if beep else '    '}  f0[{cs}]  {ws}")
else:
    print("tape length %.1f min, %d islands, %d announcements" % (len(a) / sr / 60, len(isl), len(ann)))
    for k, (s, e, t) in enumerate(ann):
        nxt = ann[k + 1][0] if k + 1 < len(ann) else len(a) / sr
        inside = [(x, y) for x, y in isl if e <= x < nxt]
        nb = sum(is_beep(x, y) for x, y in inside)
        print(f"{s:7.1f}  {t[:70]:70s}  until {nxt:7.1f}  islands {len(inside) - nb:3d}  beeps {nb}")
