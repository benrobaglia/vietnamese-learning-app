"""Cut the vowel drills (pronunciation tape 1) and the consonant drills (tape 4) of the FSI Guide to Pronunciation
into one clip per syllable, and check every clip by measurement.

usage: sounds_cut.py <wav dir> <whisper dir> <out dir> [<ocr json> ...]
  wav dir      pron1.wav, pron4.wav (22.05 kHz) and pron1-16k.wav, pron4-16k.wav
  whisper dir  pron1-words.json, pron4-words.json (transcribe.py), used only to find the drill announcements
  out dir      gets clips/*.m4a and manifest.json
  ocr json     machine readings of the textbook pages (ocr_pdf.swift), a second reading of the tape 4 spellings

What is typed from the textbook is in sound_ref.py. A drill is placed by its spoken announcement and its signal
tone, and is used only if the tape holds exactly as many syllables as the page prints. Checks, none of them by ear:
  vowel     tape 1: the vowel's two lowest resonances (formants) are closest to those of the same printed vowel
  tone      tape 4: the pitch curve is closest to the printed tone's curve
  spelling  tape 4: the machine reading of the page shows the same syllable
  row       both: speech recognition of the row's clips played in order hears the same consonants in the same order
"""
import sys, os, json, re, subprocess, tempfile, wave, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.signal import resample_poly
from scipy.linalg import solve_toeplitz
import tonelib as T, sound_ref as R, pitch

wavs, wdir, out = sys.argv[1:4]
ocr_files = sys.argv[4:]
os.makedirs(out + "/clips", exist_ok=True)
tmp = tempfile.mkdtemp()
nfc = R.nfc
clips, log, rows = [], [], []


def tape(n):
    a16, sr16 = T.load(f"{wavs}/pron{n}-16k.wav"); a22, sr22 = T.load(f"{wavs}/pron{n}.wav")
    isl = T.islands(a16, sr16); beep = [T.is_beep(a16, sr16, s, e) for s, e in isl]
    segs = json.load(open(f"{wdir}/pron{n}-words.json", encoding="utf-8"))["segments"]
    return dict(n=n, a16=a16, sr16=sr16, a22=a22, sr22=sr22, isl=isl, beep=beep, segs=segs)


def follow(tp, j, max_gap, max_len):
    """Islands from index j on: no signal tone, none longer than max_len, none further than max_gap from the one before."""
    isl, beep = tp["isl"], tp["beep"]; run = []
    while j < len(isl) and not beep[j] and isl[j][1] - isl[j][0] <= max_len and (not run or isl[j][0] - isl[j - 1][1] <= max_gap):
        run.append(j); j += 1
    return run


def run_after(tp, t0, n_min, max_gap, max_len, within=14.0):
    """The syllables that follow the first signal tone after t0."""
    for k, (s, e) in enumerate(tp["isl"]):
        if s < t0: continue
        if s > t0 + within: break
        if not (tp["beep"][k] or e - s > 0.9): continue      # a signal tone, or one the detector missed
        run = follow(tp, k + 1, max_gap, max_len)
        if len(run) >= n_min: return run
    return []


def split(tp, s, e):
    """Cut a two-syllable island at its quietest moment. The halves are counted but never used as clips."""
    a, sr = tp["a16"], tp["sr16"]; hop = sr // 100
    seg = a[int(s * sr):int(e * sr)]; n = len(seg) // hop
    db = 10 * np.log10((seg[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    db = np.convolve(db, np.ones(3) / 3, mode="same")
    lo, hi = int(0.25 * 100), n - int(0.25 * 100)
    m = lo + int(db[lo:hi].argmin())
    return (s, s + m / 100), (s + (m + 1) / 100, e)


def groups(tp, run, n, lead):
    """[(start, end, was_split)] for n groups of a tape 1 drill, or None if the tape does not have that shape.
    lead 0: 'vowel, syllable' said together or apart (drill A). lead 1: a syllable, a pause, then the same syllable twice,
    together or apart (the mimicry drill). Islands after the n-th group (the next announcement) are ignored."""
    isl, u, k = tp["isl"], [], 0
    single = lambda i: i < len(run) and isl[run[i]][1] - isl[run[i]][0] < 0.66
    for _ in range(n):
        if lead:
            if not single(k): return None
            u.append((*isl[run[k]], False)); k += 1
        if single(k) and single(k + 1):
            u += [(*isl[run[k]], False), (*isl[run[k + 1]], False)]; k += 2
        elif k < len(run) and not single(k):
            x, y = split(tp, *isl[run[k]]); u += [(*x, True), (*y, True)]; k += 1
        else: return None
    return u


# ---------- formants: the two lowest resonances of the vowel, from linear prediction ----------
def formants(x, sr):
    y = resample_poly(x, 10000, sr); fs = 10000
    y = np.append(y[0], y[1:] - 0.97 * y[:-1])
    c = pitch.contour(x, sr, points=5)
    if not c: return None
    a, b = c["start"] + 0.35 * (c["end"] - c["start"]), c["start"] + 0.85 * (c["end"] - c["start"])
    n, hop, order = int(0.03 * fs), int(0.005 * fs), 12
    got = []
    for st in range(int(a * fs), int(b * fs) - n, hop):
        fr = y[st:st + n] * np.hamming(n)
        r = np.correlate(fr, fr, "full")[n - 1:n + order]
        if r[0] <= 0: continue
        try: lpc = solve_toeplitz(r[:order], r[1:order + 1])
        except Exception: continue
        rt = np.roots(np.concatenate(([1.0], -lpc)))
        rt = rt[np.imag(rt) > 0.01]
        f = np.angle(rt) * fs / (2 * np.pi); bw = -fs / np.pi * np.log(np.abs(rt))
        f = np.sort(f[(f > 180) & (f < 4500) & (bw < 450)])
        if len(f) >= 2: got.append(f[:2])
    if len(got) < 3: return None
    return [float(v) for v in np.median(np.array(got), axis=0)]


def cut(tp, s, e, cid):
    return T.write_clip(tp["a22"], tp["sr22"], s, e, f"{tmp}/{cid}.wav")


def measure(tp, s, e):
    a, sr = tp["a16"], tp["sr16"]
    c = T.clip_contour(a, sr, s, e, 12)
    f = formants(a[int(max(0, s - 0.03) * sr):int((e + 0.03) * sr)], sr)
    return dict(hz=[round(float(h), 1) for h in c["hz"]] if c else None, voiced_s=round(c["voiced_s"], 2) if c else None,
                pitch_glitch=bool(c and c["glitch"]), f1=round(f[0]) if f else None, f2=round(f[1]) if f else None)


def add(tp, s, e, was_split, **kw):
    cid = kw["id"]
    d = dict(kw, tape=tp["n"], tone=R.tone_of(kw["text"]), split=was_split, source_start=round(s, 2), source_end=round(e, 2))
    d["duration"] = round(cut(tp, s, e, cid), 2)
    d.update(measure(tp, s, e))
    clips.append(d); return d


# ---------- tape 1: vowels ----------
tp = tape(1)
fam = [s for s in tp["segs"] if re.search(r"(?i)familiar\w* drill\W*$", s["text"])]      # not the sentence that explains what one is
assert len(fam) == len(R.VOWELS), [s["text"] for s in fam]
end = len(tp["a16"]) / tp["sr16"]
for k, (chart, (vowel, row)) in enumerate(R.VOWELS.items()):
    t0, t1 = fam[k]["start"], fam[k + 1]["start"] if k + 1 < len(fam) else end
    syl = row.split()
    # A: vowel alone, then consonant + vowel, seven times
    want = [x for s_ in syl for x in (vowel, s_)]
    u = groups(tp, run_after(tp, t0, 7, 1.5, 1.15), 7, 0)
    if not u: log.append(f"tape 1 chart {chart}A: the tape does not hold {len(want)} syllables; drill left out")
    for n, ((s, e, sp), text) in enumerate(zip(u or [], want)):
        alone = n % 2 == 0
        add(tp, s, e, sp, id=f"s1-{chart:02d}a-{n + 1:02d}-{R.loose(text)}", text=text, kind="vowel" if alone else "syllable",
            letter=vowel, onset=None if alone else R.CONSONANTS_1[n // 2], drill=f"{chart}A familiarization", take="f")
    # the mimicry drill that says each syllable three times: once, a pause to repeat it, then twice
    mim = [s for s in tp["segs"] if t0 < s["start"] < t1 and re.search(r"(?i)mimic", s["text"])]
    lead = [R.MIMICRY_LEAD[chart]] if chart in R.MIMICRY_LEAD else []
    want = [x for s_ in lead + syl for x in (s_, s_, s_)]
    u = groups(tp, run_after(tp, mim[0]["start"], 7, 2.8, 1.15), len(want) // 3, 1) if mim else None
    if not u: log.append(f"tape 1 chart {chart}{R.MIMICRY[chart]}: the tape does not hold {len(want)} syllables; drill left out")
    for n, ((s, e, sp), text) in enumerate(zip(u or [], want)):
        alone = text == vowel
        add(tp, s, e, sp, id=f"s1-{chart:02d}c-{n // 3 + 1:02d}-{R.loose(text)}-{'abc'[n % 3]}", text=text, kind="vowel" if alone else "syllable",
            letter=vowel, onset=None if alone else R.CONSONANTS_1[n // 3 - len(lead)], drill=f"{chart}{R.MIMICRY[chart]} mimicry", take="abc"[n % 3])

# ---------- tape 4: consonants ----------
tp4 = tape(4)
fam = [s for s in tp4["segs"] if re.search(r"(?i)familiar", s["text"])]
assert len(fam) == len(R.CONSONANTS), [s["text"] for s in fam]
end = len(tp4["a16"]) / tp4["sr16"]
for k, (chart, (cons, row)) in enumerate(R.CONSONANTS.items()):
    t0, t1 = fam[k]["start"], fam[k + 1]["start"] if k + 1 < len(fam) else end
    syl = row.split()
    run = run_after(tp4, t0, len(syl), 1.3, 0.72)
    if len(run) != len(syl): log.append(f"tape 4 chart {chart}A: tape has {len(run)} syllables, page has {len(syl)}; drill left out"); run = []
    for n, (i, text) in enumerate(zip(run, syl)):
        s, e = tp4["isl"][i]
        add(tp4, s, e, False, id=f"s4-{chart}a-{n + 1:02d}-{R.loose(text)}", text=text, kind="syllable", letter=cons, onset=cons,
            drill=f"{chart}A familiarization", take="f")
    # D: the same row once more, each word followed by a pause. It is the last drill before the next chart.
    isl = tp4["isl"]; run = []
    fam_end = max((c["source_end"] for c in clips if c["drill"] == f"{chart}A familiarization"), default=t0)
    for i in reversed(range(len(isl))):
        s, e = isl[i]
        if not (fam_end < s < t1) or not (tp4["beep"][i] or e - s > 0.9): continue
        r = [r for r in (follow(tp4, i + 1, 2.6, 0.72), follow(tp4, i + 1, 2.6, 0.85)) if len(r) == len(syl)]
        if r: run = r[0]; break
    if not run: log.append(f"tape 4 chart {chart}D: no mimicry row of {len(syl)} syllables found")
    for n, (i, text) in enumerate(zip(run, syl)):
        s, e = isl[i]
        add(tp4, s, e, False, id=f"s4-{chart}d-{n + 1:02d}-{R.loose(text)}", text=text, kind="syllable", letter=cons, onset=cons,
            drill=f"{chart}D mimicry", take="m")

# ---------- check: vowels by formants (tape 1, whole islands only), leave one out ----------
V = [c for c in clips if c["tape"] == 1 and not c["split"] and c["f1"]]
X = {c["id"]: np.log([c["f1"], c["f2"]]) for c in V}
sd = np.std(np.array(list(X.values())), axis=0)
vconf = collections.Counter()
for c in V:
    cents = {v: np.mean([X[d["id"]] for d in V if d["letter"] == v and d["id"] != c["id"]], axis=0) for v in {d["letter"] for d in V}}
    dist = {v: float(np.linalg.norm((X[c["id"]] - m) / sd)) for v, m in cents.items()}
    best = min(dist, key=dist.get)
    c["formant_says"] = best; c["formant_agrees"] = best == c["letter"]; vconf[(c["letter"], best)] += 1
for c in clips:
    if c["tape"] == 1 and "formant_agrees" not in c: c["formant_says"] = None; c["formant_agrees"] = None
vowel_means = {v: [round(float(np.mean([c["f1"] for c in V if c["letter"] == v]))), round(float(np.mean([c["f2"] for c in V if c["letter"] == v])))] for v in sorted({c["letter"] for c in V})}

# ---------- check: tones by pitch (tape 4), against the five curves measured on the tone tapes ----------
TN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fsi-tones/manifest.json"), encoding="utf-8"))
cent = {int(t): np.array(v["mean_contour_semitones"]) for t, v in TN["tones"].items()}
C4 = [c for c in clips if c["tape"] == 4 and c["hz"]]
lvl = [np.median(c["hz"]) for c in C4 if c["tone"] == 1 and np.median(c["hz"]) < 190]
ref4 = float(np.median(lvl))
tconf = collections.Counter()
for c in clips:
    if c["tape"] != 4: continue
    if not c["hz"]: c["pitch_says_tone"] = None; c["pitch_agrees"] = None; continue
    # speaker 2 of chart 13 has a higher voice: measure her against her own level tone
    hi = np.median(c["hz"]) > 190 and c["drill"].startswith("13A")
    st = T.semitones(c["hz"], ref4 * (1.62 if hi else 1.0))
    c["semitones"] = [round(float(x), 2) for x in st]
    dist = {t: float(np.linalg.norm(st - v)) for t, v in cent.items()}
    best = min(dist, key=dist.get)
    c["pitch_says_tone"] = best; c["pitch_agrees"] = best == c["tone"]; tconf[(c["tone"], best)] += 1

# ---------- check: spelling by the machine reading of the page (tape 4) ----------
seen = set()
for f in ocr_files:
    for page in json.load(open(f, encoding="utf-8")).values():
        for r in page:
            seen.update(nfc(w.strip(".,;:()|[]'\"")) for w in r["text"].split())
for c in clips:
    if c["tape"] == 4: c["ocr_same"] = (nfc(c["text"]) in seen) if ocr_files else None

# ---------- check: each row, heard by speech recognition ----------
def onset(word):
    w = R.loose(word)
    m = re.match(r"[^aeiouy]*", w).group(0) if not w.startswith("y") else "y"
    if w.startswith("gi"): m = "gi"
    return {"ph": "f", "f": "f", "x": "s", "s": "s", "d": "y", "gi": "y", "y": "y", "z": "y", "j": "y", "v": "y", "k": "c", "q": "c", "gh": "g", "ngh": "ng"}.get(m, m)


try:
    import mlx_whisper
except Exception:
    mlx_whisper = None
if mlx_whisper:
    import difflib
    groups = collections.OrderedDict()
    for c in clips:
        if c["split"] or c["take"] in ("b", "c"): continue
        groups.setdefault(c["drill"], []).append(c)
    for drill, cs in groups.items():
        cs = [c for c in cs if c["kind"] == "syllable"] if cs[0]["tape"] == 1 else cs
        gap = np.zeros(int(0.5 * 16000), dtype=np.float32); parts = [gap]
        for c in cs:
            a, sr = T.load(f"{tmp}/{c['id']}.wav")
            parts += [resample_poly(a, 16000, sr).astype(np.float32), gap]
        res = mlx_whisper.transcribe(np.concatenate(parts), path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="vi",
                                     condition_on_previous_text=False, verbose=False)
        heard = [w.strip(".,!?") for s in res["segments"] for w in s["text"].split()]
        heard = [w for w in heard if w]
        a, b = [onset(c["text"]) for c in cs], [onset(w) for w in heard]
        same = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
        exact = sum(m.size for m in difflib.SequenceMatcher(None, [nfc(c["text"]).lower() for c in cs], [nfc(w).lower() for w in heard], autojunk=False).get_matching_blocks())
        # which word was heard for which clip: by position when the count fits, otherwise by the letters
        if len(heard) == len(cs): pairs = [(i, i) for i in range(len(cs))]
        else: pairs = [(m.a + i, m.b + i) for m in difflib.SequenceMatcher(None, [R.loose(c["text"]) for c in cs], [R.loose(w) for w in heard], autojunk=False).get_matching_blocks() for i in range(m.size)]
        for i, j in pairs:
            cs[i]["whisper_heard"] = heard[j]
            cs[i]["whisper_same"] = nfc(heard[j]).lower() == nfc(cs[i]["text"]).lower()
        rows.append(dict(row=drill, textbook=" ".join(c["text"] for c in cs), whisper=" ".join(heard), consonants_in_order=same, spelled_the_same=exact, of=len(cs)))

# ---------- verdict per clip, and the files ----------
# a tape 4 row whose pitch disagrees three times or more was read in another order than printed: none of it is used
off = {d for d in {c["drill"] for c in clips if c["tape"] == 4} if sum(c["pitch_agrees"] is False for c in clips if c["drill"] == d) >= 3}
for d in sorted(off): log.append(f"tape 4 {d}: the pitch does not follow the printed row; row not used")
# the printed spelling counts as read twice if the machine reading of the page, or speech recognition of either take, gives it too
second = collections.defaultdict(bool)
for c in clips:
    if c["tape"] == 4 and c["drill"] not in off: second[(c["letter"], nfc(c["text"]))] |= bool(c["ocr_same"]) or bool(c.get("whisper_same"))
for c in clips:
    c.setdefault("whisper_heard", None); c.setdefault("whisper_same", None)
    if c["split"]: c["check"] = "cut out of two joined syllables; not for lessons"; c["usable"] = False
    elif c["tape"] == 1:
        c["check"] = "vowel resonances match its vowel" if c["formant_agrees"] else "vowel resonances closer to another vowel" if c["formant_agrees"] is False else "no measurement"
        c["usable"] = bool(c["formant_agrees"])
    else:
        c["spelling_read_twice"] = second[(c["letter"], nfc(c["text"]))]
        ok_t = c["pitch_agrees"] and c["drill"] not in off
        c["check"] = ("row not read as printed" if c["drill"] in off else "pitch matches its tone, spelling read the same twice" if ok_t and c["spelling_read_twice"]
                      else "pitch matches its tone, spelling read once" if ok_t else "pitch closer to another tone" if c["pitch_agrees"] is False else "no pitch reading")
        c["usable"] = bool(ok_t and c["spelling_read_twice"])
    c["file"] = f"clips/{c['id']}.m4a"
    if not c["split"]:
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", f"{tmp}/{c['id']}.wav", f"{out}/{c['file']}"], check=True)
keep = [c for c in clips if not c["split"]]
json.dump(dict(source="FSI Vietnamese Basic Course, Volume 1, Guide to Pronunciation: pronunciation tapes 1 and 4 (US public domain)",
               note="Vowel drills (tape 1, charts 2-10, level tone) and consonant drills (tape 4, charts 12-25). 'usable' marks the clips whose "
                    "measurements agree with the printed syllable. Nobody who speaks Vietnamese has checked them by ear.",
               hints=R.HINT, hint_notes=R.HINT_NOTE, vowel_formants_hz=vowel_means, level_tone_hz_tape4=round(ref4, 1),
               row_check=rows, clips=keep, log=log), open(out + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("\n".join(log) or "every drill found")
t1 = [c for c in clips if c["tape"] == 1]; t4 = [c for c in clips if c["tape"] == 4]
print(f"\ntape 1: {len(t1)} syllables placed, {sum(not c['split'] for c in t1)} as whole clips, {len(V)} measured")
print("mean formants per vowel (F1, F2 Hz):", vowel_means)
vs = sorted({c["letter"] for c in V}, key=lambda v: [x[0] for x in R.VOWELS.values()].index(v))
print("vowel check, leave-one-out (rows = printed vowel, columns = closest vowel):\n      " + "  ".join(f"{v:>3s}" for v in vs))
for v in vs: print(f"  {v:>3s} " + "  ".join(f"{vconf[(v, u)]:3d}" for u in vs))
print(f"agreement: {sum(c['formant_agrees'] for c in V)}/{len(V)}")
print(f"\ntape 4: {len(t4)} clips, level tone {ref4:.0f} Hz")
print("tone check (rows = printed tone, columns = closest curve):\n      " + "  ".join(f"({t})" for t in range(1, 6)))
for t in range(1, 6): print(f"  ({t}) " + "  ".join(f"{tconf[(t, u)]:3d}" for u in range(1, 6)))
print("pitch agrees:", sum(bool(c["pitch_agrees"]) for c in t4), "/", len(t4), "| spelling read the same by machine:", sum(bool(c["ocr_same"]) for c in t4), "/", len(t4))
for c in t4:
    if not c["usable"]: print(f"   not usable: {c['id']:24s} '{c['text']}' printed ({c['tone']}) pitch ({c['pitch_says_tone']}) ocr {c['ocr_same']} heard {c['whisper_heard']}")
print("\nrow check by speech recognition:")
for r in rows: print(f"  {r['row']:22s} {r['consonants_in_order']:2d}/{r['of']:2d} consonants, {r['spelled_the_same']:2d} spelled the same | {r['textbook']} | {r['whisper']}")
print("usable clips:", sum(c["usable"] for c in clips), "of", len(keep))
