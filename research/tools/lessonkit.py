"""Shared lesson-building helpers for the stops of the Đi course.

Every Vietnamese phrase, its English meaning and its audio come from the manifests of the cut FSI lessons
(research/fsi-lessonNN/manifest.json); every tone syllable and its measured pitch come from research/fsi-tones/manifest.json.
A stop's build script types Vietnamese only as a key to look a clip up, and the build fails if a key has no clip.
The textbook's hyphens (khách-sạn, Việt-Nam) are shown as spaces, as Vietnamese is written today.

Use: import lessonkit as K; K.init(research_dir, manifests, earlier_stop_dirs); steps from K.meet(...), K.build(...) ...;
then K.write(out_dir, header, lessons).
"""
import json
import os
import subprocess
import tempfile
import wave
import unicodedata

nfc = lambda s: unicodedata.normalize("NFC", s)
bare = lambda s: "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))
norm = lambda s: " ".join(nfc(s).replace("-", " ").split())
ALL = [1, 2, 3, 4, 5]
R = TN = SYL = MANIFESTS = None
by_text, used_files, taken = {}, {}, set()


def init(research, manifests, earlier):
    """manifests: lesson folders, the most preferred first. earlier: built stop folders whose tone clips may not be reused."""
    global R, TN, SYL, MANIFESTS
    R, MANIFESTS = research, list(manifests)
    TN = json.load(open(os.path.join(R, "fsi-tones/manifest.json"), encoding="utf-8"))
    for order, m in enumerate(MANIFESTS):
        for c in json.load(open(os.path.join(R, m, "manifest.json"), encoding="utf-8"))["clips"]:
            by_text.setdefault(norm(c["text"]), []).append(dict(c, _dir=m, _order=order))
    SYL = [c for c in TN["clips"] if c["kind"] == "syllable" and c["pitch_agrees"] and not c["unclear"] and not c["pitch_glitch"]]
    for d in earlier:
        taken.update(k[2:] for k in json.load(open(os.path.join(d, "lessons.json"), encoding="utf-8"))["audio"]["clips"] if k.startswith("t-"))


def P(text, voice=None):
    """The best take of a textbook phrase: rechecked by speech recognition first, lower voice first."""
    takes = by_text.get(norm(text))
    assert takes, f"no clip for: {text}"
    if voice:
        takes = [c for c in takes if c["voice"].startswith(voice)]
        assert takes, f"no {voice} take for: {text}"
    c = sorted(takes, key=lambda c: (c["check"] != "confirmed", not str(c["check"]).startswith("confirmed"), c["_order"], not c["voice"].startswith("lower")))[0]
    name = "p" + str(int(c["_dir"][-2:])) + "-" + os.path.splitext(os.path.basename(c["file"]))[0]
    used_files[name] = os.path.join(R, c["_dir"], c["file"])
    return {"src": name, "vi": norm(c["text"]), "en": c["english"], "kind": c["kind"],
            "voice": c["voice"], "check": c["check"], "seconds": c["duration"]}


# ---------- tone clips ----------


def tclip(c):
    name = "t-" + c["id"]
    used_files[name] = os.path.join(R, "fsi-tones", c["file"])
    taken.add(c["id"])
    return {"src": name, "text": nfc(c["text"]), "tone": c["tone"], "curve": [round(v, 1) for v in c["semitones"]]}


def drill(a, b):
    lo, hi = sorted((a, b))
    return [c for c in SYL if c["drill"].startswith(f"Tones ({lo}),({hi})")]


def one(tone, a, b):
    """An unused syllable of this tone from the drill that contrasts tones a and b."""
    for c in drill(a, b):
        if c["tone"] == tone and c["id"] not in taken:
            return tclip(c)
    raise AssertionError(f"no unused tone {tone} clip in drill {a},{b}")


def different(a, b):
    """Two syllables with the same letters and different tones, as the tape pairs them."""
    d = drill(a, b)
    for c in d:
        if c["tone"] != a or c["id"] in taken:
            continue
        for p in d:
            if p["tone"] == b and nfc(p["text"]) == nfc(c["pair_with"] or "") and bare(p["text"]) == bare(c["text"]) and p["id"] not in taken:
                return {"type": "pair", "same": False, "a": tclip(c), "b": tclip(p)}
    raise AssertionError(f"no free pair for tones {a},{b}")


def same(tone):
    """Two separate recordings of one syllable, so the answer is 'same' without replaying one clip."""
    seen = {}
    for c in SYL:
        if c["tone"] != tone or c["id"] in taken:
            continue
        k = nfc(c["text"])
        if k in seen:
            return {"type": "pair", "same": True, "a": tclip(seen[k]), "b": tclip(c)}
        seen[k] = c
    raise AssertionError(f"no repeated syllable for tone {tone}")


def tone(answer, options, a, b):
    assert answer in options
    return {"type": "tone", "clip": one(answer, a, b), "answer": answer, "options": options}


def intro(a, b, text):
    return {"type": "intro_tones", "tones": [a, b], "text": text, "examples": [one(a, a, b), one(b, a, b)]}


# ---------- phrase steps ----------
def meet(text, tip=None, voice=None):
    s = {"type": "meet", "clip": P(text, voice)}
    if tip:
        s["tip"] = tip
    return s


def choose_en(text, others, voice=None):
    c = P(text, voice)
    opts = [c["en"]] + [P(o)["en"] for o in others]
    assert len(set(opts)) == len(opts), f"English options collide for {text}: {opts}"
    return {"type": "choose_en", "clip": c, "answer": c["en"], "options": opts}


def choose_vi(text, others, voice=None):
    c = P(text, voice)
    opts = [c["vi"]] + [P(o)["vi"] for o in others]
    assert len(set(opts)) == len(opts)
    return {"type": "choose_vi", "clip": c, "answer": c["vi"], "options": opts}


def words(text):
    return [w.strip(".,?!").lower() for w in norm(text).split()]


def build(text, extra):
    c = P(text)
    assert not set(extra) & set(words(text)), f"extra tile is part of the answer: {text}"
    known = {w for t in by_text for w in words(t)}
    assert all(nfc(x) in known for x in extra), f"extra tile is not a word of these lessons: {extra}"
    return {"type": "build", "clip": c, "answer": words(text), "tiles": words(text) + [nfc(x) for x in extra]}


def reply(prompt, answer, others, voice=None):
    p, a = P(prompt, voice), P(answer)
    opts = [{"vi": a["vi"], "en": a["en"]}] + [{"vi": P(o)["vi"], "en": P(o)["en"]} for o in others]
    assert len({o["vi"] for o in opts}) == len(opts)
    return {"type": "reply", "clip": p, "answer_clip": a, "answer": a["vi"], "options": opts}


def ask(text, question, answer, others, voice=None):
    return {"type": "ask", "clip": P(text, voice), "question": question, "answer": answer, "options": [answer] + others}


def note(title, body, basis):
    return {"type": "note", "title": title, "body": body, "basis": basis}



def write(out, header, lessons):
    """Write <out>/audio.wav (every clip used, 16 kHz mono) and <out>/lessons.json. header: stop, station, title, built, credits."""
    os.makedirs(out, exist_ok=True)
    for i, lesson in enumerate(lessons, 1):
        lesson["n"] = i
    TONE_LABEL = {1: "level", 2: "high-rising", 3: "mid-rising", 4: "low-falling", 5: "low-rising"}
    TONE_VN = {1: "ngang", 2: "sắc", 3: "hỏi · ngã", 4: "huyền", 5: "nặng"}
    tones = {str(k): {"label": TONE_LABEL[k], "vn": TONE_VN[k], "mark": "no mark" if TN["tones"][str(k)]["mark"] == "none" else TN["tones"][str(k)]["mark"],
                      "curve": [round(v, 1) for v in TN["tones"][str(k)]["mean_contour_semitones"]]} for k in range(1, 6)}

    # One WAV file holds every clip (16 kHz, 16-bit, mono); lessons.json says where each clip starts and how long it is.
    RATE, GAP = 16000, 800
    pcm, index = bytearray(), {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, src in sorted(used_files.items()):
            w = os.path.join(tmp, name + ".wav")
            subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{RATE}", "-c", "1", src, w], check=True)
            with wave.open(w, "rb") as f:
                assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (RATE, 1, 2)
                frames = f.readframes(f.getnframes())
            index[name] = [len(pcm) // 2, len(frames) // 2]
            pcm += frames + bytes(GAP * 2)
    with wave.open(os.path.join(out, "audio.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(bytes(pcm))
    data = dict(header, manifests=MANIFESTS, audio={"file": "audio.wav", "rate": RATE, "clips": index}, tones=tones, lessons=lessons)
    json.dump(data, open(os.path.join(out, "lessons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    steps = [s for l in lessons for s in l["steps"]]
    met = {s["clip"]["vi"] for s in steps if s["type"] == "meet"}
    weak = sorted({s["clip"]["vi"] + " [" + s["clip"]["check"] + "]" for s in steps if "vi" in s.get("clip", {}) and s["clip"]["check"] != "confirmed"})
    print("lessons", len(lessons), "| steps", [len(l["steps"]) for l in lessons], "| audio files", len(used_files),
          "| phrases taught", len(met), "| audio MB", round(len(pcm) / 1e6, 2))
    print("clips used that are not fully confirmed:", len(weak))
    for w in weak:
        print("   ", w)
