"""Cut FSI lesson 1 into one clip per textbook phrase.
usage: cut.py <16k wav> <22k wav> <words json> <out dir>"""
import sys, json, re, wave, unicodedata, collections, itertools, os
import numpy as np

wav16, wav22, words_json, out = sys.argv[1:5]
os.makedirs(out + "/wav", exist_ok=True)

def load(p):
    w = wave.open(p, "rb"); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    w.close(); return a, sr

a16, sr16 = load(wav16)
a22, sr22 = load(wav22)

# ---------- textbook reference ----------
PEOPLE = {"ông": "a man", "bà": "an older or married woman", "cô": "a young woman"}
PLACES = {"nhà ga": "the railroad station", "nhà băng": "the bank", "nhà giây thép": "the post office",
          "nhà thương": "the hospital", "tiệm ăn": "the restaurant", "khách sạn": "the hotel",
          "bến xe đò": "the bus station", "trường": "the school"}
REF = collections.OrderedDict()
def add(vi, en, kind):
    REF.setdefault(vi, (en, kind))
add("Dạ mạnh.", "Fine.", "phrase")
add("Dạ tôi cũng mạnh.", "I'm fine too.", "phrase")
add("Vậy thì hay lắm.", "Oh, that's great!", "phrase")
for p, who in PEOPLE.items():
    P = p.capitalize()
    add(f"Chào {p}.", f"Hello (to {who}).", "phrase")
    add(f"{P} mạnh giỏi không?", f"How are you? (to {who})", "phrase")
    add(f"Cám ơn {p}.", f"Thank you (to {who}).", "phrase")
    add(f"Còn {p}?", f"And you? (to {who})", "phrase")
    add(f"{P} đi đâu đó?", f"Where are you going? (to {who})", "phrase")
    add(f"Dạ mạnh, cám ơn {p}.", f"Fine, thank you (to {who}).", "phrase")
    add(f"Tôi mạnh, cám ơn {p}.", f"I'm fine, thank you (to {who}).", "phrase")
    add(f"Dạ tôi cũng mạnh, cám ơn {p}.", f"I'm fine too, thank you (to {who}).", "phrase")
    add(f"Còn {p}, {p} đi đâu đó?", f"And you, where are you going? (to {who})", "phrase")
for p, who in PEOPLE.items():
    add(p, f"you (to {who})", "word")
for pl, en in PLACES.items():
    add(pl, en, "word")
    add(f"Tôi đi lại {pl}.", f"I'm going to {en}.", "phrase")
    add(f"Dạ tôi đi lại {pl}.", f"I'm going to {en}. (polite)", "phrase")
    add(f"Tôi cũng đi lại {pl}.", f"I'm going to {en}, too.", "phrase")
    add(f"Còn tôi, tôi đi lại {pl}.", f"And I'm going to {en}.", "phrase")
    add(f"Tôi lại {pl}.", f"I'm going to {en}. (short form)", "phrase")
    add(f"Tôi cũng lại {pl}.", f"I'm going to {en}, too. (short form)", "phrase")

def toks(s):
    s = unicodedata.normalize("NFC", s.lower()).replace("-", " ")
    return re.sub(r"[^\w\s]", " ", s).split()
def loose(tok):
    t = unicodedata.normalize("NFD", tok)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"^gi(?=[aeiouy])", "d", t)
REF_KEYS = {}
for vi in REF:
    k = tuple(loose(t) for t in toks(vi))
    assert k not in REF_KEYS, (vi, REF_KEYS.get(k))
    REF_KEYS[k] = vi
MAXLEN = max(len(k) for k in REF_KEYS)

def tile(keys):
    """Split a token sequence into consecutive reference phrases (fewest pieces). None if impossible."""
    n = len(keys); best = [None] * (n + 1); best[0] = []
    for i in range(n):
        if best[i] is None: continue
        for L in range(1, min(MAXLEN, n - i) + 1):
            k = tuple(keys[i:i + L])
            if k in REF_KEYS:
                cand = best[i] + [REF_KEYS[k]]
                if best[i + L] is None or len(cand) < len(best[i + L]):
                    best[i + L] = cand
    return best[n]

# ---------- speech islands from energy ----------
hop = sr16 // 100
nfr = len(a16) // hop
rms = np.sqrt((a16[:nfr * hop].reshape(nfr, hop) ** 2).mean(axis=1) + 1e-12)
db = 20 * np.log10(rms)
floor = np.percentile(db, 10)
thr = max(floor + 14, -46.0)
act = db > thr
islands = []; i = 0
while i < nfr:
    if act[i]:
        j = i
        while j < nfr and act[j]: j += 1
        islands.append([i / 100, j / 100]); i = j
    else: i += 1
merged = []
for s, e in islands:
    if merged and s - merged[-1][1] < 0.28: merged[-1][1] = e
    else: merged.append([s, e])
islands = [(s, e) for s, e in merged if e - s >= 0.18]

def is_beep(s, e):
    seg = a16[int(s * sr16):int(e * sr16)]
    if len(seg) < 800 or e - s > 1.5: return False
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr16)
    pk = f[sp.argmax()]
    return pk > 300 and sp[(f > pk - 40) & (f < pk + 40)].sum() / sp.sum() > 0.85

# ---------- attach Whisper words ----------
words = [w for sg in json.load(open(words_json, encoding="utf-8"))["segments"] for w in sg["words"] if w["w"]]
bucket = collections.defaultdict(list)
starts = np.array([s for s, _ in islands]); ends = np.array([e for _, e in islands])
for w in words:
    # Whisper stretches a word's START back over the preceding pause; its END is reliable.
    pt = max(w["s"], w["e"] - 0.06)
    inside = np.where((starts - 0.05 <= pt) & (pt <= ends + 0.05))[0]
    if len(inside): k = int(inside[0])
    else:
        d = np.minimum(np.abs(starts - pt), np.abs(ends - pt)); k = int(d.argmin())
        if d[k] > 0.35: continue
    bucket[k].append(w)

rows = []; stats = collections.Counter()
for k, (s, e) in enumerate(islands):
    ws = bucket.get(k, [])
    if is_beep(s, e): stats["beep"] += 1; continue
    if not ws: stats["no words"] += 1; continue
    text = " ".join(w["w"] for w in ws)
    tk = toks(text)
    pieces = tile([loose(t) for t in tk]) if tk else None
    if not pieces:
        stats["english or unmatched"] += 1
        rows.append(dict(s=s, e=e, asr=text, label=None)); continue
    label = " ".join(pieces)
    exact = toks(label) == [t.replace("cảm", "cám") for t in tk]
    conf = float(np.mean([w["p"] for w in ws]))
    stats["matched"] += 1
    rows.append(dict(s=s, e=e, asr=text, label=label, pieces=pieces, exact=exact, conf=conf))

# quiet margin around each island (so a clip never touches a neighbour)
for idx, r in enumerate(rows):
    prev_e = max([x[1] for x in islands if x[1] <= r["s"]], default=0.0)
    next_s = min([x[0] for x in islands if x[0] >= r["e"]], default=len(a16) / sr16)
    r["gap_before"], r["gap_after"] = r["s"] - prev_e, next_s - r["e"]

def f0_median(seg, sr):
    fl = int(0.04 * sr); vals = []
    for st in range(0, len(seg) - fl, fl // 2):
        fr = seg[st:st + fl]
        if np.sqrt((fr ** 2).mean()) < 0.02: continue
        fr = fr - fr.mean()
        ac = np.correlate(fr, fr, "full")[fl - 1:]
        lo, hi = int(sr / 400), int(sr / 70)
        k = lo + int(ac[lo:hi].argmax())
        if ac[k] / (ac[0] + 1e-9) > 0.45: vals.append(sr / k)
    return float(np.median(vals)) if vals else None

def slug(s):
    return "-".join(loose(t) for t in toks(s))

by_label = collections.defaultdict(list)
for r in rows:
    if r["label"]: by_label[r["label"]].append(r)

manifest = []; PAD = 0.10
for label, cands in by_label.items():
    pieces = cands[0]["pieces"]
    kinds = [REF[p][1] for p in pieces]
    if len(pieces) > 1 and ("word" in kinds or any(x == y for x, y in zip(pieces, pieces[1:])) or len(pieces) > 3):
        stats["drill artefact (sentence + cue word, or repeats)"] += 1; continue
    ntok = len(toks(label))
    good = [c for c in cands if c["gap_before"] >= 0.2 and c["gap_after"] >= 0.2
            and 0.12 * ntok <= c["e"] - c["s"] <= 0.75 * ntok + 0.5]
    good.sort(key=lambda c: (c["exact"], c["conf"]), reverse=True)
    kind = kinds[0] if len(pieces) == 1 else "line"
    english = " ".join(REF[p][0] for p in pieces)
    if not good: stats["label without a clean take"] += 1
    for n, c in enumerate(good[:5]):
        seg = a22[int(max(0, c["s"] - PAD) * sr22):int((c["e"] + PAD) * sr22)].copy()
        c["f0"] = f0_median(seg, sr22)
        fade = int(0.01 * sr22); ramp = np.linspace(0, 1, fade)
        seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
        seg *= 0.7 / max(np.abs(seg).max(), 1e-6)
        cid = f"{slug(label)[:70]}-c{n + 1}"
        w = wave.open(f"{out}/wav/{cid}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr22)
        w.writeframes((seg * 32767).astype(np.int16).tobytes()); w.close()
        edge = int(0.04 * sr22)
        manifest.append(dict(
            id=cid, slug=slug(label)[:70], rank=n + 1, text=label, english=english, kind=kind, take="",
            source_start=round(c["s"] - PAD, 2), source_end=round(c["e"] + PAD, 2), duration=round(len(seg) / sr22, 2),
            heard_as=c["asr"], heard_exactly=bool(c["exact"]), confidence=round(c["conf"], 3),
            voice_pitch_hz=round(c["f0"]) if c["f0"] else None, takes_on_tape=len(cands),
            edge_db=round(float(20 * np.log10(max(np.sqrt((seg[:edge] ** 2).mean()), np.sqrt((seg[-edge:] ** 2).mean())) + 1e-9)), 1),
        ))

order = {"word": 0, "phrase": 1, "line": 2}
manifest.sort(key=lambda m: (order[m["kind"]], m["text"], m["rank"]))
json.dump(dict(source="FSI Vietnamese Basic Course, Volume 1, Lesson 1 (US public domain)", clips=manifest,
               unmatched=[dict(start=r["s"], end=r["e"], heard_as=r["asr"]) for r in rows if not r["label"]]),
          open(out + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("islands:", len(islands), dict(stats))
print("distinct textbook labels heard:", len(by_label), " candidate clips:", len(manifest), " labels with candidates:", len(set(m["text"] for m in manifest)))
kinds = collections.Counter(m["kind"] for m in manifest); print("by kind:", dict(kinds))
single = set(REF) ; heard = set(l for l, c in by_label.items() if len(c[0]["pieces"]) == 1)
print("single reference phrases:", len(single), "heard:", len(heard))
print("reference phrases never heard alone:", sorted(single - heard))
print("exact-heard clips:", sum(m["heard_exactly"] for m in manifest), "/", len(manifest))
print("\nVietnamese-looking islands that matched nothing:")
vi = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]", re.I)
for r in rows:
    if not r["label"] and vi.search(r["asr"]): print(f"  {r['s']:7.1f}-{r['e']:7.1f}  {r['asr']}")
