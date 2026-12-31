"""Build the A0 lessons (stop 0, Bến Thành, "Sounds, tones and letters"): the level before stop 1, for a first-day beginner.

Nothing Vietnamese is typed here except as a key to look a clip up:
  tones    research/fsi-tones/manifest.json   single syllables from pronunciation tapes 2-3, each checked by its pitch curve
  letters  research/fsi-sounds/manifest.json  the vowel drills of tape 1 and the consonant drills of tape 4 (sounds_cut.py);
           only clips marked usable there, and each letter's hint is the textbook's own "somewhat like" wording
  words    the cut FSI lessons, as in every other stop (lessonkit.P)
The tone clips of stops 1 and 2 are not used, so the learner does not hear one recording twice in neighbouring stops.

Usage: python3 -I stop00_build.py <research dir> <output dir> <stop 1 dir> <stop 2 dir>
"""
import collections
import copy
import json
import os
import random
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessonkit as K
from lessonkit import ALL, meet, choose_en, choose_vi, note, nfc

R, OUT, NEIGHBOURS = sys.argv[1], sys.argv[2], sys.argv[3:]
K.init(R, ["fsi-lesson01", "fsi-lesson02", "fsi-lesson04", "fsi-lesson06", "fsi-lesson11", "fsi-lesson12", "fsi-lesson14"], NEIGHBOURS)
GUIDE = "FSI Vietnamese Basic Course, Guide to Pronunciation"

TONE_MARKS = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}


def untoned(s):
    """The syllable without its tone mark. The hats and horns of ê, ô, ơ, ư stay: they are letters, not tones."""
    return unicodedata.normalize("NFC", "".join(ch for ch in unicodedata.normalize("NFD", s) if ch not in TONE_MARKS))


# ---------- tones: any free syllable of the right tone, whichever drill it comes from ----------
used_here, in_lesson, reused = [], set(), []


def begin():
    in_lesson.clear()


def take(c):
    if c["id"] in K.taken:
        reused.append(nfc(c["text"]))
    else:
        used_here.append(c)
    in_lesson.add(c["id"])
    return K.tclip(c)


def free(tone):
    """Clips of this tone not used yet, then, for when those do not fit, clips of earlier A0 lessons. Never one already in this lesson."""
    f = [c for c in K.SYL if c["tone"] == tone and c["id"] not in K.taken]
    return f + [c for c in used_here if c["tone"] == tone and c["id"] not in in_lesson]


def one(tone):
    return take(free(tone)[0])


def intro(a, b, text):
    return {"type": "intro_tones", "tones": [a, b], "text": text, "examples": [one(a), one(b)]}


def tone(answer, options):
    assert answer in options
    return {"type": "tone", "clip": one(answer), "answer": answer, "options": options}


def different(a, b):
    """Two syllables with the same letters and different tones."""
    for c in free(a):
        for p in free(b):
            if untoned(c["text"]) == untoned(p["text"]):
                return {"type": "pair", "same": False, "a": take(c), "b": take(p)}
    raise AssertionError(f"no pair for tones {a},{b}")


def same(t):
    """Two separate recordings of one syllable."""
    seen = {}
    for c in free(t):
        k = nfc(c["text"])
        if k in seen:
            return {"type": "pair", "same": True, "a": take(seen[k]), "b": take(c)}
        seen[k] = c
    raise AssertionError(f"no repeated syllable for tone {t}")


SPELT = collections.defaultdict(dict)          # letters without marks -> {tone: the syllable as the tone drills print it}
for c in K.SYL:
    SPELT[untoned(c["text"])].setdefault(c["tone"], nfc(c["text"]))


def mark(t, n=4):
    """Hear a syllable, choose its spelling among the same letters with other tone marks."""
    for c in free(t):
        others = [v for k, v in sorted(SPELT[untoned(c["text"])].items()) if k != t]
        if len(others) >= n - 1:
            clip = take(c)
            return {"type": "spell", "focus": "tone", "clip": clip, "answer": clip["text"], "options": [clip["text"]] + others[:n - 1]}
    raise AssertionError(f"no syllable of tone {t} printed with {n} tone marks")


# ---------- letters ----------
SND = json.load(open(os.path.join(R, "fsi-sounds/manifest.json"), encoding="utf-8"))
ORDER = {"a": 0, "m": 0, "f": 1, "b": 2, "c": 3}       # the take said alone before a pause first, then the listening row
TAKES = collections.defaultdict(list)
for c in SND["clips"]:
    if c["usable"]:
        TAKES[nfc(c["text"])].append(c)
for v in TAKES.values():
    v.sort(key=lambda c: ORDER[c["take"]])


def S(text, second=False):
    """A checked recording of this syllable; second=True prefers another take than the one a letter card plays."""
    takes = TAKES.get(nfc(text))
    assert takes, f"no usable clip for: {text}"
    c = takes[1] if second and len(takes) > 1 else takes[0]
    name = "s-" + c["id"]
    K.used_files[name] = os.path.join(R, "fsi-sounds", c["file"])
    return {"src": name, "text": nfc(c["text"]), "tone": c["tone"]}


def sound(letter, examples, show=None):
    """A card for one letter: the textbook's hint and a few syllables to listen to."""
    s = {"type": "sound", "letter": show or letter, "hint": SND["hints"][letter], "examples": [S(e) for e in examples]}
    assert all(letter in e or (letter == "c" and e[0] == "k") or (letter == "d" and e.startswith("gi")) or (letter == "i" and e.endswith("y")) for e in examples), (letter, examples)
    if letter in SND["hint_notes"]:
        s["note"] = SND["hint_notes"][letter]
    return s


def spell(text, others):
    """Hear a syllable, choose how it is written."""
    c = S(text, True)
    opts = [c["text"]] + [S(o)["text"] for o in others]
    assert len(set(opts)) == len(opts), opts
    return {"type": "spell", "focus": "letter", "clip": c, "answer": c["text"], "options": opts}


def which(text, others):
    """See a syllable, choose the recording that says it."""
    opts = [S(text, True)] + [S(o, True) for o in others]
    assert len({o["text"] for o in opts}) == len(opts), opts
    return {"type": "which", "text": opts[0]["text"], "answer": opts[0]["src"], "options": opts}


def lesson(id, title, goal, steps):
    return {"id": id, "title": title, "goal": goal, "steps": [s for s in steps if s]}


LESSONS = [
    lesson("two-tones", "Flat or rising?", "Hear the difference between the level tone and the high-rising tone.", [
        begin(),
        note("The pitch is part of the word", "Vietnamese is a tone language: the musical pitch of a word is a meaningful part of its pronunciation. Many pairs of words are identical except for their tones, and are entirely different words. So the first thing to train is your ear.", GUIDE + ", Tones"),
        intro(1, 2, "Start with two tones. Level stays flat, in the middle of the voice. High-rising starts a little higher and climbs sharply."),
        different(1, 2), tone(1, [1, 2]), same(2), tone(2, [1, 2]),
        different(1, 2), tone(2, [1, 2]), same(1), tone(1, [1, 2]), tone(2, [1, 2]),
    ]),
    lesson("letters-i-e-a", "Letters: i, ê, e, a", "Read and hear four vowels. The little hat on ê changes the sound.", [
        begin(),
        note("Letters and sounds", "Vietnamese is written with the Latin alphabet, and a letter stands for the same sound wherever it appears. Each new letter comes with the textbook's hint for its sound. The hints are rough, so always imitate what you hear. Every syllable in this lesson has the level tone.", GUIDE + ", charts 1 to 5"),
        sound("i", ["i", "mi", "ni", "hi"]),
        sound("ê", ["ê", "mê", "nê", "hê"]),
        spell("mê", ["mi"]), spell("ni", ["nê"]), which("hê", ["hi"]),
        sound("e", ["e", "me", "ne", "he"]),
        spell("me", ["mê", "mi"]), which("nê", ["ne", "ni"]),
        sound("a", ["a", "ma", "na", "ha"]),
        spell("na", ["ne", "nê"]), spell("he", ["hê", "ha", "hi"]), which("ma", ["me", "mê"]),
        spell("lê", ["ly", "le", "la"]), which("la", ["le", "lê"]), spell("ly", ["lê", "le"]),
    ]),
    lesson("falling-tone", "The low tone", "Add the low-falling tone and tell three tones apart.", [
        begin(),
        intro(1, 4, "A new tone: low-falling. It starts lower than the level tone, falls a little and levels off. It sounds relaxed."),
        different(1, 4), tone(4, [1, 4]), same(4), tone(1, [1, 4]),
        different(2, 4), tone(4, [1, 2, 4]), tone(2, [1, 2, 4]),
        different(1, 4), tone(1, [1, 2, 4]), tone(4, [1, 2, 4]),
    ]),
    lesson("letters-o", "Letters: o, ô, ơ", "Three letters that look alike and sound different.", [
        begin(),
        sound("o", ["o", "mo", "no", "ho"]),
        sound("ô", ["mô", "nô", "hô", "lô"]),
        spell("mô", ["mo"]), which("no", ["nô"]),
        sound("ơ", ["ơ", "mơ", "nơ", "hơ"]),
        spell("mơ", ["mô", "mo"]), which("hô", ["ho", "hơ"]), spell("lo", ["lô", "lơ"]), spell("nơ", ["no", "nô"]),
        spell("ho", ["ha"]), which("ma", ["mo"]), spell("lơ", ["lê", "le"]), which("hơ", ["hê", "he"]), spell("la", ["lo", "lô"]),
    ]),
    lesson("dipping-tone", "The dipping tone", "Add the tone that dips and then climbs, and tell four tones apart.", [
        begin(),
        intro(2, 3, "A new tone: mid-rising. It starts low, falls slightly, then climbs, but not as high as high-rising. It takes a little longer. In the South the marks ả and ã both sound like this."),
        different(2, 3), tone(3, [2, 3]), same(3), tone(2, [2, 3]),
        different(1, 3), tone(3, [1, 2, 3]),
        different(3, 4), tone(4, [1, 2, 3, 4]), tone(3, [1, 2, 3, 4]), tone(1, [1, 2, 3, 4]),
    ]),
    lesson("letters-u", "Letters: u, ư", "Two more vowels, then all nine together.", [
        begin(),
        sound("u", ["u", "mu", "nu", "lu"]),
        sound("ư", ["ư", "mư", "nư", "lư"]),
        spell("mư", ["mu"]), which("nu", ["nư"]), spell("lu", ["lư"]),
        spell("hư", ["hi", "hơ"]), which("mu", ["mô", "mơ"]), spell("nư", ["nơ", "nu", "ni"]), which("lư", ["lu", "lơ"]),
        spell("mơ", ["ma", "me", "mê"]), spell("nô", ["no", "nu", "nơ"]), which("mi", ["mê", "mư"]), spell("ha", ["ho", "hơ", "he"]),
    ]),
    lesson("heavy-tone", "The low, tight tone", "Meet the fifth tone and tell all five apart.", [
        begin(),
        intro(4, 5, "The last tone: low-rising. It starts where low-falling ends, falls, then rises abruptly, with tightness in the throat."),
        different(4, 5), tone(5, [4, 5]), same(5), tone(4, [4, 5]),
        different(1, 5), tone(5, [1, 4, 5]),
        different(3, 5), tone(3, ALL), tone(5, ALL), tone(2, ALL), tone(4, ALL),
    ]),
    lesson("letters-ph-x-d", "Letters: ph, x, d, gi", "Four spellings that do not sound the way they look.", [
        begin(),
        note("Four letters you already know", "M, n, l and h stand for about the sounds they have in English: the textbook compares them to the m in man, the n in now, the l in line and the h in hog.", GUIDE + ", chart 1"),
        sound("ph", ["pha", "phi", "phô", "phu"]),
        sound("x", ["xa", "xi", "xô", "xu"]),
        spell("xa", ["pha", "ha"]), which("phi", ["xi", "hi"]),
        sound("d", ["di", "dê", "do", "gia", "giơ"], "d, gi"),
        spell("do", ["lo", "no", "ho"]), which("dê", ["lê", "nê"]), spell("gia", ["la", "na", "xa"]),
        spell("xô", ["phô", "hô", "dô"]), which("xu", ["phu", "du"]), spell("phơ", ["xơ", "hơ", "giơ"]),
        spell("di", ["ly", "ni", "xi"]), which("pha", ["xa", "ha", "gia"]),
    ]),
    lesson("tone-marks", "Reading the tone marks", "See a mark on a vowel and know which tone it is.", [
        begin(),
        note("One mark, one tone", "The tone is written on the vowel. No mark is the level tone. An acute accent (á) is high-rising. A hook or a tilde (ả, ã) is mid-rising. A grave accent (à) is low-falling. A dot below (ạ) is low-rising. The hats and horns of ê, ô, ơ and ư are part of the letter, not tone marks.", GUIDE + ", chart 11"),
        mark(2, 2), mark(4, 2), mark(1, 3), mark(3, 3), mark(5, 3),
        mark(2), mark(3), mark(4), mark(5), mark(1),
        tone(3, ALL), tone(5, ALL),
    ]),
    lesson("letters-b-d-t", "Letters: b, đ, t, th", "The crossed đ is the English d. T and th differ by a puff of breath.", [
        begin(),
        sound("b", ["ba", "bà", "bò", "bỏ"]),
        sound("đ", ["đi", "đó", "đò", "đã"]),
        spell("đi", ["di"]), spell("di", ["đi"]), which("đi", ["di", "ly"]),
        sound("t", ["tô", "tà", "tú", "tế"]),
        sound("th", ["thi", "tha", "thu", "thế"]),
        spell("thế", ["tế"]), spell("tủ", ["thủ"]), which("tế", ["thế"]), which("thủ", ["tủ"]),
        spell("bò", ["đò", "tò"]), which("đò", ["bò", "tò"]), spell("tha", ["pha", "ha", "xa"]), spell("thi", ["đi", "phi", "xi"]),
    ]),
    lesson("letters-ch-tr-nh", "Letters: ch, tr, nh, v", "Four more consonants, three of them written with two letters.", [
        begin(),
        sound("ch", ["cha", "chi", "cho", "chê"]),
        sound("tr", ["tra", "tre", "tro", "trà"]),
        spell("cha", ["tra"]), spell("tro", ["cho"]), which("trà", ["chà"]), which("chả", ["trả"]),
        sound("nh", ["nha", "nho", "như", "nhà"]),
        spell("nha", ["na", "la"]), which("nho", ["no", "lo"]), spell("như", ["nư", "lư"]),
        sound("v", ["va", "vô", "và", "về"]),
        spell("va", ["gia", "ha", "pha"]), which("vô", ["dô", "hô"]), spell("và", ["bà", "nhà", "tà"]),
    ]),
    lesson("letters-c-kh-g-ng", "Letters: c, k, kh, g, ng", "The sounds made at the back of the mouth, and ng at the start of a word.", [
        begin(),
        sound("c", ["cô", "cơ", "cá", "ký"], "c, k"),
        sound("kh", ["khi", "kho", "khu", "khá"]),
        spell("khó", ["có"]), which("có", ["khó"]), spell("khá", ["cá"]), which("cá", ["khá"]),
        sound("g", ["ga", "gà", "ghi", "ghé"], "g, gh"),
        sound("ng", ["nga", "nghe", "nghi", "ngó"], "ng, ngh"),
        spell("ga", ["nga", "nha"]), which("nga", ["ga", "na"]), spell("nghi", ["ghi", "khi", "ni"]),
        spell("ghi", ["nghi", "khi", "chi"]), which("kho", ["cho", "ho"]), spell("ngó", ["khó", "có"]), which("cô", ["tô", "hô"]),
    ]),
    lesson("letters-s-r", "Letters: s, r, and all together", "The last two consonants, then a mix of every letter so far.", [
        begin(),
        sound("s", ["sa", "so", "số", "sờ"]),
        spell("sa", ["xa"]), spell("xo", ["so"]), which("so", ["xo"]),
        sound("r", ["ra", "rô", "rõ", "rẻ"]),
        spell("ra", ["gia", "la", "nha"]), which("rô", ["dô", "lô"]),
        spell("tha", ["tra", "cha", "sa"]), which("nha", ["nga", "na"]), spell("đi", ["di", "thi", "chi"]),
        spell("khi", ["ghi", "nghi", "hi"]), which("tre", ["nghe", "xe"]), spell("phi", ["thi", "khi", "hi"]),
        spell("gà", ["cà", "bà", "nhà"]), which("cho", ["tro", "so", "kho"]),
    ]),
    lesson("first-words", "Your first words", "Read eleven real words with the letters and tones you know.", [
        begin(),
        note("From sounds to words", "Every syllable you have practised is spelled the way real words are. The words in this lesson use only letters and tones you have met. Their meanings are the textbook's.", "FSI Vietnamese Basic Course, lessons 1 to 14"),
        meet("cô", "C without the puff of breath, ô as in obey, no mark: level tone. Cô is how you address a young woman."),
        meet("bà", "The grave accent is the low-falling tone."),
        meet("chị", "The dot below is the low-rising tone."),
        choose_en("chị", ["cô", "bà"]), choose_vi("bà", ["cô", "chị"]),
        meet("xa", "X sounds like the s in sun."),
        meet("chợ", "The horn makes ơ, and the dot makes it low-rising."),
        meet("phố", "Ph sounds like f. The acute accent is high-rising."),
        choose_en("chợ", ["phố", "xa"]), choose_vi("phố", ["chợ", "xa"]),
        meet("đi chợ", "Đi is go. The crossed đ is the English d."),
        meet("cà phê"), meet("nhà ga"), meet("xe đò"),
        choose_en("cà phê", ["nhà ga", "xe đò"]), choose_vi("nhà ga", ["cà phê", "xe đò"]),
        meet("kỹ sư", "K and c are the same sound. Sư has the s said with the tongue tip curled back."),
        choose_en("xe đò", ["nhà ga", "chợ"]), choose_vi("đi chợ", ["chợ", "đi phố"]), choose_en("kỹ sư", ["chị", "cô"]),
        choose_en("xa", ["phố", "đi chợ"]),
    ]),
]


def checkpoint(lessons, seed):
    """A review made only of questions the lessons above already ask: five tones, the tone marks, the letters, the words."""
    rng = random.Random(seed)
    by = lambda *types: [(l["id"], s) for l in lessons for s in l["steps"] if s["type"] in types]
    out = []
    tones = [s for _, s in by("tone") if s["options"] == ALL]
    seen = set()
    for s in rng.sample(tones, len(tones)):
        if s["answer"] not in seen and len(seen) < 4:
            seen.add(s["answer"]); out.append(s)
    out += rng.sample([s for _, s in by("pair")], 2)
    out += rng.sample([s for _, s in by("spell") if s["focus"] == "tone" and len(s["options"]) == 4], 3)
    letters = collections.defaultdict(list)
    for lid, s in by("spell", "which"):
        if s.get("focus") != "tone":
            letters[lid].append(s)
    for lid, qs in letters.items():
        out += rng.sample([q for q in qs if len(q["options"]) >= 3], 2)
    words = [s for _, s in by("choose_en", "choose_vi")]
    picked, asked = [], set()
    for s in rng.sample(words, len(words)):
        if s["clip"]["vi"] not in asked and len(picked) < 5:
            asked.add(s["clip"]["vi"]); picked.append(s)
    out += picked
    steps = copy.deepcopy(out)
    return {"id": "checkpoint", "title": "Checkpoint", "review": True,
            "goal": f"Review the whole stop: {len(steps)} questions on tones, letters and words, and nothing new.", "steps": steps}


LESSONS.append(checkpoint(LESSONS, 1000))

K.write(OUT, {
    "stop": 0, "station": "Bến Thành", "title": "Sounds, tones and letters", "built": "2026-12-29",
    "credits": [
        "Audio, syllables and words: FSI Vietnamese Basic Course, Guide to Pronunciation (tapes 1 to 4) and lessons 1 to 14 (1967, US public domain). Southern Vietnamese.",
    ],
}, LESSONS)
kinds = collections.Counter(s["type"] for l in LESSONS for s in l["steps"])
print("step kinds:", dict(kinds))
print("tone clips used:", len(used_here), "| syllables heard again from an earlier A0 lesson:", " ".join(reused) or "none")
print("letters taught:", " ".join(s["letter"] for l in LESSONS for s in l["steps"] if s["type"] == "sound"))
