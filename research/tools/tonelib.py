"""Shared helpers for cutting the FSI pronunciation tapes."""
import wave, json
import numpy as np
import pitch

def load(p):
    w = wave.open(p, "rb"); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    w.close(); return a, sr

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

def is_beep(a, sr, s, e):
    """The tape's signal tone: a steady tone between about 700 and 780 Hz (tape speed varies)."""
    seg = a[int(s * sr):int(e * sr)]
    if len(seg) < 800 or e - s > 1.8: return False
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr)
    lowband = (f > 680) & (f < 800)
    pk = f[lowband][sp[lowband].argmax()]
    near = ((f > pk - 45) & (f < pk + 45)) | ((f > 2 * pk - 90) & (f < 2 * pk + 90))
    return sp[near].sum() / sp.sum() > 0.6

def words_of(path):
    segs = json.load(open(path, encoding="utf-8"))["segments"]
    return segs, [x for s in segs for x in s["words"] if x["w"]]

def semitones(hz, ref):
    return 12 * np.log2(np.asarray(hz) / ref)

def clip_contour(a, sr, s, e, points=12):
    c = pitch.contour(a[int(max(0, s - 0.06) * sr):int((e + 0.06) * sr)], sr, points=points)
    if c:
        # a jump of more than 7 semitones between neighbouring points is a tracking error (creaky voice): hold the last good value
        hz = c["hz"].copy(); c["glitch"] = False
        for i in range(1, len(hz)):
            if abs(12 * np.log2(hz[i] / hz[i - 1])) > 7: hz[i] = hz[i - 1]; c["glitch"] = True
        c["hz"] = hz
    return c

def write_clip(a, sr, s, e, path, pad=0.08):
    seg = a[int(max(0, s - pad) * sr):int((e + pad) * sr)].copy()
    fade = int(0.01 * sr); ramp = np.linspace(0, 1, fade)
    seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
    seg *= 0.7 / max(np.abs(seg).max(), 1e-6)
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((seg * 32767).astype(np.int16).tobytes()); w.close()
    return len(seg) / sr
