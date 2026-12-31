"""Build the A1 review: one lesson that mixes questions from every stop of the level.

Nothing is invented and nothing is re-cut. Each stop is treated as one long lesson (its checkpoint left out), and
checkpointkit.review_steps() draws questions from it exactly as a stop's checkpoint does: phrases the stops introduce,
and tone, reply and listening questions they already ask. The audio is copied sample for sample out of each stop's
own audio.wav, so the review plays the same recordings.

Usage: python3 -I a1_review_build.py <lessons dir> <output dir> <stop dir name> [<stop dir name> ...]
"""
import copy
import json
import os
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checkpointkit import review_steps

LESSONS_DIR, OUT, STOPS = sys.argv[1], sys.argv[2], sys.argv[3:]
PER_STOP, TONES, SEED = 5, 5, 1900
CLIPS = ("clip", "answer_clip", "a", "b")


def rename(step, tag):
    """A copy of a step whose recordings are named for the stop they come from, so two stops cannot collide."""
    s = copy.deepcopy(step)
    for k in CLIPS:
        if isinstance(s.get(k), dict) and "src" in s[k]:
            s[k]["src"] = tag + s[k]["src"]
    for c in s.get("examples", []):
        c["src"] = tag + c["src"]
    return s


pseudo, source, tones, manifests, stations = [], {}, None, [], []
for name in STOPS:
    d = json.load(open(os.path.join(LESSONS_DIR, name, "lessons.json"), encoding="utf-8"))
    with wave.open(os.path.join(LESSONS_DIR, name, d["audio"]["file"]), "rb") as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (d["audio"]["rate"], 1, 2)
        pcm = f.readframes(f.getnframes())
    tag = f"s{d['stop']}-"
    for src, (start, length) in d["audio"]["clips"].items():
        source[tag + src] = pcm[start * 2:(start + length) * 2]
    pseudo.append({"steps": [rename(s, tag) for l in d["lessons"] if not l.get("review") for s in l["steps"]]})
    tones = tones or d["tones"]; rate = d["audio"]["rate"]; stations.append(d["station"])
    manifests += [m for m in d.get("manifests", ["fsi-lesson01"]) if m not in manifests]

steps = review_steps(pseudo, SEED, per=PER_STOP, spread=True, ntones=TONES)
lesson = {"id": "a1-review", "n": 1, "title": "All five stops", "review": True,
          "goal": f"{len(steps)} questions from {stations[0]} to {stations[-1]}, mixed, and no new words.", "steps": steps}

GAP = 800
pcm, index = bytearray(), {}
for s in steps:
    for c in [s.get(k) for k in CLIPS] + s.get("examples", []):
        if isinstance(c, dict) and "src" in c and c["src"] not in index:
            index[c["src"]] = [len(pcm) // 2, len(source[c["src"]]) // 2]
            pcm += source[c["src"]] + bytes(GAP * 2)
os.makedirs(OUT, exist_ok=True)
with wave.open(os.path.join(OUT, "audio.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes(bytes(pcm))

data = {
    "review_of": STOPS, "station": "the A1 level", "title": "A1 review", "built": "2026-12-29", "manifests": manifests,
    "credits": [
        "Audio and phrases: FSI Vietnamese Basic Course, volume 1, lessons 1 to 8, volume 2, lessons 11 to 15, and pronunciation tapes (1967, US public domain). Southern Vietnamese.",
        "Notes on present-day wording: Basic Vietnamese by Tung Hoang, Michigan State University (CC BY-NC), chapters 1 and 2.",
    ],
    "audio": {"file": "audio.wav", "rate": rate, "clips": index}, "tones": tones, "lessons": [lesson],
}
json.dump(data, open(os.path.join(OUT, "lessons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
kinds = {}
for s in steps:
    kinds[s["type"]] = kinds.get(s["type"], 0) + 1
per_stop = {}
for s in steps:
    t = s["clip"]["src"].split("-")[0]; per_stop[t] = per_stop.get(t, 0) + 1
print("questions", len(steps), kinds, "| from each stop", per_stop, "| recordings", len(index), "| audio MB", round(len(pcm) / 1e6, 2))
