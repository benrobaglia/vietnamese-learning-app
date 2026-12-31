"""Build the second A0 set (stop 0, part 2, Chợ Lớn, "Endings and vowel pairs"): final consonants, the short vowels
ă and â, and vowels written together. It follows stop00 (tones and single letters) and comes before stop 1.

Nothing Vietnamese is typed here except as a key to look a clip up:
  endings  research/fsi-endings/manifest.json  words of pronunciation tapes 6 and 7 (endings_cut.py); only clips marked
           usable there. Each ending's hint and note are the textbook's own wording (sound_ref.END_HINT, END_NOTE).
  letters  research/fsi-sounds/manifest.json   open syllables of tapes 1 and 4, used as contrasts (tô against tôm)
  words    the cut FSI lessons, as in every other stop (lessonkit.P)
Wrong answers are chosen by rule, not typed: the words of the stop so far that look most like the right answer, and
never one that the textbook says sounds the same in the South (sound_ref.southern_key).

Usage: python3 -I stop00b_build.py <research dir> <output dir>
"""
import collections
import copy
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessonkit as K
import sound_ref as SR
from lessonkit import meet, choose_en, choose_vi, note, nfc

R, OUT = sys.argv[1], sys.argv[2]
K.init(R, ["fsi-lesson03", "fsi-lesson04", "fsi-lesson05", "fsi-lesson02", "fsi-lesson06", "fsi-lesson11", "fsi-lesson15"], [])
GUIDE = "FSI Vietnamese Basic Course, Guide to Pronunciation"

END = json.load(open(os.path.join(R, "fsi-endings/manifest.json"), encoding="utf-8"))
SND = json.load(open(os.path.join(R, "fsi-sounds/manifest.json"), encoding="utf-8"))
ORDER = {"m": 0, "a": 0, "f": 1, "b": 2, "c": 3}       # the take said alone before a pause first, then the listening row
TAKES = collections.defaultdict(list)
for prefix, folder, man in (("e-", "fsi-endings", END), ("s-", "fsi-sounds", SND)):
    for c in man["clips"]:
        if c["usable"] and not (prefix == "s-" and any(t[0] == "e-" for t in TAKES.get(nfc(c["text"]), []))):
            TAKES[nfc(c["text"])].append((prefix, folder, c))
for v in TAKES.values():
    v.sort(key=lambda t: ORDER[t[2]["take"]])


def clip(text, second=False):
    """A checked recording of this word; second=True prefers another take than the one a card plays."""
    takes = TAKES.get(nfc(text))
    assert takes, f"no usable clip for: {text}"
    prefix, folder, c = takes[1] if second and len(takes) > 1 else takes[0]
    name = prefix + c["id"]
    K.used_files[name] = os.path.join(R, folder, c["file"])
    return {"src": name, "text": nfc(c["text"]), "tone": c["tone"]}


def sounds(word):
    """What two answer options may not share: the textbook's Southern sound of the word without its tone, folded a little
    further where a first-week listener (and the speech recogniser) cannot tell two endings or two short vowels apart."""
    on, v, f, _ = SR.southern_key(word)
    if f:
        v = {"â": "ă", "ơ": "ă"}.get(v, v)
    if f == "N3": f = "m"
    if f == "T3": f = "p"
    if f in ("m", "p") and v == "ô": v = "o"
    return on, v, f


POOL = []          # every word the stop has used so far, in order: the wrong answers come from here


def learn(words):
    for w in words.split():
        clip(w)
        if nfc(w) not in POOL:
            POOL.append(nfc(w))
    return None


def near(text, n):
    """The n words of the pool most like this one: same first consonant, same vowel letters, same tone, same kind of ending."""
    t = nfc(text); on, v, f = SR.parts(t); key = SR.southern_key(t)
    kind = lambda x: "nasal" if x in ("m", "n", "ng", "nh") else "stop" if x else "open"

    def score(o):
        o_on, o_v, o_f = SR.parts(o); k = SR.southern_key(o)
        return 3 * (k[0] == key[0]) + 3 * (o_v == v) + (k[3] == key[3]) + (kind(o_f) == kind(f))
    out = []
    for o in sorted([o for o in POOL if o != t], key=lambda o: (-score(o), -POOL.index(o))):
        if all(sounds(o) != sounds(x) for x in [t] + out):
            out.append(o)
        if len(out) == n:
            return out
    raise AssertionError(f"not enough different-sounding words for {text}")


def options(text, n, others):
    others = [nfc(o) for o in others] if others else near(text, n - 1)
    opts = [nfc(text)] + others
    assert len({sounds(o) for o in opts}) == len(opts), f"two options sound the same: {opts}"
    return others


def sp(text, n=3, others=None):
    """Hear a word, choose how it is written."""
    c = clip(text, True)
    return {"type": "spell", "focus": "letter", "clip": c, "answer": c["text"], "options": [c["text"]] + options(text, n, others)}


def wh(text, n=3, others=None):
    """See a word, choose the recording that says it."""
    opts = [clip(text, True)] + [clip(o, True) for o in options(text, n, others)]
    return {"type": "which", "text": opts[0]["text"], "answer": opts[0]["src"], "options": opts}


def ending(key, examples, label=None):
    """A card for one ending or short vowel: the textbook's hint, its conditions, and a few words to listen to."""
    return {"type": "sound", "heading": "New vowel" if key in ("ă", "â") else "New ending", "letter": label or key,
            "hint": END["hints"][key], "note": END["hint_notes"][key], "examples": [clip(e) for e in examples.split()]}


def pair(letters, examples):
    """A card for vowels written together: no English hint exists for these, so the card only lets you listen."""
    ex = examples.split()
    assert all(any(p.strip() in SR.parts(e)[1] or (p.strip() == "qu" and e.startswith("qu")) for p in letters.split(",")) for e in ex), (letters, ex)
    return {"type": "sound", "heading": "Vowels together", "letter": letters, "examples": [clip(e) for e in ex]}


def lesson(id, title, goal, steps):
    return {"id": id, "title": title, "goal": goal, "steps": [s for s in steps if s]}


# the note in "ending-p-ch" says so: check it against every printed word, not only the usable ones
assert all(SR.tone_of(w) in (2, 5) for _, _, row in SR.FINALS.values() for w in row.split() if SR.parts(w)[2] in ("p", "t", "c", "ch"))
G = END["group_text"]
LESSONS = [
    lesson("ending-m", "Ending in m", "Hear a syllable close on m, and tell it from the open syllable.", [
        learn("tô cơ e hô tế cá"),
        note("The end of a syllable", "So far every syllable ended in a vowel. A Vietnamese syllable can also end in a consonant. The textbook describes all of them the same way: the mouth closes for the consonant and stays closed, with no puff of air and no extra sound after it, and the vowel before it is short. Start with m.", GUIDE + ", charts 27 to 36"),
        learn("em tám cơm tôm"),
        ending("-m", "em tám cơm tôm"),
        sp("tôm", 2, ["tô"]), wh("cơm", 2, ["cơ"]), sp("em", 2, ["e"]),
        learn("tim kém giùm hôm"),
        sp("tám"), wh("tim"), sp("hôm", 2, ["hô"]), sp("kém"), wh("giùm"),
        sp("cơm"), wh("tôm"), sp("tim", 4), sp("em"),
    ]),
    lesson("ending-nh", "Ending in nh", "The ending nh, and the n that sounds the same after i and ê.", [
        learn("anh kinh tính đình"),
        ending("-nh", "anh kinh tính đình"),
        sp("anh", 2), wh("tính", 2), sp("kinh"),
        learn("hạnh rãnh in xin chín đến bến"),
        note("After i and ê, n sounds the same", "The textbook puts in, xin, chín, đến and bến in the same chart as anh and kinh: after i or ê, a final n is the n of ten, the same sound as nh.", GUIDE + ", chart 28"),
        sp("xin"), wh("chín"), sp("đến"), wh("bến"), sp("hạnh"),
        sp("đình", 4), wh("in"), sp("rãnh"), sp("tính", 4), wh("anh"),
    ]),
    lesson("ending-ng", "Ending in ng", "The ending ng, and the Southern n that sounds just like it.", [
        learn("hàng đang tháng"),
        ending("-ng", "hàng đang tháng"),
        sp("đang"), wh("tháng"), sp("hàng"),
        learn("kén ngàn còn đón ơn lớn sơn"),
        note("In the South, n often sounds like ng", "The same chart lists kén, ngàn, còn, đón, ơn, lớn and sơn next to hàng and tháng. In this Southern speech a final n after most vowels is the ng of song. Only after i and ê is it the n of ten. So the spelling tells you the word, and your ear will hear ng.", GUIDE + ", chart 29"),
        sp("còn"), wh("lớn"), sp("đón"), wh("sơn"), sp("ơn"),
        sp("ngàn", 4), wh("kén"), sp("tháng", 4), wh("đang"), sp("lớn", 4),
    ]),
    lesson("short-a", "Short vowels: ă, â", "Two new letters that are always short and never end a syllable.", [
        learn("ăn năm lắm thắng"),
        ending("ă", "ăn năm lắm thắng"),
        sp("ăn"), wh("năm"), sp("thắng", 2, ["tháng"]),
        learn("măng trắng đằng bắn cắn"),
        sp("lắm"), wh("đằng", 2, ["đang"]),
        learn("cần bận tân vân"),
        ending("â", "cần bận tân vân"),
        sp("cần"), wh("bận"), sp("tân"),
        learn("đấng hân ngấn"),
        sp("trắng"), wh("vân"), sp("măng", 4), sp("hân"), wh("bắn"), sp("năm", 4), wh("cắn"),
    ]),
    lesson("ending-p-ch", "Ending in p and ch", "Two endings that stop the voice short: the lips close for p, and ch sounds like t.", [
        learn("đẹp bếp giúp lớp"),
        note("Only two tones before p, t, c and ch", "A syllable that ends in one of these stops is cut off short. Every such word in the textbook's lists carries one of two tone marks: the acute accent (high-rising) or the dot below (low-rising).", GUIDE + ", charts 32 to 36"),
        ending("-p", "đẹp bếp giúp lớp"),
        sp("đẹp"), wh("bếp"), sp("giúp"),
        learn("kịp gặp ấp chạp đạp"),
        sp("lớp"), wh("gặp"), sp("ấp"),
        learn("ếch ách cách mạch"),
        ending("-ch", "ếch ách cách mạch"),
        sp("cách"), wh("mạch"),
        learn("mệt chết tết"),
        sp("tết"), wh("ếch"), sp("mệt", 4), sp("kịp", 4), wh("chạp"), sp("chết", 4), wh("đạp"),
    ]),
    lesson("ending-c-t", "Ending in c and t", "The ending c, and the Southern t that sounds just like it.", [
        learn("các nhạc Đức chực"),
        ending("-c", "các nhạc Đức chực"),
        sp("các", 2, ["cách"]), wh("nhạc"), sp("Đức"),
        learn("mét mặt tất"),
        note("In the South, t often sounds like c", "The same chart lists mét, mặt and tất next to các and nhạc. In this Southern speech a final t after most vowels is the k of take. Only after i and ê is it the t of hat, as in tết.", GUIDE + ", chart 34"),
        sp("mặt"), wh("tất"), sp("mét"),
        sp("chực"), wh("các"), sp("tất", 4), wh("mặt", 3, ["mạch", "mệt"]), sp("nhạc", 4), sp("mét", 4), wh("Đức"),
    ]),
    lesson("ending-rounded", "After o, ô and u", "After a rounded vowel the lips close at the end, on ng and on c.", [
        learn("ông không xong đúng"),
        ending("-ong", "ông không xong đúng", "-ong, -ông, -ung"),
        sp("ông"), wh("xong"), sp("đúng"),
        learn("long chồng hổng cũng trung bốn lộn hôn khốn thun bún"),
        sp("bốn"), wh("chồng"), sp("cũng"),
        learn("học đọc chúc"),
        ending("-oc", "học đọc chúc", "-oc, -ôc, -uc"),
        sp("học"), wh("đọc"),
        learn("tốt lột một mốt phút chút"),
        sp("tốt"), wh("phút"), sp("một"),
        sp("không", 4), wh("trung"), sp("chút", 4), wh("lộn"), sp("long", 4), sp("lột"), wh("thun"),
    ]),
    lesson("pairs-i", "Vowel + i or y", "Two vowels in one syllable: start on the first and glide to i.", [
        note("Vowels written together", "Two or three vowel letters together are still one syllable. " + G["1"], GUIDE + ", Diphthongs, group I"),
        learn("hai bài cái ngày"),
        pair("ai, ay", "hai bài cái ngày"),
        learn("tại phải ấy thấy đây"),
        pair("ây", "ấy thấy đây"),
        sp("hai"), wh("thấy"), sp("phải"),
        learn("coi nói tôi thôi mới tới"),
        pair("oi, ôi, ơi", "coi nói tôi thôi mới tới"),
        sp("tôi"), wh("nói"), sp("mới"),
        learn("vui túi tuổi cuối rưỡi người"),
        pair("ui, uôi, ươi", "vui túi tuổi cuối rưỡi người"),
        sp("vui"), wh("người"), sp("cuối"),
        sp("bài", 4), wh("tới"), sp("đây", 4), wh("tại"), sp("thôi", 4), sp("rưỡi"), wh("coi"),
    ]),
    lesson("pairs-ia-ua", "ia, ua, ưa", "Three pairs that end in a neutral sound, not in a full a.", [
        note("Gliding to a neutral sound", G["2"], GUIDE + ", Diphthongs, group II"),
        learn("kia tia nghĩa thia"),
        pair("ia", "kia tia nghĩa thia"),
        learn("mua lúa bùa"),
        pair("ua", "mua lúa bùa"),
        sp("kia"), wh("mua"), sp("lúa"),
        learn("mưa nữa lứa lựa"),
        pair("ưa", "mưa nữa lứa lựa"),
        sp("mưa", 2, ["mua"]), wh("mua", 2, ["mưa"]), sp("nữa"),
        sp("nghĩa", 4), wh("bùa"), sp("lựa", 4), wh("tia"), sp("thia"), sp("lứa", 4),
    ]),
    lesson("pairs-uo-ie", "uô, ươ, iê", "The same three glides inside a word, before a final consonant.", [
        learn("uống muốn cuốn xuống cuộc buộc"),
        pair("uô", "uống muốn cuốn xuống cuộc buộc"),
        sp("muốn"), wh("xuống"), sp("cuộc"),
        learn("thường đường trường được lượt"),
        pair("ươ", "thường đường trường được lượt"),
        sp("đường"), wh("được"), sp("trường"),
        learn("biết Việt chiếc việc miệng"),
        pair("iê", "biết Việt chiếc việc miệng"),
        sp("biết"), wh("miệng"), sp("chiếc"),
        sp("uống", 4), wh("thường"), sp("buộc", 4), wh("cuốn"), sp("lượt", 4), sp("việc"), wh("đường"),
    ]),
    lesson("pairs-u", "Vowel + o or u", "Glide from the first vowel to u: ao, au, âu, eo, êu, iêu, ưu.", [
        note("Gliding to u", G["3"], GUIDE + ", Diphthongs, group III"),
        learn("lau báo bảo chào đạo"),
        pair("au, ao", "lau báo bảo chào đạo"),
        learn("lâu sấu mẫu chầu đậu"),
        pair("âu", "lâu sấu mẫu chầu đậu"),
        sp("chào"), wh("lâu"), sp("đậu"),
        learn("theo méo hẻo mèo mẹo"),
        pair("eo", "theo méo mèo mẹo"),
        learn("kêu nếu lều rệu"),
        pair("êu", "kêu nếu lều rệu"),
        sp("theo"), wh("kêu"), sp("mèo"),
        learn("nhiêu thiếu hiểu nhiều liệu hưu cứu cừu rượu"),
        pair("iêu", "nhiêu thiếu hiểu nhiều liệu"),
        pair("ưu, ươu", "hưu cứu cừu rượu"),
        sp("hiểu"), wh("nhiều"), sp("rượu"),
        sp("lau", 4), wh("nếu"), sp("mẫu", 4), wh("thiếu"), sp("bảo", 4), sp("cứu"), wh("lều"),
    ]),
    lesson("glide-w", "oa, oe, uy and qu", "A quick w sound before the vowel, and the spelling qu.", [
        note("A w before the vowel", G["4"], GUIDE + ", Diphthongs, group IV"),
        learn("tòa hòa hoàn toàn thoáng oánh soát"),
        pair("oa", "tòa hòa hoàn toàn"),
        learn("xoe nhoe khỏe Huế"),
        pair("oe, uê", "xoe nhoe khỏe Huế"),
        sp("tòa"), wh("khỏe"), sp("Huế"),
        learn("truy súy lụy nguy huỳnh khuya nguyên chuyện tuyết thuật ngoài"),
        pair("uy", "truy súy lụy nguy"),
        sp("nguy"), wh("truy"), sp("chuyện"),
        learn("qua quẹo quấy quay"),
        note("The letters qu", "Q is always followed by u, and the u is the w glide: the textbook calls q the special symbol for a k said with rounded lips. In the speech of some Southerners qu is the w alone, with no k.", GUIDE + ", Diphthongs, group IV, note"),
        pair("qu", "qua quẹo quấy quay"),
        sp("qua"), wh("quẹo"), sp("quay"),
        sp("hoàn", 4), wh("khuya"), sp("tuyết", 4), wh("toàn"), sp("ngoài", 4), sp("thoáng"), wh("nguyên"),
    ]),
    lesson("more-words", "Twelve more words", "Read twelve real words that use the endings and vowel pairs.", [
        note("From sounds to words", "Many of the syllables in this stop are everyday words. The twelve in this lesson are spelled only with endings and vowel pairs you have met. Their meanings are the textbook's.", "FSI Vietnamese Basic Course, lessons 2 to 15"),
        meet("người", "Ng at the start, then ươi, which the textbook says is said like ưi. The grave accent is the low-falling tone."),
        meet("bạn", "A final n after a: in the South it ends like the ng of song."),
        meet("tên", "After ê, the final n is the n of ten."),
        choose_en("bạn", ["người", "tên"]), choose_vi("người", ["bạn", "tên"]),
        meet("nói", "Oi: start on o and glide to i."),
        meet("biết", "Iê glides to a neutral sound, and this final t is said like k."),
        meet("mua", "Ua: start on u and glide to a neutral sound."),
        meet("đến", "Ê and the n of ten."),
        choose_en("biết", ["nói", "mua"]), choose_vi("đến", ["tên", "biết"]), choose_en("mua", ["đến", "nói"]),
        meet("hai", "Ai: start on a and glide to i."),
        meet("năm", "The short ă, closed with m."),
        meet("tám", "A long a, closed with m."),
        choose_en("năm", ["hai", "tám"]), choose_vi("tám", ["năm", "hai"]),
        meet("khách sạn", "The ch of khách sounds like the t of hat. Sạn ends like ng."),
        meet("xe hơi", "Ơi: start on ơ and glide to i."),
        choose_en("khách sạn", ["xe hơi", "người"]), choose_vi("xe hơi", ["khách sạn", "hai"]),
        choose_en("tên", ["bạn", "tám"]), choose_en("nói", ["biết", "đến"]), choose_en("hai", ["năm", "mua"]),
    ]),
]


def checkpoint(lessons, seed):
    """A review made only of questions the lessons above already ask: two from each lesson, then the words."""
    rng = random.Random(seed)
    out = []
    for l in lessons:
        qs = [s for s in l["steps"] if s["type"] in ("spell", "which") and len(s["options"]) >= 3]
        if qs:
            out += rng.sample(qs, 2)
    words = [s for l in lessons for s in l["steps"] if s["type"] in ("choose_en", "choose_vi")]
    picked, asked = [], set()
    for s in rng.sample(words, len(words)):
        if s["clip"]["vi"] not in asked and len(picked) < 6:
            asked.add(s["clip"]["vi"]); picked.append(s)
    steps = copy.deepcopy(out + picked)
    return {"id": "checkpoint", "title": "Checkpoint", "review": True,
            "goal": f"Review the whole stop: {len(steps)} questions on endings, vowel pairs and words, and nothing new.", "steps": steps}


LESSONS.append(checkpoint(LESSONS, 2000))

K.write(OUT, {
    "stop": 0, "station": "Chợ Lớn", "title": "Endings and vowel pairs", "built": "2026-12-30",
    "credits": [
        "Audio and words: FSI Vietnamese Basic Course, Guide to Pronunciation (tapes 1, 4, 6 and 7) and lessons 2 to 15 (1967, US public domain). Southern Vietnamese.",
    ],
}, LESSONS)
kinds = collections.Counter(s["type"] for l in LESSONS for s in l["steps"])
print("step kinds:", dict(kinds))
asked = collections.Counter(s["clip"]["text"] if s["type"] == "spell" else s["text"] for l in LESSONS[:-1] for s in l["steps"] if s["type"] in ("spell", "which"))
print("words in the pool:", len(POOL), "| asked about:", len(asked), "| never asked:", " ".join(w for w in POOL if w not in asked and TAKES[w][0][0] == "e-"))
for l in LESSONS[:-1]:
    for s in l["steps"]:
        if s["type"] == "spell": print(f"   {l['id']:15s} hear {s['answer']:8s} | " + "  ".join(s["options"][1:]))
        if s["type"] == "which": print(f"   {l['id']:15s} see  {s['text']:8s} | " + "  ".join(o["text"] for o in s["options"][1:]))
