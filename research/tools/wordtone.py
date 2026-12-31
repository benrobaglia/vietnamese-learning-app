"""Check the tone of one-syllable word clips by pitch, for clips too short for speech recognition to confirm alone.
The reference pitch is the median of the level-tone words given; each clip's 12-point curve (semitones from that
reference) is compared with the five mean tone curves measured from the FSI pronunciation tapes.
usage: wordtone.py <research dir> <lesson folder> <level-tone words, comma separated> <word=tone> ..."""
import sys, os, json, subprocess, tempfile, unicodedata
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch, tonelib as T
R, lesson, level = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
want = dict(a.split("=") for a in sys.argv[4:])
nfc = lambda s: unicodedata.normalize("NFC", s)
clips = {nfc(c["text"]): c for c in json.load(open(os.path.join(R, lesson, "manifest.json"), encoding="utf-8"))["clips"]}
means = {int(k): np.array(v["mean_contour_semitones"]) for k, v in json.load(open(os.path.join(R, "fsi-tones/manifest.json"), encoding="utf-8"))["tones"].items()}
def wav(c):
    with tempfile.TemporaryDirectory() as tmp:
        w = os.path.join(tmp, "c.wav")
        subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", os.path.join(R, lesson, c["file"]), w], check=True)
        return T.load(w)
def hz(c):
    a, sr = wav(c); f = pitch.track(a, sr)[1]; f = f[~np.isnan(f)]
    return a, sr, float(np.median(f))
ref = float(np.median([hz(clips[nfc(w)])[2] for w in level]))
print(f"{lesson}: reference (level tone) {ref:.0f} Hz from {level}")
ok = 0
for word, tone in want.items():
    a, sr, _ = hz(clips[nfc(word)])
    cur = T.semitones(T.clip_contour(a, sr, 0.06, len(a) / sr - 0.06)["hz"], ref)
    d = {t: float(np.sqrt(np.nanmean((cur - m) ** 2))) for t, m in means.items()}
    best = min(d, key=d.get); ok += best == int(tone)
    print(f"  {word}: expected tone {tone}, nearest tone {best} (distance {d[best]:.1f} semitones; to expected {d[int(tone)]:.1f}) {'ok' if best == int(tone) else 'DIFFERENT'}  curve {[round(float(x), 1) for x in cur]}")
print(f"  {ok} of {len(want)} match")
