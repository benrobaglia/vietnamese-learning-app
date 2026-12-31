"""Recheck every candidate clip on its own, pick the best take(s) per phrase, export.
usage: finalize.py <cut dir> <dest dir>"""
import sys, json, re, wave, unicodedata, difflib, os, subprocess, collections, html, math
import numpy as np
from scipy.signal import resample_poly
import mlx_whisper

cut, dest = sys.argv[1], sys.argv[2]
os.makedirs(dest + "/clips", exist_ok=True)
man = json.load(open(cut + "/manifest.json", encoding="utf-8"))

def toks(s):
    s = unicodedata.normalize("NFC", s.lower()).replace("-", " ")
    return re.sub(r"[^\w\s]", " ", s).split()
def loose(tok):
    t = unicodedata.normalize("NFD", tok)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"^gi(?=[aeiouy])", "d", t)

for c in man["clips"]:
    w = wave.open(f"{cut}/wav/{c['id']}.wav", "rb")
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    w.close()
    a16 = np.concatenate([np.zeros(4000, np.float32), resample_poly(a, 320, 441).astype(np.float32), np.zeros(4000, np.float32)])
    r = mlx_whisper.transcribe(a16, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="vi",
                               condition_on_previous_text=False, verbose=False)
    heard = r["text"].strip()
    c["recheck_heard_as"] = heard
    A, B = [loose(t) for t in toks(heard)], [loose(t) for t in toks(c["text"])]
    sim = difflib.SequenceMatcher(None, A, B).ratio()
    same_tones = [t.replace("cảm", "cám").replace("dây", "giây") for t in toks(heard)] == toks(c["text"])
    if A == B:
        c["check"] = "confirmed" if same_tones else "confirmed, tone spelled differently"
    elif len(B) >= 3 and sim >= 0.6:
        c["check"] = "confirmed with a spelling variant"
    elif len(B) <= 2 and c["heard_exactly"] and c["confidence"] >= 0.9:
        c["check"] = "in-context only (too short to recheck)"
    else:
        c["check"] = "rejected"
    c["_sim"] = sim

groups = collections.OrderedDict()
for c in man["clips"]:
    groups.setdefault(c["text"], []).append(c)

rank_of = {"confirmed": 0, "confirmed, tone spelled differently": 1, "confirmed with a spelling variant": 2,
           "in-context only (too short to recheck)": 3}
final = []; dropped = []
for label, cs in groups.items():
    ok = sorted([c for c in cs if c["check"] != "rejected"], key=lambda c: (rank_of[c["check"]], c["rank"]))
    if not ok:
        dropped.append(label); continue
    picked = [ok[0]]
    for c in ok[1:]:
        f1, f2 = picked[0]["voice_pitch_hz"], c["voice_pitch_hz"]
        if f1 and f2 and abs(math.log2(f2 / f1)) > 0.35 and rank_of[c["check"]] <= 2:
            picked.append(c); break
    for n, c in enumerate(picked):
        c = dict(c); c["take"] = "ab"[n]; c["file"] = f"clips/{c['slug']}-{'ab'[n]}.m4a"
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", f"{cut}/wav/{c['id']}.wav", f"{dest}/{c['file']}"], check=True)
        for k in ("_sim", "rank", "slug", "id"): c.pop(k, None)
        c["voice"] = "lower voice" if (c["voice_pitch_hz"] or 0) < 165 else "higher voice"
        final.append(c)

json.dump(dict(source=man["source"],
               note="Clips cut automatically at pauses; labels come from the textbook, checked by speech recognition. Textbook spelling kept (1967): 'nhà giây thép' is written 'nhà dây thép' today.",
               clips=final, phrases_without_a_usable_clip=dropped),
          open(dest + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# plain listening page
rows = []
for c in final:
    rows.append(f"<tr><td class=k>{c['kind']}</td><td class=vi>{html.escape(c['text'])}</td><td>{html.escape(c['english'])}</td>"
                f"<td><audio controls preload=none src='{html.escape(c['file'])}'></audio></td>"
                f"<td class=s>{c['duration']} s · {c['voice']}<br>{html.escape(c['check'])}</td></tr>")
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FSI Vietnamese lesson 1 clips</title>
<style>
body{{font-family:system-ui,sans-serif;margin:24px;color:#0F2420;background:#F3F6F4}}
h1{{font-size:22px;margin:0 0 4px}} p{{margin:0 0 16px;color:#51645F;max-width:70ch}}
table{{border-collapse:collapse;width:100%;background:#fff;border-radius:12px;overflow:hidden}}
td,th{{padding:8px 12px;border-bottom:1px solid #E3EAE7;text-align:left;vertical-align:middle;font-size:14px}}
th{{font-size:12px;color:#51645F}} .vi{{font-weight:700;font-size:16px}} .k,.s{{color:#51645F;font-size:12px}}
audio{{height:32px;width:220px}} .wrap{{overflow-x:auto}}
</style></head><body>
<h1>FSI Vietnamese Basic Course, lesson 1: {len(final)} clips</h1>
<p>Cut automatically from the public-domain 1967 tape (Southern Vietnamese). Each label is the textbook phrase; the last column says how the label was checked.</p>
<div class="wrap"><table><tr><th>Type</th><th>Vietnamese</th><th>English</th><th>Listen</th><th>Details</th></tr>
{''.join(rows)}
</table></div></body></html>"""
open(dest + "/index.html", "w", encoding="utf-8").write(page)

n = len(final)
print("candidates rechecked:", len(man["clips"]), " phrases:", len(groups), " exported clips:", n, " phrases covered:", len(groups) - len(dropped))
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
