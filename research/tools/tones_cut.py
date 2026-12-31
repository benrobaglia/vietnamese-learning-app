"""Cut the FSI tone drills: single syllables (tapes 2-3) and two-word tone sequences (tape 5).
usage: tones_cut.py <tape dir> <whisper dir> <out dir>"""
import sys, os, json, re, unicodedata, collections
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import tonelib as T, tone_ref as R

tapes, wdir, out = sys.argv[1:4]
os.makedirs(out + "/wav", exist_ok=True)
POINTS = 12

def find_runs(a, sr, isl, beep, lead, min_n, max_gap, max_len):
    """Runs of evenly spaced speech islands that directly follow a lead-in beep.
    lead='short': one short beep (listen); lead='long': one long beep (repeat)."""
    out = []
    for k in range(len(isl)):
        if not beep[k]: continue
        d = isl[k][1] - isl[k][0]
        if lead == "short" and not d < 0.45: continue
        if lead == "long" and not d > 0.7: continue
        if k > 0 and beep[k - 1] and isl[k][0] - isl[k - 1][1] < 0.6: continue          # second half of a double beep
        if k + 1 < len(isl) and beep[k + 1] and isl[k + 1][0] - isl[k][1] < 0.6: continue  # first half of one
        run = []; j = k + 1
        while j < len(isl) and not beep[j] and isl[j][1] - isl[j][0] < max_len and isl[j][0] - isl[j - 1][1] < (max_gap if run else 2.0):
            run.append(j); j += 1
        if len(run) >= min_n: out.append(run)
    return out

def loose(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"[^a-z]", "", s)

clips = []; log = []
_W = {}
def heard2(tape, s, e):
    if tape not in _W: _W[tape] = T.words_of(f"{wdir}/pron{tape}-words.json")[1]
    return " ".join(x["w"] for x in _W[tape] if s - 0.05 <= max(x["s"], x["e"] - 0.06) <= e + 0.05)

# ---------- single syllables: tapes 2 and 3 ----------
ROWS = {2: [((1, 2), 0), ((1, 2), 1), ((1, 3), 0), ((1, 3), 1), ((2, 3), 0), ((2, 3), 1), ((1, 4), 0), ((1, 4), 1),
            ((2, 4), 0), ((2, 4), 1), ((3, 4), 0), ((3, 4), 1), ((1, 5), 0), ((1, 5), 1)],
        3: [((2, 5), 0), ((2, 5), 1), ((3, 5), 0), ((3, 5), 1), ((4, 5), 0), ((4, 5), 1)]}
for tape, rows in ROWS.items():
    a16, sr16 = T.load(f"{tapes}/pron{tape}-16k.wav"); a22, sr22 = T.load(f"{tapes}/pron{tape}.wav")
    isl = T.islands(a16, sr16); beep = [T.is_beep(a16, sr16, s, e) for s, e in isl]
    runs = find_runs(a16, sr16, isl, beep, "short", 6, 1.3, 0.8)
    ri = 0
    for pair, which in rows:
        syl = R.FAMILIARIZATION[pair][which].split()
        while ri < len(runs) and len(runs[ri]) != len(syl):
            log.append(f"tape {tape}: skipped a run of {len(runs[ri])} at {isl[runs[ri][0]][0]:.1f}s while looking for {pair} row {which + 1} ({len(syl)} syllables)")
            ri += 1
        assert ri < len(runs), (tape, pair, which)
        run = runs[ri]; ri += 1
        partner = R.FAMILIARIZATION[pair][1 - which].split()
        for n, (k, s_) in enumerate(zip(run, syl)):
            s, e = isl[k]
            cid = f"t{tape}-{pair[0]}{pair[1]}-r{which + 1}-{n + 1:02d}-{loose(s_)}"
            dur = T.write_clip(a22, sr22, s, e, f"{out}/wav/{cid}.wav")
            c = T.clip_contour(a16, sr16, s, e, POINTS)
            h = heard2(tape, s, e)
            clips.append(dict(id=cid, kind="syllable", text=s_, tone=R.tone_of(s_), tones=[R.tone_of(s_)],
                              whisper_heard=h, whisper_same_letters=bool(h) and loose(h) == loose(s_), pitch_glitch=bool(c and c["glitch"]),
                              drill=f"Tones ({pair[0]}),({pair[1]}) familiarization", tape=tape, source_start=round(s, 2), source_end=round(e, 2),
                              duration=round(dur, 2), pair_with=partner[n] if n < len(partner) else None, unclear=R.UNCLEAR.get(s_) if pair == (1, 2) else None,
                              hz=[round(float(h), 1) for h in c["hz"]] if c else None, voiced_s=round(c["voiced_s"], 2) if c else None))
    log.append(f"tape {tape}: matched {len(rows)} rows, {len(runs) - ri} later runs unused")

# ---------- two-word sequences: tape 5 ----------
tape = 5
a16, sr16 = T.load(f"{tapes}/pron{tape}-16k.wav"); a22, sr22 = T.load(f"{tapes}/pron{tape}.wav")
isl = T.islands(a16, sr16); beep = [T.is_beep(a16, sr16, s, e) for s, e in isl]
_, words = T.words_of(f"{wdir}/pron{tape}-words.json")
def heard(s, e):
    return " ".join(x["w"] for x in words if s - 0.05 <= max(x["s"], x["e"] - 0.06) <= e + 0.05)
import difflib
def ann_before(run):
    b = run[0] - 1
    return heard(isl[b][0] - 7, isl[b][0])
fam = [r for r in find_runs(a16, sr16, isl, beep, "short", 2, 1.3, 1.2)
       if "amiliar" in ann_before(r) and isl[r[0]][0] < 1200 and len(r) <= 9]
mim = [r for r in find_runs(a16, sr16, isl, beep, "long", 2, 2.2, 1.2) if "imic" in ann_before(r)]
assert len(fam) == len(R.SEQUENCES), len(fam)
for fi, (seq, phrases) in enumerate(R.SEQUENCES.items()):
    run = fam[fi]
    digits = re.findall(r"\d", ann_before(run).split("amiliar")[0][-12:])
    named = tuple(int(x) for x in digits[-2:]) if len(digits) >= 2 else None
    if len(run) != len(phrases) or (named and named != seq):
        log.append(f"tape 5: ({seq[0]})({seq[1]}) MISMATCH: tape has {len(run)} phrases announced as {named}, textbook has {len(phrases)}")
        continue
    if not named: log.append(f"tape 5: ({seq[0]})({seq[1]}) announcement not fully heard; placed by order and count")
    takes = [("a", run)]
    nxt = isl[fam[fi + 1][0]][0] if fi + 1 < len(fam) else 1200
    m = [r for r in mim if isl[run[-1]][1] < isl[r[0]][0] < nxt and len(r) >= len(phrases)]
    if m: takes.append(("b", m[0][:len(phrases)]))
    for take, r in takes:
        for n, (k, ph) in enumerate(zip(r, phrases)):
            s, e = isl[k]
            cid = f"t5-seq{seq[0]}{seq[1]}-{n + 1:02d}-{loose(ph)}-{take}"
            dur = T.write_clip(a22, sr22, s, e, f"{out}/wav/{cid}.wav")
            c = T.clip_contour(a16, sr16, s, e, POINTS)
            h = heard(s, e)
            clips.append(dict(id=cid, kind="phrase", text=ph, tone=None, tones=list(seq), take=take,
                              drill=f"Tone sequence ({seq[0]})({seq[1]}) " + ("familiarization" if take == "a" else "mimicry"),
                              tape=tape, source_start=round(s, 2), source_end=round(e, 2), duration=round(dur, 2),
                              whisper_heard=h, whisper_same_letters=loose(h) == loose(ph),
                              whisper_similarity=round(difflib.SequenceMatcher(None, loose(h), loose(ph)).ratio(), 2),
                              unclear=R.UNCLEAR.get(ph),
                              hz=[round(float(x), 1) for x in c["hz"]] if c else None, voiced_s=round(c["voiced_s"], 2) if c else None))

# ---------- pitch check on the single syllables ----------
syl = [c for c in clips if c["kind"] == "syllable"]
ok = [c for c in syl if c["hz"]]
ref = float(np.median([np.median(c["hz"]) for c in ok if c["tone"] == 1]))
for c in clips:
    c["st"] = [round(float(x), 2) for x in T.semitones(c["hz"], ref)] if c["hz"] else None
X = {c["id"]: np.array(c["st"]) for c in ok}
conf = collections.Counter()
for c in ok:
    cents = {t: np.mean([X[d["id"]] for d in ok if d["tone"] == t and d["id"] != c["id"]], axis=0) for t in R.TONES}
    dist = {t: float(np.linalg.norm(X[c["id"]] - v)) for t, v in cents.items()}
    best = min(dist, key=dist.get)
    c["pitch_says_tone"] = best; c["pitch_agrees"] = best == c["tone"]
    conf[(c["tone"], best)] += 1
for c in syl:
    if not c["hz"]: c["pitch_says_tone"] = None; c["pitch_agrees"] = None
contours = {t: [round(float(x), 2) for x in np.mean([X[c["id"]] for c in ok if c["tone"] == t], axis=0)] for t in R.TONES}
spread = {t: round(float(np.mean(np.std([X[c["id"]] for c in ok if c["tone"] == t], axis=0))), 2) for t in R.TONES}
length = {t: round(float(np.median([c["voiced_s"] for c in ok if c["tone"] == t])), 2) for t in R.TONES}

json.dump(dict(reference_hz=round(ref, 1), tones={str(t): dict(R.TONES[t], mean_contour_semitones=contours[t], spread_semitones=spread[t],
                                                                median_voiced_seconds=length[t]) for t in R.TONES},
               clips=clips, log=log), open(out + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("\n".join(log))
print(f"\nsingle syllables: {len(syl)} cut, {len(ok)} with a pitch reading; level-tone reference {ref:.0f} Hz")
print("per tone:", {t: sum(1 for c in syl if c['tone'] == t) for t in R.TONES})
print("\nmean contour per tone (semitones from the level tone, start -> end), spread, voiced length:")
for t in R.TONES:
    print(f"  ({t}) {R.TONES[t]['fsi']:12s} " + " ".join(f"{x:5.1f}" for x in contours[t][::2] + [contours[t][-1]]) + f"   +/-{spread[t]}  {length[t]} s")
print("\npitch check, leave-one-out (rows = textbook tone, columns = tone the pitch curve is closest to):")
print("      " + "  ".join(f"({t})" for t in R.TONES))
for t in R.TONES:
    print(f"  ({t}) " + "  ".join(f"{conf[(t, u)]:3d}" for u in R.TONES))
agree = sum(c["pitch_agrees"] for c in ok)
print(f"agreement: {agree}/{len(ok)} = {100 * agree / len(ok):.0f}%")
print("\nsyllables where the pitch curve disagrees with the textbook tone:")
for c in ok:
    if not c["pitch_agrees"]:
        print(f"  {c['id']:28s} '{c['text']}' textbook ({c['tone']}) pitch ({c['pitch_says_tone']})  st " + " ".join(f"{x:4.1f}" for x in c['st'][::3] + [c['st'][-1]]))
hs = [c for c in syl if c["whisper_heard"]]
print(f"whisper heard something on {len(hs)} of {len(syl)} single syllables; same letters as the textbook on {sum(c['whisper_same_letters'] for c in hs)}")
print("pitch glitches smoothed:", [c["id"] for c in syl if c["pitch_glitch"]])
print("syllables with no pitch reading:", [c["id"] for c in syl if not c["hz"]])
ph = [c for c in clips if c["kind"] == "phrase"]
print(f"\ntwo-word phrases: {len(ph)} clips, {len(set((tuple(c['tones']), c['text']) for c in ph))} distinct, sequences covered {len(set(tuple(c['tones']) for c in ph))}/25, "
      f"second takes {sum(c['take'] == 'b' for c in ph)}")
print("whisper hears the same letters:", sum(c["whisper_same_letters"] for c in ph), "/", len(ph),
      " close (>=0.6):", sum(c["whisper_similarity"] >= 0.6 for c in ph), " heard nothing:", sum(not c["whisper_heard"] for c in ph))
for c in ph:
    if c["whisper_similarity"] < 0.6 and c["whisper_heard"]: print(f"  ({c['tones'][0]})({c['tones'][1]}) {c['take']} '{c['text']}' | heard '{c['whisper_heard']}'")
d = [c["duration"] for c in clips]
print("durations s: min %.2f median %.2f max %.2f" % (min(d), float(np.median(d)), max(d)))
