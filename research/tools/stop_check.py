"""Independent check of a stop's lessons.json against the clip manifests it names.

Usage: python3 -I stop_check.py <research dir> <stop dir> [<earlier stop dir> ...]
Words taught in the earlier stops count as already met. Give the earlier stops in order: tone clips may
repeat those of older stops, but not of the two stops just before this one.
"""
import json, os, sys, unicodedata
R, D, EARLIER = sys.argv[1], sys.argv[2], sys.argv[3:]
nfc = lambda s: unicodedata.normalize("NFC", s)
bare = lambda s: "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch)).replace("đ", "d")
untoned = lambda s: nfc("".join(ch for ch in unicodedata.normalize("NFD", s) if ch not in "\u0300\u0301\u0303\u0309\u0323"))   # hats and horns stay
words = lambda t: [w.strip(".,?!").lower() for w in nfc(t).split()]
d = json.load(open(os.path.join(D, "lessons.json"), encoding="utf-8"))
L1 = {(" ".join(nfc(c["text"]).replace("-", " ").split()), c["english"]) for m in d.get("manifests", ["fsi-lesson01"])
      for c in json.load(open(os.path.join(R, m, "manifest.json"), encoding="utf-8"))["clips"]}
EN = {e for _, e in L1}
TN = {c["id"]: c for c in json.load(open(os.path.join(R, "fsi-tones/manifest.json"), encoding="utf-8"))["clips"]}
_snd = os.path.join(R, "fsi-sounds/manifest.json")          # letter drills (sounds_cut.py), used by the A0 stop
SND = json.load(open(_snd, encoding="utf-8")) if os.path.exists(_snd) else {"clips": [], "hints": {}, "hint_notes": {}}
SN = {c["id"]: c for c in SND["clips"]}
_end = os.path.join(R, "fsi-endings/manifest.json")        # endings and vowel pairs (endings_cut.py), used by the second A0 stop
END = json.load(open(_end, encoding="utf-8")) if os.path.exists(_end) else {"clips": [], "hints": {}, "hint_notes": {}}
EN_ = {c["id"]: c for c in END["clips"]}
HINTS, HINT_NOTES = {**SND["hints"], **END["hints"]}, {**SND["hint_notes"], **END["hint_notes"]}
assert not set(SND["hints"]) & set(END["hints"])
SPELLINGS = {nfc(c["text"]) for c in SND["clips"] + END["clips"] if c["usable"]} | {nfc(c["text"]) for c in TN.values()}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sound_ref as SR                                      # only southern_key: which spellings sound alike in the South
def sounds(w):
    on, v, f, _ = SR.southern_key(w)
    if f: v = {"â": "ă", "ơ": "ă"}.get(v, v)
    f = {"N3": "m", "T3": "p"}.get(f, f)
    if f in ("m", "p") and v == "ô": v = "o"
    return on, v, f
AUDIO, RATE = d["audio"]["clips"], d["audio"]["rate"]
import wave
with wave.open(os.path.join(D, d["audio"]["file"]), "rb") as f: NFRAMES = f.getnframes()
bad, n = [], 0
if any(a + b > NFRAMES for a, b in AUDIO.values()): bad.append("a clip runs past the end of the audio file")
met = set(); reused = set()
for e in EARLIER:
    pe = json.load(open(os.path.join(e, "lessons.json"), encoding="utf-8"))
    met.update(w for l in pe["lessons"] for s in l["steps"] if s["type"] == "meet" for w in words(s["clip"]["vi"]))
    if e in EARLIER[-2:]:   # tone syllables are few: a stop may reuse them, except those of the two stops just before it
        reused.update(k for k in pe["audio"]["clips"] if k.startswith("t-"))
before = set(met)
def fail(l, i, why): bad.append(f"lesson {l['n']} step {i + 1}: {why}")
def phrase(l, i, c):
    if (c["vi"], c["en"]) not in L1: fail(l, i, f"phrase or meaning not in the textbook list: {c['vi']}")
    if AUDIO.get(c["src"], [0, 0])[1] < 0.3 * RATE: fail(l, i, f"audio missing: {c['src']}")
def syll(l, i, c):
    m = TN.get(c["src"][2:])
    if not m: return fail(l, i, f"tone clip unknown: {c['src']}")
    if c["src"] in reused: fail(l, i, f"tone clip already used in one of the two stops before: {c['src']}")
    if not (m["tone"] == c["tone"] and m["pitch_agrees"] and nfc(m["text"]) == c["text"]): fail(l, i, f"tone label mismatch: {c['text']}")
    if AUDIO.get(c["src"], [0, 0])[1] < 0.3 * RATE: fail(l, i, f"audio missing: {c['src']}")
def letter(l, i, c):
    """A syllable of the letter drills: the clip must be one whose measurements agree with the printed syllable."""
    m = (EN_ if c["src"].startswith("e-") else SN).get(c["src"][2:])
    if not m: return fail(l, i, f"sound clip unknown: {c['src']}")
    if not m["usable"] or nfc(m["text"]) != c["text"] or m["tone"] != c["tone"]: fail(l, i, f"sound clip not usable or mislabelled: {c['text']}")
    if AUDIO.get(c["src"], [0, 0])[1] < 0.25 * RATE: fail(l, i, f"audio missing: {c['src']}")
def heard(l, i, c):
    (letter if c["src"][:2] in ("s-", "e-") else syll)(l, i, c)
def known(l, i, text, what):
    new = [w for w in words(text) if w not in met]
    if new: fail(l, i, f"{what} uses words not met yet {new}: {text}")
for l in d["lessons"]:
    for i, s in enumerate(l["steps"]):
        n += 1; t = s["type"]
        if "clip" in s and "vi" in s["clip"]: phrase(l, i, s["clip"])
        if t == "meet": met.update(words(s["clip"]["vi"]))
        elif t == "intro_tones":
            for c, k in zip(s["examples"], s["tones"]):
                syll(l, i, c)
                if c["tone"] != k: fail(l, i, "example has the wrong tone")
        elif t == "pair":
            syll(l, i, s["a"]); syll(l, i, s["b"])
            if s["same"] != (s["a"]["tone"] == s["b"]["tone"]): fail(l, i, "same/different answer is wrong")
            if s["a"]["src"] == s["b"]["src"]: fail(l, i, "pair replays one clip")
            if s["same"] and s["a"]["text"] != s["b"]["text"]: fail(l, i, "'same' pair has different syllables")
            if not s["same"] and untoned(s["a"]["text"]) != untoned(s["b"]["text"]): fail(l, i, f"'different' pair differs in more than the tone: {s['a']['text']} {s['b']['text']}")
        elif t == "tone":
            syll(l, i, s["clip"])
            if s["clip"]["tone"] != s["answer"] or s["answer"] not in s["options"] or len(set(s["options"])) != len(s["options"]): fail(l, i, "tone answer or options wrong")
        elif t == "choose_en":
            if s["answer"] != s["clip"]["en"] or s["options"].count(s["answer"]) != 1 or len(set(s["options"])) != len(s["options"]) or not set(s["options"]) <= EN: fail(l, i, "meaning options wrong")
            known(l, i, s["clip"]["vi"], "question")
        elif t == "choose_vi":
            if s["answer"] != s["clip"]["vi"] or s["options"].count(s["answer"]) != 1 or len(set(s["options"])) != len(s["options"]): fail(l, i, "options wrong")
            for o in s["options"]: known(l, i, o, "option")
        elif t == "build":
            if s["answer"] != words(s["clip"]["vi"]) or sorted(s["tiles"])[:0] != [] or any(s["tiles"].count(w) < s["answer"].count(w) for w in s["answer"]): fail(l, i, "tiles cannot make the answer")
            for w in s["tiles"]: known(l, i, w, "tile")
        elif t == "reply":
            phrase(l, i, s["answer_clip"])
            if s["answer"] != s["answer_clip"]["vi"] or [o["vi"] for o in s["options"]].count(s["answer"]) != 1: fail(l, i, "reply options wrong")
            for o in s["options"]:
                if (o["vi"], o["en"]) not in L1: fail(l, i, "reply option not in the textbook list")
                known(l, i, o["vi"], "reply option")
            known(l, i, s["clip"]["vi"], "prompt")
        elif t == "ask":
            if s["options"].count(s["answer"]) != 1: fail(l, i, "ask options wrong")
            known(l, i, s["clip"]["vi"], "recording")
        elif t == "sound":
            key = s["letter"].split(",")[0]
            spelt = [x.strip() for x in s["letter"].split(",")]
            if "hint" in s or key in HINTS:
                if HINTS.get(key) != s.get("hint") or s.get("note") != HINT_NOTES.get(key): fail(l, i, f"hint is not the textbook's for {s['letter']}")
            elif "note" in s: fail(l, i, "a card without a textbook hint may not carry a note of its own")
            if len(s["examples"]) < 2: fail(l, i, "a letter card needs examples")
            for c in s["examples"]:
                letter(l, i, c)
                w = untoned(c["text"]).lower()
                shows = lambda x: w.endswith(x[1:]) if x.startswith("-") else (x in w or (x == "i" and w.endswith("y")))
                if not any(shows(x) for x in spelt): fail(l, i, f"example {c['text']} does not show {s['letter']}")
        elif t == "spell":
            heard(l, i, s["clip"])
            if s["answer"] != s["clip"]["text"] or s["options"].count(s["answer"]) != 1 or len(set(s["options"])) != len(s["options"]) or len(s["options"]) < 2: fail(l, i, "spelling options wrong")
            if not set(s["options"]) <= SPELLINGS: fail(l, i, f"an option is not a syllable of the drills: {s['options']}")
            if s.get("focus") == "tone" and len({untoned(o) for o in s["options"]}) != 1: fail(l, i, "tone-mark options must share their letters")
            if s.get("focus") != "tone" and s["clip"]["src"].startswith("e-") and len({sounds(o) for o in s["options"]}) != len(s["options"]): fail(l, i, f"two options sound the same in the South: {s['options']}")
        elif t == "which":
            for c in s["options"]: heard(l, i, c)
            right = [c for c in s["options"] if c["text"] == s["text"]]
            if len(right) != 1 or right[0]["src"] != s["answer"] or len({c["text"] for c in s["options"]}) != len(s["options"]) or len({c["src"] for c in s["options"]}) != len(s["options"]): fail(l, i, "recording options wrong")
            if any(c["src"].startswith("e-") for c in s["options"]) and len({sounds(c["text"]) for c in s["options"]}) != len(s["options"]): fail(l, i, f"two recordings sound the same in the South: {[c['text'] for c in s['options']]}")
        elif t == "note": pass
        else: fail(l, i, f"unknown step type {t}")
diff = [s for l in d["lessons"] for s in l["steps"] if s["type"] == "pair" and not s["same"]]
print(f"{n} steps checked, {len(bad)} problems")
print("different-tone pairs with the same letters:", sum(bare(s['a']['text']) == bare(s['b']['text']) for s in diff), "of", len(diff))
print("new words taught:", len(met - before), sorted(met - before))
for b in bad: print(" -", b)
sys.exit(1 if bad else 0)
