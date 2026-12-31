"""Recheck every candidate clip on its own, pick the best take(s) per phrase, export.
usage: finalize_lesson.py <dest dir> <ref json> <cut dir> [<cut dir> ...]"""
import sys, json, re, wave, unicodedata, difflib, os, subprocess, collections, html, math
import numpy as np
from scipy.signal import resample_poly
import mlx_whisper

dest, ref_json, cuts = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(dest + "/clips", exist_ok=True)
ref = json.load(open(ref_json, encoding="utf-8"))
RESPELL, ALIASES = ref.get("respell", {}), ref.get("aliases", {})
REWRITE = ref.get("rewrite", {})   # heard word -> book spelling of more than one syllable, e.g. taxi -> tắc xi
man = {"source": ref["source"], "clips": []}
for cut in cuts:
    for c in json.load(open(cut + "/manifest.json", encoding="utf-8"))["clips"]:
        c["_wav"] = f"{cut}/wav/{c['id']}.wav"; man["clips"].append(c)

def toks(s):
    s = unicodedata.normalize("NFC", s.lower()).replace("-", " ")
    for heard, book in REWRITE.items(): s = re.sub(rf"\b{re.escape(heard)}\b", book, s)
    return re.sub(r"[^\w\s]", " ", s).split()
def loose(tok):
    t = unicodedata.normalize("NFD", tok)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
    t = re.sub(r"^gi(?=[aeiouy])", "d", t)
    return ALIASES.get(t, t)

# the model may not write figures, so a spoken price is heard as words and can be compared with the label
from mlx_whisper.tokenizer import get_tokenizer
_tk = get_tokenizer(multilingual=True, num_languages=100, language="vi", task="transcribe")
NODIGITS = [-1] + [i for i in range(_tk.eot) if any(ch.isdigit() for ch in _tk.decode([i]))]
CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(cuts[0])), "recheck-cache.json")
CACHE = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}
fresh = 0

def recheck(c):
    """Have Whisper listen to this one clip on its own and compare what it hears with the label."""
    global fresh
    if "check" in c: return c["check"]
    ck = f"{c['tape']}:{c['source_start']}:{c['source_end']}"
    if ck not in CACHE:
        w = wave.open(c["_wav"], "rb")
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        w.close()
        a16 = np.concatenate([np.zeros(4000, np.float32), resample_poly(a, 320, 441).astype(np.float32), np.zeros(4000, np.float32)])
        CACHE[ck] = mlx_whisper.transcribe(a16, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="vi",
                                           condition_on_previous_text=False, verbose=None, suppress_tokens=NODIGITS)["text"].strip()
        fresh += 1
        if fresh % 20 == 0: json.dump(CACHE, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
    heard = CACHE[ck]
    c["recheck_heard_as"] = heard
    A, B = [loose(t) for t in toks(heard)], [loose(t) for t in toks(c["text"])]
    sim = difflib.SequenceMatcher(None, A, B).ratio()
    same_tones = [RESPELL.get(t, t) for t in toks(heard)] == toks(c["text"])
    if A == B:
        c["check"] = "confirmed" if same_tones else "confirmed, tone spelled differently"
    elif len(B) >= 3 and sim >= 0.6:
        c["check"] = "confirmed with a spelling variant"
    elif len(B) <= 2 and c["heard_exactly"] and c["confidence"] >= 0.9:
        c["check"] = "in-context only (too short to recheck)"
    else:
        c["check"] = "rejected"
    return c["check"]

groups = collections.OrderedDict()
for c in man["clips"]:
    groups.setdefault(c["text"], []).append(c)

rank_of = {"confirmed": 0, "confirmed, tone spelled differently": 1, "confirmed with a spelling variant": 2,
           "in-context only (too short to recheck)": 3}
final = []; dropped = []
for label, cs in groups.items():
    # best-looking take first; stop listening as soon as one is fully confirmed, then look for one take in another voice
    cs.sort(key=lambda c: (c["rank"], -c["confidence"]))
    ok = []
    for c in cs:
        if recheck(c) != "rejected": ok.append(c)
        if c["check"] in ("confirmed", "confirmed, tone spelled differently"): break
    ok.sort(key=lambda c: rank_of[c["check"]])
    if not ok:
        dropped.append(label); continue
    picked = [ok[0]]
    f1 = picked[0]["voice_pitch_hz"]
    other = [c for c in cs if c is not picked[0] and f1 and c["voice_pitch_hz"] and abs(math.log2(c["voice_pitch_hz"] / f1)) > 0.35]
    for c in other[:2]:
        if rank_of.get(recheck(c), 9) <= 2:
            picked.append(c); break
    for n, c in enumerate(picked):
        c = dict(c); c["take"] = "ab"[n]; c["file"] = f"clips/{c['slug']}-{'ab'[n]}.m4a"
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", c["_wav"], f"{dest}/{c['file']}"], check=True)
        for k in ("rank", "slug", "id", "_wav"): c.pop(k, None)
        c["voice"] = "lower voice" if (c["voice_pitch_hz"] or 0) < 165 else "higher voice"
        final.append(c)

json.dump(CACHE, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
json.dump(dict(source=man["source"],
               note="Clips cut automatically at pauses; labels come from the textbook, checked by speech recognition. Textbook spelling kept (1967).",
               clips=final, phrases_without_a_usable_clip=dropped),
          open(dest + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

n = len(final)
print("candidates:", len(man["clips"]), " listened to:", sum("check" in c for c in man["clips"]), " phrases:", len(groups), " exported clips:", n, " phrases covered:", len(groups) - len(dropped))
print("by check:", dict(collections.Counter(c["check"] for c in final)))
print("by kind:", dict(collections.Counter(c["kind"] for c in final)))
print("second takes in another voice:", sum(1 for c in final if c["take"] == "b"))
print("voices:", dict(collections.Counter(c["voice"] for c in final)))
print("total audio s:", round(sum(c["duration"] for c in final), 1))
print("phrases with no usable clip:", dropped)
print("\nspelling-variant confirmations:")
for c in final:
    if c["check"] == "confirmed with a spelling variant": print(f"  '{c['text']}' | recheck '{c['recheck_heard_as']}'")
print("\nin-context only:")
for c in final:
    if c["check"].startswith("in-context"): print(f"  '{c['text']}' ({c['duration']} s, {c['takes_on_tape']} takes on tape) | recheck '{c['recheck_heard_as']}'")
