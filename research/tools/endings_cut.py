"""Cut the final-consonant drills (pronunciation tape 6, charts 27-36) and the vowel-combination drills (tape 7,
diphthong groups 1-4) of the FSI Guide to Pronunciation into one clip per word, and check every clip by measurement.

usage: endings_cut.py <wav dir> <whisper dir> <out dir> [<ocr json> ...]
  wav dir      pron6.wav, pron7.wav (22.05 kHz) and pron6-16k.wav, pron7-16k.wav
  whisper dir  pron6-words.json, pron7-words.json (transcribe.py): only used to tell a word row from an announcement
  out dir      gets clips/*.m4a and manifest.json
  ocr json     machine readings of the textbook pages (ocr_pdf.swift), a second reading of the printed spellings

What is typed from the textbook is in sound_ref.py. On these tapes every drill starts with a signal tone and then says
its words one by one. A row is taken only where the tape holds exactly as many words as the page prints, in the order
of the page: the listening drill (A) first, then the mimicry drill that repeats it. Checks, none of them by ear:
  tone      the pitch curve is closest to the printed tone's curve (a word ending in p, t, c or ch can only be
            high-rising or low-rising, so it is compared with those two)
  spelling  the machine reading of the page shows the same word
  word      speech recognition of the row's clips, played in order, writes the same word, or a spelling that the
            textbook says sounds the same in the South (sound_ref.southern_key: -c and -t, -n and -ng, d and gi ...)
"""
import sys, os, json, re, subprocess, tempfile, collections, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.signal import resample_poly
import tonelib as T, sound_ref as R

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
    words = [w for s in segs for w in s["words"] if w.get("w")]
    return dict(n=n, a16=a16, sr16=sr16, a22=a22, sr22=sr22, isl=isl, beep=beep, segs=segs, words=words)


def runs(tp, max_gap=2.9, max_len=1.05):
    """Every row of words on the tape: the islands that follow a signal tone, none longer than max_len, none further than
    max_gap from the one before. A longer island (an announcement) or a new signal tone ends the row."""
    isl, beep, got = tp["isl"], tp["beep"], []
    for k in range(len(isl)):
        if not beep[k]: continue
        j, run = k + 1, []
        while j < len(isl) and not beep[j] and isl[j][1] - isl[j][0] <= max_len and (not run or isl[j][0] - isl[j - 1][1] <= max_gap):
            run.append(j); j += 1
        if run: got.append(run)
    return got


def heard_on_tape(tp, s, e):
    return " ".join(w["w"].strip() for w in tp["words"] if s - 0.15 <= (w["s"] + w["e"]) / 2 <= e + 0.15)


ANNOUNCE = re.compile(r"(?i)\d|drill|group|diph|dipth|daph|mimic|sequence|speaker|tone|recogn|discrim|famil")


def fits(tp, run, want):
    """(words the tape transcript has at the row's places, how many of them look like the printed word). The transcript
    of the whole tape often skips single words, so it can contradict a placing but cannot confirm one."""
    isl = tp["isl"]
    h = [R.loose(heard_on_tape(tp, *isl[i]).strip(".,!? ")) for i in run]
    got = [(a, R.loose(b)) for a, b in zip(h, want) if a]
    return len(got), sum(a == b or (a[:2] == b[:2] and len(a) > 1) or a[-2:] == b[-2:] for a, b in got)


def place(tp, all_runs, cursor, want, label, single=True):
    """The first row after the cursor that holds the printed words: exactly as many islands, or that many followed by
    the next announcement (longer islands, or English in the transcript). A row of phrases is told from a row of
    single words by its longer islands, and a row is refused when the tape transcript plainly says other words."""
    isl, n = tp["isl"], len(want)
    for r in range(cursor, len(all_runs)):
        run = all_runs[r]
        if not (n <= len(run) <= n + 6): continue
        head, tail = run[:n], run[n:]
        if tail and not any(isl[i][1] - isl[i][0] > 0.62 or ANNOUNCE.search(heard_on_tape(tp, *isl[i])) for i in tail): continue
        if single and np.median([isl[i][1] - isl[i][0] for i in head]) >= 0.6: continue
        have, same = fits(tp, head, want)
        if have >= max(3, n // 3) and same * 3 < have: continue
        return r, head
    log.append(f"{label}: no row of {n} words found on the tape; left out")
    return None, []


def measure(tp, s, e):
    c = T.clip_contour(tp["a16"], tp["sr16"], s, e, 12)
    return dict(hz=[round(float(h), 1) for h in c["hz"]] if c else None, voiced_s=round(c["voiced_s"], 2) if c else None,
                pitch_glitch=bool(c and c["glitch"]))


def add(tp, i, **kw):
    s, e = tp["isl"][i]
    on, v, f = R.parts(kw["text"])
    d = dict(kw, tape=tp["n"], tone=R.tone_of(kw["text"]), onset=on, vowel=v, final=f, kind="word", split=False,
             source_start=round(s, 2), source_end=round(e, 2), tape_transcript=heard_on_tape(tp, s, e))
    d["duration"] = round(T.write_clip(tp["a22"], tp["sr22"], s, e, f"{tmp}/{kw['id']}.wav"), 2)
    d.update(measure(tp, s, e))
    clips.append(d)


def rows_of(tp, all_runs, cursor, tag, letter, label, words, drill_a, drill_m, single=True):
    want = words.split()
    ra, run = place(tp, all_runs, cursor, want, f"tape {tp['n']} {drill_a}", single)
    for n, (i, text) in enumerate(zip(run, want)):
        add(tp, i, id=f"s{tp['n']}-{tag}a-{n + 1:02d}-{R.loose(text)}", text=text, letter=letter, label=label, drill=drill_a, take="f")
    if ra is not None: cursor = ra + 1
    rm, run = place(tp, all_runs, cursor, want, f"tape {tp['n']} {drill_m}", single)
    for n, (i, text) in enumerate(zip(run, want)):
        add(tp, i, id=f"s{tp['n']}-{tag}m-{n + 1:02d}-{R.loose(text)}", text=text, letter=letter, label=label, drill=drill_m, take="m")
    return rm + 1 if rm is not None else cursor


# ---------- tape 6: final consonants and the short vowels ----------
tp6 = tape(6); R6 = runs(tp6); cur = 0
for chart, (letter, label, words) in R.FINALS.items():
    cur = rows_of(tp6, R6, cur, f"{chart}", letter, label, words, f"{chart}A familiarization", f"{chart} mimicry")

# ---------- tape 7: vowel combinations ----------
tp7 = tape(7); R7 = runs(tp7); cur = 0
for g, (label, words) in R.DIPHTHONGS.items():
    cur = rows_of(tp7, R7, cur, f"g{g}", f"group {g}", label, words, f"group {g} A familiarization", f"group {g} D1 mimicry")
# group 4, A2: the four qu- words. Speaker 2 repeats them in a higher voice that the tone curves were not measured on,
# so only speaker 1 is taken; D2 is her mimicry row.
start_q = next((r for r, run in enumerate(R7) if tp7["isl"][run[0]][0] > 1140), len(R7))
quw = R.QU.split()
for tag, drill, take in (("g4qa", "group 4 A2 familiarization, speaker 1", "f"), ("g4qm", "group 4 D2 mimicry, speaker 1", "m")):
    r, run = place(tp7, R7, start_q, quw, f"tape 7 {drill}", False)
    for n, (i, text) in enumerate(zip(run, quw)):
        add(tp7, i, id=f"s7-{tag}-{n + 1:02d}-{R.loose(text)}", text=text, letter="group 4", label="qu", drill=drill, take=take)
    if r is not None: start_q = r + 2          # the row after speaker 1's is speaker 2's

# ---------- check: tones by pitch, against the five curves measured on the tone tapes ----------
TN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fsi-tones/manifest.json"), encoding="utf-8"))
cent = {int(t): np.array(v["mean_contour_semitones"]) for t, v in TN["tones"].items()}
tconf = collections.Counter(); refs = {}
for tp in (tp6, tp7):
    C = [c for c in clips if c["tape"] == tp["n"] and c["hz"]]
    # speakers differ: each clip is measured against the level tone of the voices nearest to its own drill
    lvl = [float(np.median(c["hz"])) for c in C if c["tone"] == 1 and not c["final"] in ("p", "t", "c", "ch")]
    refs[tp["n"]] = float(np.median(lvl))
for c in clips:
    if not c["hz"]: c["pitch_says_tone"] = None; c["pitch_agrees"] = None; continue
    near = [float(np.median(d["hz"])) for d in clips if d["drill"] == c["drill"] and d["hz"] and d["tone"] == 1]
    ref = float(np.median(near)) if len(near) >= 3 else refs[c["tape"]]
    c["level_ref_hz"] = round(ref, 1)
    st = T.semitones(c["hz"], ref)
    c["semitones"] = [round(float(x), 2) for x in st]
    stopped = c["final"] in ("p", "t", "c", "ch")
    dist = {t: float(np.linalg.norm(st - v)) for t, v in cent.items() if not stopped or t in (2, 5)}
    best = min(dist, key=dist.get)
    c["pitch_says_tone"] = best; c["pitch_agrees"] = best == c["tone"]; tconf[(c["tone"], best)] += 1

# ---------- check: spelling by the machine reading of the page ----------
seen = set()
for f in ocr_files:
    for page in json.load(open(f, encoding="utf-8")).values():
        for r in page:
            seen.update(nfc(w.strip(".,;:()|[]'\"0123456789")) for w in r["text"].replace("|", " ").split())
for c in clips:
    c["ocr_same"] = (nfc(c["text"]) in seen) if ocr_files else None

# ---------- check: each row, heard by speech recognition ----------
try:
    import mlx_whisper
except Exception:
    mlx_whisper = None
if mlx_whisper:
    def listen(cs, gap_s):
        gap = np.zeros(int(gap_s * 16000), dtype=np.float32); parts = [gap]
        for c in cs:
            a, sr = T.load(f"{tmp}/{c['id']}.wav")
            parts += [resample_poly(a, 16000, sr).astype(np.float32), gap]
        res = mlx_whisper.transcribe(np.concatenate(parts), path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="vi",
                                     condition_on_previous_text=False, verbose=False)
        heard = [w.strip(".,!?") for s in res["segments"] for w in s["text"].split()]
        heard = [w for w in heard if w]
        if len(heard) == len(cs): pairs = [(i, i) for i in range(len(cs))]
        else: pairs = [(m.a + i, m.b + i) for m in difflib.SequenceMatcher(None, [R.loose(c["text"]) for c in cs], [R.loose(w) for w in heard], autojunk=False).get_matching_blocks() for i in range(m.size)]
        for i, j in pairs:
            c = cs[i]
            same, sound = nfc(heard[j]).lower() == nfc(c["text"]).lower(), R.southern_key(heard[j]) == R.southern_key(c["text"])
            if not c.get("whisper_heard") or (sound and not c.get("whisper_same_sound")) or (same and not c.get("whisper_same")):
                c["whisper_heard"] = heard[j]
            c["whisper_same"] = bool(c.get("whisper_same")) or same
            c["whisper_same_sound"] = bool(c.get("whisper_same_sound")) or sound
        return heard

    by = collections.OrderedDict()
    for c in clips: by.setdefault(c["drill"], []).append(c)
    for drill, row in by.items():
        for k in range(0, len(row), 8):                 # eight words at a time: long rows of single words drift
            cs = row[k:k + 8]
            heard = listen(cs, 0.6)
            if sum(bool(c.get("whisper_same_sound")) for c in cs) * 2 < len(cs):      # a poor hearing: once more, four at a time
                for q in range(0, len(cs), 4): heard += ["/"] + listen(cs[q:q + 4], 0.9)
            rows.append(dict(row=f"{drill} {k + 1}-{k + len(cs)}", textbook=" ".join(c["text"] for c in cs), whisper=" ".join(heard),
                             spelled_the_same=sum(bool(c.get("whisper_same")) for c in cs), sounds_the_same=sum(bool(c.get("whisper_same_sound")) for c in cs), of=len(cs)))

# ---------- verdict per clip, and the files ----------
# a row where the pitch disagrees with a third of the words or more was not read as printed: none of it is used
off = set()
for d in {c["drill"] for c in clips}:
    cs = [c for c in clips if c["drill"] == d]
    if sum(c["pitch_agrees"] is False for c in cs) * 3 >= len(cs): off.add(d)
for d in sorted(off): log.append(f"{d}: the pitch does not follow the printed row; row not used")
# a word counts as heard if speech recognition wrote it for either of its takes
heard_word = collections.defaultdict(bool)
for c in clips:
    if c["drill"] not in off: heard_word[(c["letter"], nfc(c["text"]))] |= bool(c.get("whisper_same")) or bool(c.get("whisper_same_sound"))
for c in clips:
    c.setdefault("whisper_heard", None); c.setdefault("whisper_same", None); c.setdefault("whisper_same_sound", None)
    unsure = nfc(c["text"]) in {nfc(w) for w in R.UNSURE}
    c["print_unclear"] = unsure
    c["word_heard"] = heard_word[(c["letter"], nfc(c["text"]))]
    c["spelling_read_twice"] = c["word_heard"] or (bool(c["ocr_same"]) and not unsure)
    ok_t = bool(c["pitch_agrees"]) and c["drill"] not in off
    c["check"] = ("row not read as printed" if c["drill"] in off
                  else "pitch matches its tone, speech recognition writes the same word or one that sounds the same" if ok_t and c["word_heard"]
                  else "pitch matches its tone, spelling read the same twice" if ok_t and c["spelling_read_twice"]
                  else "pitch matches its tone, spelling read once" if ok_t
                  else "pitch closer to another tone" if c["pitch_agrees"] is False else "no pitch reading")
    c["usable"] = bool(ok_t and c["spelling_read_twice"])
    # for a lesson about endings the bar is higher: the recogniser has to have written this very word
    c["heard_as_printed"] = bool(ok_t and c["word_heard"])
    c["file"] = f"clips/{c['id']}.m4a"
    subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", f"{tmp}/{c['id']}.wav", f"{out}/{c['file']}"], check=True)

hints = dict(R.END_HINT); notes = dict(R.END_NOTE)
json.dump(dict(source="FSI Vietnamese Basic Course, Volume 1, Guide to Pronunciation: pronunciation tapes 6 and 7 (US public domain)",
               note="Final consonants and short vowels (tape 6, charts 27-36) and vowel combinations (tape 7, diphthong groups 1-4), "
                    "one clip per word. 'usable' marks the clips whose pitch fits the printed tone and whose spelling was read the same "
                    "twice; 'heard_as_printed' those that speech recognition also wrote as printed. Nobody who speaks Vietnamese has "
                    "checked them by ear.",
               hints=hints, hint_notes=notes, group_text={str(k): v for k, v in R.GROUP_TEXT.items()},
               level_tone_hz={str(k): round(v, 1) for k, v in refs.items()},
               row_check=rows, clips=clips, log=log), open(out + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("\n".join(log) or "every drill found")
for tp in (tp6, tp7):
    t = [c for c in clips if c["tape"] == tp["n"]]
    print(f"\ntape {tp['n']}: {len(t)} clips, level tone {refs[tp['n']]:.0f} Hz")
print("tone check (rows = printed tone, columns = closest curve):\n      " + "  ".join(f"({t})" for t in range(1, 6)))
for t in range(1, 6): print(f"  ({t}) " + "  ".join(f"{tconf[(t, u)]:3d}" for u in range(1, 6)))
print("pitch agrees:", sum(bool(c["pitch_agrees"]) for c in clips), "/", len(clips),
      "| page read the same by machine:", sum(bool(c["ocr_same"]) for c in clips), "/", len(clips),
      "| recogniser wrote the same word:", sum(bool(c["whisper_same"]) for c in clips), "or the same sound:", sum(bool(c["whisper_same_sound"]) for c in clips), "/", len(clips))
for c in clips:
    if not c["heard_as_printed"]:
        print(f"   {'usable    ' if c['usable'] else 'NOT usable'} {c['id']:26s} '{c['text']}' printed ({c['tone']}) pitch ({c['pitch_says_tone']}) ocr {c['ocr_same']} heard {c['whisper_heard']}")
print("\nrow check by speech recognition:")
for r in rows: print(f"  {r['row']:42s} {r['spelled_the_same']:2d} written the same, {r['sounds_the_same']:2d} the same sound, of {r['of']:2d} | {r['textbook']} | {r['whisper']}")
print("usable clips:", sum(c["usable"] for c in clips), "of", len(clips), "| heard as printed:", sum(c["heard_as_printed"] for c in clips))
words = collections.defaultdict(lambda: [0, 0])
for c in clips:
    words[nfc(c["text"])][0] += c["usable"]; words[nfc(c["text"])][1] += c["heard_as_printed"]
print("words with a usable clip:", sum(v[0] > 0 for v in words.values()), "of", len(words), "| with a clip heard as printed:", sum(v[1] > 0 for v in words.values()))
print("words with none usable:", " ".join(w for w, v in words.items() if not v[0]))
