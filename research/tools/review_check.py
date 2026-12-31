"""Independent check of a level review (a1-review) against the stops it is drawn from.

It does not use checkpointkit. It verifies, for every question of the review:
  - each recording is one the named stop uses, with the same text, meaning and labels, and the same audio samples;
  - a meaning or sentence question asks about a phrase that the stop introduces, its answer is that phrase's own
    text or meaning, every option is a phrase of the stops, and no option contains another;
  - a tone, reply or listening question is an unchanged copy of one the stop asks;
  - every word on a tile or in an option is a word the stops teach.

Usage: python3 -I review_check.py <lessons dir> <review dir name> <stop dir name> [<stop dir name> ...]
"""
import json
import os
import sys
import wave

LD, REVIEW, STOPS = sys.argv[1], sys.argv[2], sys.argv[3:]
words = lambda vi: [w.strip(".,?!").lower() for w in vi.split()]
flat = lambda t: " " + " ".join("".join(ch.lower() if ch.isalnum() else " " for ch in t).split()) + " "
CLIPS = ("clip", "answer_clip", "a", "b")


def load(name):
    d = json.load(open(os.path.join(LD, name, "lessons.json"), encoding="utf-8"))
    with wave.open(os.path.join(LD, name, d["audio"]["file"]), "rb") as f:
        pcm = f.readframes(f.getnframes())
    return d, pcm


def cut(d, pcm, src):
    start, length = d["audio"]["clips"][src]
    return pcm[start * 2:(start + length) * 2]


def strip(step, tag):
    """The step as its stop would write it: recordings named without the stop tag."""
    s = json.loads(json.dumps(step))
    for c in [s.get(k) for k in CLIPS] + s.get("examples", []):
        if isinstance(c, dict) and "src" in c:
            assert c["src"].startswith(tag), "a question mixes recordings of two stops"
            c["src"] = c["src"][len(tag):]
    return s


stops = {}
for name in STOPS:
    d, pcm = load(name)
    own = [s for l in d["lessons"] if not l.get("review") for s in l["steps"]]
    stops[f"s{d['stop']}-"] = dict(d=d, pcm=pcm, steps=own, met={s["clip"]["vi"]: s["clip"] for s in own if s["type"] == "meet"})
taught = {w for st in stops.values() for vi in st["met"] for w in words(vi)}
phrases = {(c["vi"], c["en"]) for st in stops.values() for c in st["met"].values()}
VI, EN = {v for v, _ in phrases}, {e for _, e in phrases}

r, rpcm = load(REVIEW)
bad, n, per_stop = [], 0, {}
for lesson in r["lessons"]:
    for i, step in enumerate(lesson["steps"]):
        n += 1
        fail = lambda why: bad.append(f"question {i + 1} ({step['type']}): {why}")
        tag = step["clip"]["src"].split("-")[0] + "-"
        if tag not in stops:
            fail("recording from an unknown stop"); continue
        st = stops[tag]; per_stop[tag] = per_stop.get(tag, 0) + 1
        try:
            s = strip(step, tag)
        except AssertionError as e:
            fail(str(e)); continue
        for c, orig in [(c, o) for k in CLIPS for c, o in [(step.get(k), s.get(k))] if isinstance(c, dict)]:
            if orig["src"] not in st["d"]["audio"]["clips"]:
                fail("recording is not in its stop: " + orig["src"]); continue
            if cut(r, rpcm, c["src"]) != cut(st["d"], st["pcm"], orig["src"]):
                fail("audio differs from the stop's recording: " + orig["src"])
            if len(cut(r, rpcm, c["src"])) < 0.3 * r["audio"]["rate"] * 2:
                fail("recording shorter than 0.3 s: " + orig["src"])
        t = s["type"]
        if t in ("tone", "reply", "ask"):
            if s not in st["steps"]:
                fail("not an unchanged copy of a question the stop asks")
            if t != "tone" and s["options"].count(s["answer"]) + [o.get("vi") if isinstance(o, dict) else None for o in s["options"]].count(s["answer"]) != 1:
                fail("the answer is not among the options exactly once")
        elif t in ("choose_en", "choose_vi", "build"):
            c = s["clip"]
            if st["met"].get(c["vi"]) != c:
                fail("phrase is not one the stop introduces, or its labels differ: " + c["vi"]); continue
            if t == "build":
                if s["answer"] != words(c["vi"]) or any(s["tiles"].count(w) < s["answer"].count(w) for w in s["answer"]):
                    fail("tiles cannot make the answer")
                if len(s["tiles"]) != len(s["answer"]) + 2 or set(s["tiles"][len(s["answer"]):]) & set(s["answer"]):
                    fail("spare tiles are wrong")
                if not set(s["tiles"]) <= taught:
                    fail("a tile is not a word the stops teach")
            else:
                key, pool = ("en", EN) if t == "choose_en" else ("vi", VI)
                if s["answer"] != c[key] or s["options"].count(s["answer"]) != 1 or len(s["options"]) != 3 or len(set(s["options"])) != 3:
                    fail("answer or options wrong")
                if not set(s["options"]) <= pool:
                    fail("an option is not a phrase of the stops")
                f = [flat(o) for o in s["options"]]
                if any(a in b for x, a in enumerate(f) for y, b in enumerate(f) if x != y):
                    fail("one option contains another")
                if t == "choose_vi" and not {w for o in s["options"] for w in words(o)} <= taught:
                    fail("an option uses a word the stops do not teach")
        else:
            fail("unexpected kind of question")
used = {c["src"] for l in r["lessons"] for s in l["steps"] for c in [s.get(k) for k in CLIPS] if isinstance(c, dict)}
if used != set(r["audio"]["clips"]):
    bad.append("the audio index and the recordings used do not match")
print(f"{n} questions checked, {len(bad)} problems | from each stop {dict(sorted(per_stop.items()))} | recordings {len(used)}")
for b in bad:
    print("   ", b)
sys.exit(1 if bad else 0)
