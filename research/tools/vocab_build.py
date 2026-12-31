"""Build the Vocabulary section: words-a1.txt + words-a2.txt -> words.json and per-stop audio.
usage: vocab_build.py <research dir> [--check]        (--check: validate the text only, no audio)

Audio: macOS voice "Linh" (computer voice, Northern accent), rendered by tools/tts.swift and cached per text, so an edit re-renders one clip.
If a textbook recording of the same word has been cut (fsi-lesson*/manifest.json, kind "word"), it is added as "rec".
Output: stopNN-words.wav per stop and stopNN-exK.wav per four words (their examples), 16 kHz mono 8-bit mu-law; words.json holds [first sample, length]."""
import sys, os, re, json, glob, wave, struct, array, hashlib, subprocess, unicodedata, datetime
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(sys.argv[1]); OUT = os.path.join(ROOT, "vocab"); CACHE = os.path.join(OUT, "cache")
CHECK = "--check" in sys.argv
RATE, GAP = 16000, 800
nfc = lambda s: unicodedata.normalize("NFC", s).strip()

def slug(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")

def parse():
    stops, bad = [], []
    for name in ("words-a1.txt", "words-a2.txt"):
        for ln, raw in enumerate(open(os.path.join(OUT, name), encoding="utf-8"), 1):
            t = nfc(raw); at = f"{name}:{ln}"
            if not t or (t[0] == "#" and not t.startswith("## ")): continue
            if t.startswith("## "):
                n, st, lv, title = [x.strip() for x in t[3:].split("|")]
                stops.append({"n": int(n), "station": st, "level": lv, "title": title, "words": []})
            elif t.startswith("@ "):
                f = [x.strip() for x in t[2:].split("|")]
                if len(f) != 6: bad.append(f"{at}: {len(f)} fields, need 6"); continue
                vi, en, more, kind, var, note = f
                vs = [] if var == "-" else [[y.strip() for y in x.split("=", 1)] for x in var.split(";")]
                if any(len(v) != 2 for v in vs): bad.append(f"{at}: variant without a label")
                stops[-1]["words"].append({"id": slug(vi) + "-" + "-".join(slug(re.sub(r"\(.*?\)|^to ", "", en)).split("-")[:2]),
                    "vi": vi, "en": en, "also": [] if more == "-" else [x.strip() for x in more.split(";") if x.strip()],
                    "kind": kind, "var": vs, "note": note, "ex": []})
            elif "=>" in t:
                vi, en = [x.strip() for x in t.split("=>")]
                w = stops[-1]["words"][-1]
                if not re.search(r"(?<!\w)" + re.escape(w["vi"].lower()) + r"(?!\w)", vi.lower()): bad.append(f"{at}: example lacks '{w['vi']}': {vi}")
                w["ex"].append({"vi": vi, "en": en})
            else: bad.append(f"{at}: not understood: {t[:60]}")
    ids = {}
    for s in stops:
        for w in s["words"]:
            if len(w["ex"]) != 3: bad.append(f"{w['vi']}: {len(w['ex'])} examples")
            if w["id"] in ids: bad.append(f"duplicate id {w['id']}")
            ids[w["id"]] = 1
    return stops, bad

def read(path):
    with wave.open(path, "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 1, 2), path
        a = array.array("h"); a.frombytes(w.readframes(w.getnframes())); return a

def trim(a, pad=640, thr=260):
    hop = 80; hot = [i for i in range(0, len(a), hop) if max(map(abs, a[i:i + hop]), default=0) > thr]
    return a[max(0, hot[0] - pad):hot[-1] + hop + pad * 2] if hot else a

def key(text): return os.path.join(CACHE, hashlib.sha1(text.encode()).hexdigest()[:16] + ".wav")

def render(texts):
    """All missing clips in two long-lived processes (starting the voice once per clip is what makes `say` slow)."""
    todo = [t for t in texts if not os.path.exists(key(t))]
    if not todo: return
    exe = os.path.join(CACHE, "tts"); src = os.path.join(ROOT, "tools", "tts.swift")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src): subprocess.run(["swiftc", "-O", "-o", exe, src], check=True)
    def run(k):
        jobs = os.path.join(CACHE, f"jobs{k}.txt")
        open(jobs, "w", encoding="utf-8").write("\n".join(f"{key(t)[:-4]}.raw.wav\t{t}" for t in todo[k::2]))
        if todo[k::2]: subprocess.run([exe, jobs], check=True)
    def conv(t):
        raw = key(t)[:-4] + ".raw.wav"
        subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{RATE}", "-c", "1", raw, key(t)], check=True); os.remove(raw)
    with ThreadPoolExecutor(2) as ex: list(ex.map(run, range(2)))
    with ThreadPoolExecutor(4) as ex: list(ex.map(conv, todo))

def recordings():
    found = {}
    for m in sorted(glob.glob(os.path.join(ROOT, "fsi-lesson*", "manifest.json"))):
        for c in json.load(open(m, encoding="utf-8"))["clips"]:
            if c.get("kind") == "word": found.setdefault(nfc(c["text"]).lower(), os.path.join(os.path.dirname(m), c["file"]))
    return found

def rec_wav(src):
    p = os.path.join(CACHE, "rec-" + hashlib.sha1(src.encode()).hexdigest()[:12] + ".wav")
    if not os.path.exists(p): subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{RATE}", "-c", "1", src, p], check=True)
    return p

def level(a, peak=22000):
    m = max(map(abs, a), default=1) or 1; k = min(peak / m, 6)
    return array.array("h", (int(x * k) for x in a))

def ulaw(x):
    s = 0x80 if x < 0 else 0; x = min(abs(x), 32635) + 132; e = x.bit_length() - 8
    return ~(s | e << 4 | (x >> e + 3) & 15) & 255
ULAW = bytes(ulaw(i if i < 32768 else i - 65536) for i in range(65536))

def write(path, clips):
    """8-bit mu-law WAV with a 58-byte header; the page decodes it itself, so no browser support is needed."""
    out, where = array.array("H"), []
    for a in clips: where.append([len(out), len(a)]); out.frombytes(a.tobytes()); out.extend([0] * GAP)
    n = len(out); data = bytes(map(ULAW.__getitem__, out))
    head = b"RIFF" + struct.pack("<I", 50 + n) + b"WAVEfmt " + struct.pack("<IHHIIHHH", 18, 7, 1, RATE, RATE, 1, 8, 0) + b"fact" + struct.pack("<II", 4, n) + b"data" + struct.pack("<I", n)
    with open(path, "wb") as f: f.write(head + data)
    return where

stops, bad = parse()
n = sum(len(s["words"]) for s in stops)
print(f"{len(stops)} stops, {n} words, {sum(len(w['ex']) for s in stops for w in s['words'])} examples:", ", ".join(f"{s['n']}:{len(s['words'])}" for s in stops))
for b in bad: print("PROBLEM", b)
if bad or CHECK: sys.exit(1 if bad else 0)

os.makedirs(CACHE, exist_ok=True)
texts = sorted({t for s in stops for w in s["words"] for t in [w["vi"], *[e["vi"] for e in w["ex"]]]})
render(texts); files = {t: key(t) for t in texts}
rec, size, nrec = recordings(), 0, 0
for s in stops:
    base = f"stop{s['n']:02d}"; words, slots = [], []
    for w in s["words"]:
        words.append(level(trim(read(files[w["vi"]])))); slots.append((w, "a"))
        r = rec.get(w["vi"].lower())
        if r: words.append(level(trim(read(rec_wav(r)), thr=600))); slots.append((w, "rec")); nrec += 1
    for (w, k), at in zip(slots, write(os.path.join(OUT, base + "-words.wav"), words)): w[k] = at
    for k in range(0, len(s["words"]), 4):
        group = s["words"][k:k + 4]; name = f"{base}-ex{k // 4 + 1}"; exs = [e for w in group for e in w["ex"]]
        for w in group: w["x"] = name
        for e, at in zip(exs, write(os.path.join(OUT, name + ".wav"), [level(trim(read(files[e["vi"]]))) for e in exs])): e["a"] = at
        size += os.path.getsize(os.path.join(OUT, name + ".wav"))
    s["audio"] = base; size += os.path.getsize(os.path.join(OUT, base + "-words.wav"))
json.dump({"built": datetime.date.today().isoformat(), "rate": RATE, "stops": stops}, open(os.path.join(OUT, "words.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"audio {size / 1e6:.1f} MB, {nrec} words with a textbook recording")
