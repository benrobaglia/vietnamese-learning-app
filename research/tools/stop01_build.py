"""Build the six lessons of stop 1 (Sài Gòn, "Survival basics") from the cut FSI clips.

Every Vietnamese phrase, its English meaning and its audio come from research/fsi-lesson01/manifest.json;
every tone syllable and its measured pitch come from research/fsi-tones/manifest.json.
Nothing Vietnamese is typed here except as a key to look a clip up, and the build fails if a key has no clip.

Usage: python3 -I stop01_build.py <research dir> <output dir>
"""
import json
import os
import struct
import subprocess
import tempfile
import wave
import sys
import unicodedata

R, OUT = sys.argv[1], sys.argv[2]
nfc = lambda s: unicodedata.normalize("NFC", s)
bare = lambda s: "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))
L1 = json.load(open(os.path.join(R, "fsi-lesson01/manifest.json"), encoding="utf-8"))
TN = json.load(open(os.path.join(R, "fsi-tones/manifest.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)
used_files = {}

# ---------- phrase clips ----------
by_text = {}
for c in L1["clips"]:
    by_text.setdefault(nfc(c["text"]), []).append(c)


def P(text, voice=None):
    """The best take of a textbook phrase: rechecked by speech recognition first, lower voice first."""
    takes = by_text.get(nfc(text))
    assert takes, f"no clip for: {text}"
    if voice:
        takes = [c for c in takes if c["voice"].startswith(voice)]
        assert takes, f"no {voice} take for: {text}"
    c = sorted(takes, key=lambda c: (c["check"] != "confirmed", not str(c["check"]).startswith("confirmed"), not c["voice"].startswith("lower")))[0]
    name = "p-" + os.path.splitext(os.path.basename(c["file"]))[0]
    used_files[name] = os.path.join(R, "fsi-lesson01", c["file"])
    return {"src": name, "vi": nfc(c["text"]), "en": c["english"], "kind": c["kind"],
            "voice": c["voice"], "check": c["check"], "seconds": c["duration"]}


# ---------- tone clips ----------
SYL = [c for c in TN["clips"] if c["kind"] == "syllable" and c["pitch_agrees"] and not c["unclear"] and not c["pitch_glitch"]]
taken = set()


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
    return [w.strip(".,?!").lower() for w in nfc(text).split()]


def build(text, extra):
    c = P(text)
    assert not set(extra) & set(words(text)), f"extra tile is part of the answer: {text}"
    known = {w for t in by_text for w in words(t)}
    assert all(nfc(x) in known for x in extra), f"extra tile is not a word of this lesson: {extra}"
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


place = lambda w: P(w)["en"]

LESSONS = [
    {"id": "hello", "title": "Hello", "goal": "Greet a man, an older woman and a young woman, and say thank you.", "steps": [
        intro(1, 2, "Vietnamese has tones: the pitch of a syllable is part of the word. Start with two. Level stays flat. High-rising starts high and climbs."),
        different(1, 2), same(2), tone(2, [1, 2], 1, 2), tone(1, [1, 2], 1, 2),
        meet("Chào ông.", "Chào is hello. Ông is how you address a man."),
        meet("Chào bà."), meet("Chào cô."),
        choose_en("Chào bà.", ["Chào ông.", "Chào cô."]),
        choose_vi("Chào cô.", ["Chào ông.", "Chào bà."]),
        meet("Cám ơn ông.", "Cám ơn is thank you."),
        choose_en("Cám ơn cô.", ["Chào cô.", "Cám ơn ông."]),
        build("Cám ơn bà.", ["ông", "chào"]),
        choose_vi("Chào bà.", ["Cám ơn bà.", "Chào cô."], voice="higher"),
        note("Then and now", "These recordings are from 1967 and use polite forms of address. A present-day textbook also teaches Xin chào for hello and bạn for you between equals. There is no recording of those yet.", "Basic Vietnamese (Michigan State University), chapter 1 vocabulary"),
    ]},
    {"id": "how-are-you", "title": "How are you?", "goal": "Ask how someone is, answer, and ask back.", "steps": [
        intro(1, 4, "A new tone: low-falling. It starts well below the level tone and sinks a little."),
        different(1, 4), same(4), tone(4, [1, 4], 1, 4), tone(1, [1, 4], 1, 4), tone(2, [1, 2, 4], 2, 4),
        meet("Ông mạnh giỏi không?", "Mạnh giỏi is well. Không at the end turns it into a question."),
        meet("Dạ mạnh, cám ơn ông.", "Dạ is a polite way to begin an answer."),
        choose_en("Bà mạnh giỏi không?", ["Chào bà.", "Cám ơn bà."]),
        reply("Ông mạnh giỏi không?", "Dạ mạnh, cám ơn ông.", ["Chào ông.", "Cám ơn ông."]),
        meet("Còn ông?", "Còn turns the question back."),
        meet("Dạ tôi cũng mạnh.", "Tôi is I. Cũng is too."),
        choose_vi("Cô mạnh giỏi không?", ["Ông mạnh giỏi không?", "Bà mạnh giỏi không?"]),
        build("Bà mạnh giỏi không?", ["ông", "chào"]),
        reply("Còn ông?", "Dạ tôi cũng mạnh.", ["Ông mạnh giỏi không?", "Chào ông."]),
        build("Dạ tôi cũng mạnh.", ["ông", "không"]),
        choose_en("Dạ mạnh, cám ơn ông. Còn ông?", ["Chào ông. Ông mạnh giỏi không?", "Còn ông? Dạ tôi cũng mạnh."]),
    ]},
    {"id": "where-to", "title": "Where are you going?", "goal": "Ask where someone is going and say where you are going.", "steps": [
        intro(2, 3, "Two rising tones. High-rising starts high. The other starts low, dips, then climbs. In the South the marks ả and ã both sound like this."),
        different(2, 3), same(3), tone(3, [2, 3], 2, 3), tone(2, [2, 3], 2, 3), tone(4, [1, 2, 3, 4], 3, 4),
        meet("Ông đi đâu đó?", "Đi is go. Đâu is where."),
        meet("nhà ga"),
        meet("Tôi đi lại nhà ga.", "Đi lại means go over to."),
        choose_en("Bà đi đâu đó?", ["Bà mạnh giỏi không?", "Chào bà."]),
        meet("khách sạn"), meet("tiệm ăn"),
        choose_en("tiệm ăn", ["nhà ga", "khách sạn"]),
        choose_vi("Tôi đi lại khách sạn.", ["Tôi đi lại nhà ga.", "Tôi đi lại tiệm ăn."]),
        reply("Ông đi đâu đó?", "Tôi đi lại nhà ga.", ["Dạ mạnh, cám ơn ông.", "Chào ông."]),
        build("Tôi đi lại tiệm ăn.", ["đâu", "ông"]),
        build("Cô đi đâu đó?", ["lại", "không"]),
    ]},
    {"id": "places", "title": "Places in town", "goal": "Name eight places and say you are going to each.", "steps": [
        intro(4, 5, "Two low tones. Low-falling sinks. Low-rising starts lowest of all and lifts a little at the end."),
        different(4, 5), same(5), tone(5, [4, 5], 4, 5), tone(4, [4, 5], 4, 5), tone(1, [1, 4, 5], 1, 5),
        meet("bến xe đò"), meet("trường"), meet("nhà băng"), meet("nhà thương"), meet("nhà giây thép"),
        choose_en("nhà thương", ["nhà băng", "nhà ga"]),
        choose_en("bến xe đò", ["trường", "khách sạn"]),
        choose_vi("nhà giây thép", ["nhà thương", "nhà băng"]),
        choose_vi("Tôi đi lại trường.", ["Tôi đi lại nhà thương.", "Tôi đi lại bến xe đò."]),
        meet("Dạ tôi đi lại tiệm ăn.", "Dạ in front makes the answer polite."),
        build("Tôi đi lại nhà băng.", ["thương", "ga"]),
        build("Tôi đi lại bến xe đò.", ["nhà", "đâu"]),
        choose_en("Tôi đi lại nhà giây thép.", ["Tôi đi lại nhà thương.", "Tôi đi lại trường."]),
        note("Then and now", "Three of these words are old-fashioned. Today the bank is ngân hàng, the hospital is bệnh viện and the post office is bưu điện. There is no recording of the new words yet.", "Claude's own knowledge, not checked by a Vietnamese speaker"),
    ]},
    {"id": "me-too", "title": "Me too. And you?", "goal": "Say you are going there too, and turn the question back.", "steps": [
        intro(3, 5, "The two tones that start low and rise. Mid-rising climbs well above the level tone. Low-rising stays below it."),
        different(3, 5), same(1), tone(5, [3, 5], 3, 5), tone(3, [3, 5], 3, 5), tone(2, [2, 3, 5], 2, 5),
        meet("Tôi cũng đi lại nhà ga.", "Cũng goes before the verb."),
        choose_en("Tôi cũng đi lại khách sạn.", ["Tôi đi lại khách sạn.", "Tôi cũng đi lại nhà băng."]),
        build("Tôi cũng đi lại trường.", ["còn", "đâu"]),
        meet("Còn ông, ông đi đâu đó?"),
        meet("Còn tôi, tôi đi lại khách sạn."),
        choose_vi("Còn tôi, tôi đi lại tiệm ăn.", ["Tôi cũng đi lại tiệm ăn.", "Tôi đi lại tiệm ăn."]),
        meet("Vậy thì hay lắm."),
        reply("Tôi đi lại nhà băng. Còn ông?", "Tôi cũng đi lại nhà băng.", ["Dạ tôi cũng mạnh.", "Ông đi đâu đó?"]),
        choose_en("Còn bà, bà đi đâu đó?", ["Bà đi đâu đó?", "Bà mạnh giỏi không?"], voice="higher"),
        build("Còn ông, ông đi đâu đó?", ["tôi", "lại"]),
        choose_en("Vậy thì hay lắm. Tôi cũng đi lại nhà ga.", ["Tôi đi lại nhà ga.", "Tôi cũng đi lại nhà ga."]),
    ]},
    {"id": "conversation", "title": "The whole conversation", "goal": "Follow and take part in the full exchange, with all five tones.", "steps": [
        tone(3, [1, 2, 3, 4, 5], 1, 3), tone(5, [1, 2, 3, 4, 5], 1, 5), tone(2, [1, 2, 3, 4, 5], 2, 4), tone(4, [1, 2, 3, 4, 5], 2, 4),
        different(3, 4),
        reply("Chào ông. Ông mạnh giỏi không?", "Dạ mạnh, cám ơn ông. Còn ông?", ["Tôi đi lại nhà ga.", "Vậy thì hay lắm."]),
        reply("Dạ mạnh, cám ơn ông. Còn ông?", "Dạ tôi cũng mạnh.", ["Tôi cũng đi lại nhà ga.", "Chào ông."]),
        reply("Ông đi đâu đó?", "Dạ tôi đi lại bến xe đò. Còn ông, ông đi đâu đó?", ["Dạ mạnh, cám ơn ông. Còn ông?", "Chào ông. Ông mạnh giỏi không?"]),
        reply("Dạ tôi đi lại bến xe đò. Còn ông, ông đi đâu đó?", "Tôi cũng đi lại bến xe đò.", ["Dạ tôi cũng mạnh.", "Cám ơn ông."]),
        ask("Chào cô. Cô đi đâu đó? Dạ tôi đi lại nhà thương.", "Where is she going?", place("nhà thương"), [place("nhà băng"), place("trường")]),
        ask("Tôi mạnh, cám ơn cô. Còn cô?", "Who is the speaker talking to?", "a young woman", ["a man", "an older or married woman"]),
        build("Ông mạnh giỏi không?", ["đâu", "tôi"]),
        build("Dạ mạnh, cám ơn ông.", ["tôi", "không"]),
        build("Tôi cũng đi lại nhà ga.", ["còn", "đó"]),
        choose_vi("Tôi đi lại trường.", ["Tôi cũng đi lại trường.", "Còn tôi, tôi đi lại trường."], voice="higher"),
        ask("Tôi đi lại khách sạn. Còn ông?", "Where is the speaker going?", place("khách sạn"), [place("tiệm ăn"), place("nhà ga")]),
    ]},
]

# The checkpoint is a review lesson made from the lessons above; see checkpointkit.py.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checkpointkit import checkpoint
LESSONS.append(checkpoint(LESSONS, 1))

for i, lesson in enumerate(LESSONS, 1):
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
with wave.open(os.path.join(OUT, "audio.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(bytes(pcm))

data = {
    "stop": 1, "station": "Sài Gòn", "title": "Survival basics", "built": "2026-12-28",
    "credits": [
        "Audio and phrases: FSI Vietnamese Basic Course, volume 1, lesson 1 and pronunciation tapes (1967, US public domain). Southern Vietnamese.",
        "Notes on present-day wording: Basic Vietnamese by Tung Hoang, Michigan State University (CC BY-NC), chapter 1.",
    ],
    "audio": {"file": "audio.wav", "rate": RATE, "clips": index},
    "tones": tones, "lessons": LESSONS,
}
json.dump(data, open(os.path.join(OUT, "lessons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
steps = [s for l in LESSONS for s in l["steps"]]
print("lessons", len(LESSONS), "| steps", [len(l["steps"]) for l in LESSONS], "| audio files", len(used_files),
      "| phrases taught", len({s["clip"]["vi"] for s in steps if s["type"] == "meet"}))
