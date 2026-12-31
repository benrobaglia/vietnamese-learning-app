"""A checkpoint: one review lesson for a stop, made only from what the stop's own lessons already contain.

It invents nothing. Every phrase, meaning and recording is a clip that an earlier lesson of the same stop
introduced with a "meet" step, and every tone question, reply question and listening question is a copy of
one an earlier lesson already asks. What is new is only the mix: questions from all the lessons, shuffled,
with wrong answers drawn from the phrases of the whole stop that look most like the right one.

Usage, in a stop's build script, after its LESSONS list is complete:
    from checkpointkit import checkpoint
    LESSONS.append(checkpoint(LESSONS, <stop number>))
The result depends only on the lessons and the stop number, so a rebuild gives the same checkpoint.
a1_review_build.py uses review_steps() the same way over all the stops of a level.
"""
import copy
import random

PLAIN = lambda vi: all(ch.isalpha() or ch in " .,?!" for ch in vi)   # no brackets, quotes or figures


def flat(text):
    """Letters and figures only, lower case, single spaces: for telling when one option sits inside another."""
    return " " + " ".join("".join(ch.lower() if ch.isalnum() else " " for ch in text).split()) + " "


def inside(a, b):
    return a in b or b in a


def words(vi):
    return [w.strip(".,?!").lower() for w in vi.split()]


def checkpoint(lessons, stop):
    steps = review_steps(lessons, 1000 + stop)
    return {"id": "checkpoint", "title": "Checkpoint", "review": True,
            "goal": f"Review the whole stop: {len(steps)} questions on what you have met, and no new words.", "steps": steps}


def review_steps(lessons, seed, per=None, spread=False, ntones=3):
    """The questions of a review over `lessons`. per: questions taken from each lesson (default by how many lessons there are).
    spread: take the copied reply and listening questions from anywhere in a lesson, not its latest ones.
    ntones: how many of the lessons' tone questions to open with, each on a different tone."""
    rng = random.Random(seed)
    met = []                                  # (lesson index, clip) for every phrase introduced, in order
    for li, l in enumerate(lessons):
        seen = set()
        for s in l["steps"]:
            if s["type"] == "meet" and s["clip"]["vi"] not in seen:
                seen.add(s["clip"]["vi"]); met.append((li, s["clip"]))
    assert len({c["vi"] for _, c in met}) >= 12, "too few phrases for a checkpoint"
    vocab = sorted({w for _, c in met for w in words(c["vi"])})
    used = set()

    def pick(li, ok):
        """A phrase of lesson li not yet in the checkpoint: sentences before single words."""
        cands = [c for i, c in met if i == li and c["vi"] not in used and ok(c)]
        if not cands:
            return None
        best = [c for c in cands if len(words(c["vi"])) >= 3] or cands
        c = rng.choice(best); used.add(c["vi"]); return c

    def lookalikes(c, key):
        """Two other phrases of the stop, the ones sharing most words with c; different text and different meaning."""
        w = set(words(c["vi"])); out = []; texts = [flat(c["vi"])]; meanings = [flat(c["en"])]
        pool = [x for _, x in met if x["vi"] != c["vi"]]
        rng.shuffle(pool)
        pool.sort(key=lambda x: (-len(w & set(words(x["vi"]))), abs(len(words(x["vi"])) - len(w))))
        for x in pool:
            t, m = flat(x["vi"]), flat(x["en"])
            # never offer an option that contains another option or is contained in it: both could be right
            if any(inside(t, y) for y in texts) or any(inside(m, y) for y in meanings):
                continue
            texts.append(t); meanings.append(m); out.append(x[key])
            if len(out) == 2:
                return out
        raise AssertionError("no distractors for " + c["vi"])

    def choose_en(li):
        c = pick(li, lambda c: True)
        return c and {"type": "choose_en", "clip": c, "answer": c["en"], "options": [c["en"]] + lookalikes(c, "en")}

    def choose_vi(li):
        c = pick(li, lambda c: True)
        return c and {"type": "choose_vi", "clip": c, "answer": c["vi"], "options": [c["vi"]] + lookalikes(c, "vi")}

    def build(li):
        c = pick(li, lambda c: PLAIN(c["vi"]) and 3 <= len(words(c["vi"])) <= 8)
        if not c:
            return None
        ans = words(c["vi"]); extra = rng.sample([w for w in vocab if w not in ans], 2)
        return {"type": "build", "clip": c, "answer": ans, "tiles": ans + extra}

    def again(li):
        """A reply or listening question that lesson li already asks, the latest one not yet taken."""
        cands = [s for s in reversed(lessons[li]["steps"]) if s["type"] in ("reply", "ask") and s["clip"]["vi"] not in used]
        if not cands:
            return None
        s = rng.choice(cands) if spread else cands[0]
        used.add(s["clip"]["vi"]); return copy.deepcopy(s)

    kinds = [choose_en, again, build, choose_vi]
    per = per or (4 if len(lessons) <= 6 else 3 if len(lessons) <= 8 else 2)
    steps = []
    for li in range(len(lessons)):
        for k in range(per):
            s = kinds[(li + k) % 4](li) or choose_en(li) or choose_vi(li)
            if s:
                steps.append(s)
    rng.shuffle(steps)

    tones, answers = [], set()                # tone questions the lessons already ask, each a different tone
    pool = [s for l in lessons for s in l["steps"] if s["type"] == "tone"]
    rng.shuffle(pool)
    for s in pool:
        if s["answer"] not in answers and len(tones) < ntones:
            answers.add(s["answer"]); tones.append(copy.deepcopy(s))
    return tones + steps
