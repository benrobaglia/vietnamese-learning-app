"""Build the seven lessons of stop 2 (Biên Hòa) from the cut FSI clips.

Every Vietnamese phrase, its English meaning and its audio come from the manifests of FSI lessons 2, 3 and 1
(research/fsi-lesson0N/manifest.json); every tone syllable and its measured pitch come from research/fsi-tones/manifest.json.
Nothing Vietnamese is typed here except as a key to look a clip up, and the build fails if a key has no clip.
The textbook's hyphens (khách-sạn, Việt-Nam) are shown as spaces, as Vietnamese is written today.

Usage: python3 -I stop02_build.py <research dir> <output dir> <stop 1 dir>
"""
import json
import os
import struct
import subprocess
import tempfile
import wave
import sys
import unicodedata

R, OUT, PREV = sys.argv[1], sys.argv[2], sys.argv[3]
nfc = lambda s: unicodedata.normalize("NFC", s)
bare = lambda s: "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))
MANIFESTS = ["fsi-lesson02", "fsi-lesson03", "fsi-lesson01", "fsi-lesson14"]
norm = lambda s: " ".join(nfc(s).replace("-", " ").split())
TN = json.load(open(os.path.join(R, "fsi-tones/manifest.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)
used_files = {}

# ---------- phrase clips ----------
by_text = {}
for order, m in enumerate(MANIFESTS):
    for c in json.load(open(os.path.join(R, m, "manifest.json"), encoding="utf-8"))["clips"]:
        by_text.setdefault(norm(c["text"]), []).append(dict(c, _dir=m, _order=order))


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
SYL = [c for c in TN["clips"] if c["kind"] == "syllable" and c["pitch_agrees"] and not c["unclear"] and not c["pitch_glitch"]]
taken = {k[2:] for k in json.load(open(os.path.join(PREV, "lessons.json"), encoding="utf-8"))["audio"]["clips"] if k.startswith("t-")}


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


ALL = [1, 2, 3, 4, 5]
MSU2 = "Basic Vietnamese (Michigan State University), chapter 2 vocabulary"
FSI14 = "FSI Vietnamese Basic Course, lesson 14: the English printed beside each word"

LESSONS = [
    {"id": "is-that", "title": "Is that the station?", "goal": "Say what something is, check that you are right, and say what it is not.", "steps": [
        different(1, 3), tone(3, ALL, 1, 3), tone(1, ALL, 1, 3), same(2), tone(5, ALL, 3, 5),
        meet("Đó là nhà ga.", "Đó is that. Là joins two names for the same thing: that is the station."),
        meet("Đó là khách-sạn."),
        choose_en("Đó là nhà băng.", ["Đó là nhà ga.", "Đó là tiệm ăn."]),
        meet("Đó là nhà ga, phải không?", "Phải không at the end asks if you are right: isn't it?"),
        meet("Dạ phải.", "Phải is correct."),
        meet("Không phải. Đó là nhà băng.", "Không phải: not correct."),
        reply("Đó là nhà ga, phải không?", "Dạ phải.", ["Chào ông.", "Cám ơn ông."]),
        meet("Đó không phải là nhà ga.", "Không phải là: is not."),
        choose_vi("Đó không phải là tiệm ăn.", ["Đó là tiệm ăn.", "Đó không phải là nhà băng."]),
        meet("Đó là trường học.", "Trường học is school. In stop 1 you met the short form, trường."),
        build("Đó là nhà thương, phải không?", ["tôi", "đi"]),
        choose_en("Không phải. Đó là nhà ga.", ["Đó không phải là nhà ga.", "Đó là nhà ga, phải không?"]),
        build("Đó không phải là nhà băng.", ["ga", "đi"]),
    ]},
    {"id": "where-is-it", "title": "Where is it?", "goal": "Ask where a place is and follow the answer: end of the street, left, right, behind.", "steps": [
        different(2, 4), tone(4, ALL, 2, 4), tone(2, ALL, 2, 4), same(3), tone(1, ALL, 1, 4),
        meet("Xin lỗi ông.", "Xin lỗi: excuse me."),
        meet("Xin lỗi ông. Nhà ga ở đâu?", "Ở is to be at a place. Ở đâu: is where?"),
        meet("Nhà ga ở cuối đường nầy.", "Đường is street, nầy is this, cuối is the end."),
        meet("Khách-sạn ở bên tay mặt.", "Tay is hand. Bên tay mặt: on the right-hand side."),
        meet("Khách-sạn ở bên tay trái."),
        choose_en("Bến xe đò ở bên tay trái.", ["Khách-sạn ở bên tay mặt.", "Nhà băng ở bên tay mặt."]),
        choose_vi("Khách-sạn ở bên tay mặt.", ["Khách-sạn ở bên tay trái.", "Khách-sạn ở cuối đường nầy."]),
        reply("Xin lỗi ông. Nhà ga ở đâu?", "Nhà ga ở cuối đường nầy.", ["Đó là nhà ga.", "Dạ phải."]),
        build("Nhà băng ở cuối đường nầy.", ["đâu", "tay"]),
        meet("Ở cuối đường nầy, bên tay mặt."),
        meet("Khách-sạn ở đằng sau nhà ga.", "Đằng sau: behind."),
        meet("Khách-sạn ở trước mặt nhà ga.", "Trước mặt: in front of, facing."),
        choose_en("Nhà băng ở đằng sau nhà thương.", ["Nhà thương ở trước mặt nhà băng.", "Nhà băng ở cuối đường nầy."]),
        build("Khách-sạn ở bên tay trái.", ["mặt", "cuối"]),
        note("Spelling then and now", "The 1967 textbook writes nầy for this. When a speech-recognition model listened to these same recordings it wrote này, the usual spelling today. Expect to see both.", "Textbook spelling compared with speech-recognition output; not checked by a Vietnamese speaker"),
    ]},
    {"id": "near-or-far", "title": "Near or far?", "goal": "Ask if something is far, big, new or cheap, and answer yes or no.", "steps": [
        different(1, 5), tone(5, ALL, 1, 5), tone(1, ALL, 1, 5), same(4), tone(2, ALL, 2, 5),
        meet("Có xa không?", "Xa is far. Có and không around a describing word make a yes-or-no question."),
        meet("Dạ không, gần lắm.", "Gần is near. Lắm is very."),
        meet("Có gần không?"),
        meet("Dạ không, xa lắm."),
        choose_en("Dạ không, xa lắm.", ["Dạ không, gần lắm.", "Có xa không?"]),
        meet("Khách-sạn có xa không? Dạ xa lắm.", "What you ask about goes first. To say yes, repeat the word."),
        meet("Có lớn không?"), meet("Dạ không, nhỏ lắm."),
        meet("Có rẻ không?"), meet("Dạ không, mắc lắm."),
        meet("Có mới không?"), meet("Dạ không, cũ lắm."),
        choose_en("Dạ rẻ lắm.", ["Dạ mắc lắm.", "Dạ nhỏ lắm."]),
        choose_vi("Dạ cũ lắm.", ["Dạ mới lắm.", "Dạ lớn lắm."]),
        build("Khách-sạn có lớn không?", ["xa", "nhỏ"]),
        choose_en("Tiệm ăn có rẻ không?", ["Trường học có mới không?", "Khách-sạn có xa không?"]),
        meet("Dạ không có gì.", "The answer to thank you."),
        reply("Cám ơn ông.", "Dạ không có gì.", ["Dạ không, xa lắm.", "Xin lỗi ông."]),
    ]},
    {"id": "your-name", "title": "What's your name?", "goal": "Ask someone's name, give yours, and say who someone is.", "steps": [
        different(2, 5), tone(2, ALL, 2, 5), tone(5, ALL, 2, 5), same(1), tone(3, ALL, 2, 3),
        meet("Xin lỗi ông. Ông tên gì?", "Tên is name. Gì is what."),
        meet("Tôi tên Hải."),
        meet("Tôi tên là Phương.", "Là is optional here. Both forms mean the same."),
        meet("Còn ông, ông tên gì?"),
        choose_en("Xin lỗi bà. Bà tên gì?", ["Xin lỗi ông. Ông tên gì?", "Còn ông, ông tên gì?"]),
        reply("Xin lỗi ông. Ông tên gì?", "Tôi tên Hải.", ["Dạ phải.", "Đó là nhà ga."]),
        meet("Tôi tên John Smith."),
        build("Còn ông, ông tên gì?", ["là", "tôi"]),
        meet("Đó là bà Hải.", "Ông, bà and cô also go in front of a name: Mr., Mrs., Miss."),
        meet("Đó là cô Liên."),
        choose_vi("Đó là bà Phương.", ["Đó là bà Hải.", "Tôi tên là Phương."]),
        meet("Ông là ông Phương, phải không?"),
        build("Tôi tên là Phương.", ["gì", "ông"]),
        reply("Tôi tên Hải. Còn ông, ông tên gì?", "Tôi tên John Smith.", ["Dạ tôi cũng mạnh.", "Tôi đi lại nhà ga."]),
        choose_en("Tôi cũng tên là Phương.", ["Tôi tên là Phương.", "Đó là bà Phương."]),
    ]},
    {"id": "where-from", "title": "American? Vietnamese?", "goal": "Say your nationality, ask about someone else's, and say which languages you speak.", "steps": [
        different(3, 4), tone(3, ALL, 3, 4), tone(4, ALL, 3, 4), same(5), tone(2, ALL, 1, 2),
        meet("người Mỹ", "Người is person. Mỹ is America."),
        meet("Tôi là người Mỹ."),
        meet("Ông là người Anh, phải không?"),
        meet("Không phải. Tôi là người Mỹ."),
        choose_en("Ông là người Mỹ, phải không?", ["Ông là người Anh, phải không?", "Tôi là người Mỹ."]),
        meet("Ông là người Việt, phải không?"),
        meet("Tôi là người Việt."),
        choose_vi("Tôi là người Việt.", ["Tôi là người Mỹ.", "Ông là người Việt, phải không?"]),
        meet("nói tiếng Việt", "Nói is speak. Tiếng is language."),
        meet("Tôi nói tiếng Anh."),
        meet("Ông nói tiếng Việt giỏi lắm!", "Giỏi lắm: very well."),
        build("Tôi là người Mỹ.", ["nói", "tiếng"]),
        reply("Ông là người Anh, phải không?", "Không phải. Tôi là người Mỹ.", ["Tôi tên Hải.", "Dạ không, gần lắm."]),
        meet("Tôi cũng nói tiếng Anh."),
        build("Tôi nói tiếng Anh.", ["người", "là"]),
        choose_en("Cô Liên nói tiếng Anh giỏi lắm!", ["Ông Hải nói tiếng Anh giỏi lắm!", "Tôi nói tiếng Anh."]),
        note("Then and now", "Người, tiếng, Mỹ, Anh and Việt Nam are all in a present-day textbook with the same meanings. One word has changed: the 1967 course calls China and Chinese Tàu, and today's textbook uses Trung Quốc and tiếng Trung. These lessons leave Tàu out.", MSU2),
    ]},
    {"id": "when-arrive", "title": "When did you arrive?", "goal": "Say when you arrived and where you studied, then follow a whole first meeting.", "steps": [
        different(1, 2), tone(4, ALL, 4, 5), tone(5, ALL, 4, 5), different(4, 5), tone(3, ALL, 3, 5),
        meet("Ông đến Việt-Nam hồi nào?", "Đến is arrive. Hồi nào asks when, about the past."),
        meet("Tôi mới đến hôm qua.", "Hôm qua is yesterday. Mới before the verb means just. In lesson 3 mới meant new."),
        meet("Tôi đến tuần trước."), meet("Tôi mới đến tháng trước."), meet("Tôi mới đến năm ngoái."),
        choose_en("Tôi mới đến tuần trước.", ["Tôi mới đến tháng trước.", "Tôi mới đến hôm qua."]),
        choose_vi("Tôi mới đến năm ngoái.", ["Tôi mới đến tuần trước.", "Tôi mới đến hôm qua."]),
        reply("Ông đến Việt-Nam hồi nào?", "Tôi mới đến hôm qua.", ["Tôi là người Mỹ.", "Tôi tên John Smith."]),
        meet("Ông học tiếng Việt ở đâu?", "Học is study."),
        meet("Tôi học ở Mỹ."),
        build("Ông đến Việt-Nam hồi nào?", ["đâu", "học"]),
        reply("Ông nói tiếng Việt giỏi lắm! Ông học ở đâu vậy?", "Dạ tôi học ở Mỹ.", ["Tôi mới đến hôm qua.", "Dạ không có gì."]),
        ask("Ông đến Việt-Nam hồi nào? Tôi mới đến hôm qua.", "When did he arrive?", "Yesterday", ["Last week", "Last year"]),
        build("Tôi cũng học tiếng Việt ở Mỹ.", ["đến", "người"]),
        reply("Ông là người Anh, phải không?", "Không phải. Tôi là người Mỹ.", ["Dạ tôi học ở Mỹ.", "Tôi tên Hải."]),
        ask("Tôi tên Hải. Còn ông, ông tên gì? Tôi tên John Smith.", "What is the first speaker's name?", "Hải", ["John Smith", "Phương"]),
    ]},
    # Lesson 7 was added on 2026-12-29 from FSI lesson 14 (volume 2), to cover family words.
    {"id": "my-family", "title": "My family", "goal": "Name your parents, sister, wife or husband and grandparents, and ask about someone's family.", "steps": [
        meet("Tôi đi với ba tôi.", "Ba: dad. Với: with. Tôi after a person means my, so ba tôi is my dad."),
        meet("Tôi đi với má tôi.", "Má: mom."),
        meet("Tôi đi với ba má tôi.", "Ba má: mom and dad."),
        choose_en("Tôi đi với má tôi.", ["Tôi đi với ba tôi.", "Tôi đi với ba má tôi."]),
        meet("Tôi đi với cha tôi.", "Cha: father."),
        meet("Tôi đi với mẹ tôi.", "Mẹ: mother."),
        meet("Tôi đi với cha mẹ tôi.", "Cha mẹ: parents."),
        choose_vi("Tôi đi với mẹ tôi.", ["Tôi đi với cha tôi.", "Tôi đi với má tôi."]),
        meet("Tôi đi với chị tôi.", "Chị: older sister."),
        meet("Tôi đi với nhà tôi.", "Nhà tôi, word for word my house: my wife, or my husband."),
        choose_en("Tôi đi với nhà tôi.", ["Tôi đi với chị tôi.", "Tôi đi với cha mẹ tôi."]),
        meet("Em trai cô ấy tên Hoàng.", "Em: a younger brother or sister. Em trai: younger brother. Cô ấy: she, her."),
        meet("Bà ấy là mẹ ông Liên.", "Bà ấy: she, of an older woman."),
        ask("Bà ấy là mẹ ông Liên.", "Who is she?", "Mr. Liên's mother", ["Mr. Liên's wife", "Mr. Liên's older sister"]),
        meet("Ba má cô ở đâu?"),
        meet("Dạ chị tôi ở đằng kia kìa.", "Kìa: right there, said while pointing."),
        ask("Ba má cô ở đâu?", "Who is the speaker asking about?", "Her mom and dad", ["Her older sister", "Her husband"]),
        meet("Tôi có vợ rồi.", "Có: have. Vợ: wife. Rồi: already. This is how a man says he is married."),
        meet("Ông ấy có vợ rồi, phải không?"),
        meet("Ông có mấy anh chị em?", "Mấy: how many. Anh chị em: older brothers, older sisters and younger ones, so brothers and sisters."),
        meet("Tôi đi với anh chị em tôi."),
        build("Tôi đi với ba má tôi.", ["cha", "chị"]),
        ask("Em trai cô ấy tên Hoàng.", "Who is Hoàng?", "Her younger brother", ["Her father", "Her husband"]),
        meet("ông nội", "Nội: on the father's side."),
        meet("bà nội"),
        meet("ông ngoại", "Ngoại: on the mother's side."),
        choose_en("ông ngoại", ["ông nội", "bà nội"]),
        build("Tôi đi với chị tôi.", ["má", "em"]),
        note("Two words for each parent", "These recordings give ba and má as dad and mom, and cha and mẹ as father and mother. Vietnamese has no single word for brother or sister: the word always says older or younger.", FSI14),
    ]},
]

# The checkpoint is a review lesson made from the lessons above; see checkpointkit.py.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checkpointkit import checkpoint
LESSONS.append(checkpoint(LESSONS, 2))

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
    "stop": 2, "station": "Biên Hòa", "title": "Finding places, meeting people", "built": "2026-12-28", "manifests": MANIFESTS,
    "credits": [
        "Audio and phrases: FSI Vietnamese Basic Course, volume 1, lessons 1 to 3, volume 2, lesson 14, and pronunciation tapes (1967, US public domain). Southern Vietnamese.",
        "Notes on present-day wording: Basic Vietnamese by Tung Hoang, Michigan State University (CC BY-NC), chapters 1 and 2.",
    ],
    "audio": {"file": "audio.wav", "rate": RATE, "clips": index},
    "tones": tones, "lessons": LESSONS,
}
json.dump(data, open(os.path.join(OUT, "lessons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
steps = [s for l in LESSONS for s in l["steps"]]
print("lessons", len(LESSONS), "| steps", [len(l["steps"]) for l in LESSONS], "| audio files", len(used_files),
      "| phrases taught", len({s["clip"]["vi"] for s in steps if s["type"] == "meet"}))
