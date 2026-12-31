"""Recheck the phrase clips, then export tone clips, manifest and a listening page.
usage: tones_finalize.py <cut dir> <dest dir>"""
import sys, os, json, re, unicodedata, difflib, subprocess, collections, html, base64
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from scipy.signal import resample_poly
import mlx_whisper
import tonelib as T

cut, dest = sys.argv[1:3]
os.makedirs(dest + "/clips", exist_ok=True)
man = json.load(open(cut + "/manifest.json", encoding="utf-8"))

def norm(s):
    out = []
    for w in re.sub(r"[-.,…!?]", " ", s).split():
        w = unicodedata.normalize("NFD", w.lower())
        w = "".join(c for c in w if unicodedata.category(c) != "Mn").replace("đ", "d")
        w = re.sub(r"[^a-z]", "", w)
        w = re.sub(r"^(gi|d|y|z)", "y", w)
        w = w.replace("ph", "f").replace("x", "s").replace("y", "i")
        if w: out.append(w)
    return "".join(out)
def sim(a, b): return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()

# ---- phrases: second listen for clips the first pass did not confirm ----
for c in man["clips"]:
    if c["kind"] != "phrase": continue
    best = sim(c["whisper_heard"], c["text"]); c["whisper_alone"] = None
    if best < 1:
        a, sr = T.load(f"{cut}/wav/{c['id']}.wav")
        a16 = np.concatenate([np.zeros(6000, np.float32), resample_poly(a, 320, 441).astype(np.float32), np.zeros(6000, np.float32)])
        r = mlx_whisper.transcribe(a16, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="vi",
                                   condition_on_previous_text=False, verbose=False)
        c["whisper_alone"] = r["text"].strip()
        best = max(best, sim(c["whisper_alone"], c["text"]))
    c["check"] = ("confirmed by speech recognition" if best == 1 else
                  "nearly confirmed (one sound heard differently)" if best >= 0.6 else
                  "placed by its position on the tape only")
for c in man["clips"]:
    if c["kind"] == "syllable":
        c["check"] = "pitch curve matches its tone" if c["pitch_agrees"] else "pitch curve does NOT match its tone"

# ---- export ----
order = {"syllable": 0, "phrase": 1}
final = []
for c in man["clips"]:
    c = dict(c); c["file"] = f"clips/{c['id']}.m4a"
    subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", f"{cut}/wav/{c['id']}.wav", f"{dest}/{c['file']}"], check=True)
    c["semitones"] = c.pop("st"); c.pop("hz", None)
    final.append(c)
out = dict(
    source="FSI Vietnamese Basic Course, Volume 1, Guide to Pronunciation: pronunciation tapes 2, 3 and 5 (US public domain)",
    note=("Tone numbers are the textbook's: 1 level (ngang), 2 high-rising (sắc), 3 mid-rising (hỏi and ngã, one tone in the South), "
          "4 low-falling (huyền), 5 low-rising (nặng). 'semitones' is each clip's pitch curve in 12 points, measured from the "
          "speaker's level tone. Labels come from the textbook; nobody who speaks Vietnamese has checked them by ear."),
    reference_hz=man["reference_hz"], tones=man["tones"], row_check=man.get("row_check"), clips=final, log=man["log"])
json.dump(out, open(dest + "/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- listening page ----
def spark(st, w=54, h=30, cls="sp"):
    if not st: return f'<svg class="{cls}" viewBox="0 0 {w} {h}" aria-hidden="true"></svg>'
    lo, hi = -7.5, 8.5
    y = lambda v: round(h - 2 - (min(max(v, lo), hi) - lo) / (hi - lo) * (h - 4), 1)
    pts = " ".join(f"{round(2 + i * (w - 4) / (len(st) - 1), 1)},{y(v)}" for i, v in enumerate(st))
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" aria-hidden="true"><line x1="0" x2="{w}" y1="{y(0)}" y2="{y(0)}" class="base"/>'
            f'<polyline points="{pts}" class="curve"/></svg>')
audio = []
def btn(c, label=None, small=False):
    audio.append("data:audio/mp4;base64," + base64.b64encode(open(f"{dest}/{c['file']}", "rb").read()).decode())
    tones = "".join(f"({t})" for t in c["tones"])
    flag = ' data-flag="1"' if c.get("unclear") or c["check"].startswith(("placed", "pitch curve does NOT")) else ""
    title = c["check"] + (". " + c["unclear"] if c.get("unclear") else "")
    return (f'<button class="clip{" sm" if small else ""}" data-i="{len(audio) - 1}"{flag} title="{html.escape(title)}" '
            f'aria-label="Play {html.escape(c["text"])}, tone {tones}"><span class="vi">{html.escape(label or c["text"])}</span>'
            f'{"" if small else spark(c["semitones"])}</button>')

T_ = out["tones"]
syl = [c for c in final if c["kind"] == "syllable"]; phr = [c for c in final if c["kind"] == "phrase"]
cards = []
for t in "12345":
    d = T_[t]; ex = [c for c in syl if str(c["tone"]) == t][:4]
    cards.append(f'<div class="tone"><div class="num">Tone {t}</div><h3>{html.escape(d["fsi"])}</h3><div class="vn">{html.escape(d["vn"])} · {html.escape(d["mark"])}</div>'
                 f'{spark(d["mean_contour_semitones"], 160, 84, "big")}<p>{html.escape(d["desc"])}</p><div class="ex">{"".join(btn(c, small=True) for c in ex)}</div></div>')
drills = collections.OrderedDict()
for c in syl: drills.setdefault(c["drill"], collections.OrderedDict()).setdefault(c["tone"], []).append(c)
pairs = []
for name, rows in drills.items():
    body = "".join(f'<div class="row"><span class="lab">Tone {t}</span>{"".join(btn(c) for c in cs)}</div>' for t, cs in rows.items())
    pairs.append(f'<section class="drill"><h3>{html.escape(name.replace(" familiarization", "").replace("Tones", "Tones"))}</h3>{body}</section>')
seqs = collections.OrderedDict()
for c in phr: seqs.setdefault(tuple(c["tones"]), collections.OrderedDict()).setdefault(c["text"] + "|" + c["id"].split("-")[2], []).append(c)
seqhtml = []
for tones, items in seqs.items():
    cells = []
    for key, cs in items.items():
        cells.append(f'<div class="ph">{btn(cs[0])}' + "".join(btn(c, "2nd take", small=True) for c in cs[1:]) + "</div>")
    seqhtml.append(f'<section class="drill"><h3>Tone {tones[0]} then tone {tones[1]}</h3><div class="row wrap">{"".join(cells)}</div></section>')

rc = out["row_check"]; n_ok = sum(c["check"].startswith("confirmed") for c in phr); n_near = sum(c["check"].startswith("nearly") for c in phr)
n_pos = len(phr) - n_ok - n_near; agree = sum(bool(c["pitch_agrees"]) for c in syl)
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FSI Vietnamese tone drills</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:system-ui,-apple-system,sans-serif;margin:0;padding:24px;color:#0F2420;background:#F3F6F4;line-height:1.45}}
main{{max-width:1080px;margin:0 auto}}
h1{{font-size:24px;margin:0 0 6px}} h2{{font-size:18px;margin:36px 0 6px}} h3{{font-size:14px;margin:0 0 8px}}
p{{margin:0 0 12px;color:#51645F;max-width:72ch;font-size:14px}}
.tones{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}}
.tone{{background:#fff;border:1px solid #E3EAE7;border-radius:14px;padding:14px}}
.tone .num{{font-size:12px;color:#075E46;font-weight:700}} .tone h3{{font-size:16px;margin:2px 0}}
.tone .vn{{font-size:12px;color:#51645F;margin-bottom:6px}} .tone p{{font-size:12.5px;margin:6px 0 10px}}
.ex{{display:flex;flex-wrap:wrap;gap:6px}}
svg.big{{width:100%;height:84px;background:#F3F6F4;border-radius:8px}} svg.sp{{width:54px;height:30px;display:block}}
.base{{stroke:#C9D5D0;stroke-width:1;stroke-dasharray:3 3}} .curve{{fill:none;stroke:#0A7C5C;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}}
svg.big .curve{{stroke-width:4}}
.drill{{background:#fff;border:1px solid #E3EAE7;border-radius:14px;padding:14px;margin:10px 0}}
.row{{display:flex;gap:6px;align-items:center;overflow-x:auto;padding:3px 0}} .row.wrap{{flex-wrap:wrap;overflow:visible;gap:10px}}
.lab{{flex:0 0 52px;font-size:12px;color:#51645F}}
.clip{{flex:0 0 auto;min-width:66px;border:1px solid #D5DFDB;background:#fff;border-radius:10px;padding:6px 6px 4px;cursor:pointer;font:inherit;color:inherit;display:flex;flex-direction:column;align-items:center;gap:2px}}
.clip:hover{{border-color:#0A7C5C}} .clip:focus-visible{{outline:3px solid #FFC53D;outline-offset:1px}}
.clip.on{{background:#DDF1E9;border-color:#0A7C5C}} .clip[data-flag]{{border-style:dashed;border-color:#C2410C}}
.clip .vi{{font-weight:700;font-size:15px;white-space:nowrap}} .clip.sm{{min-width:0;padding:4px 9px}} .clip.sm .vi{{font-size:13px;font-weight:600}}
.ph{{display:flex;flex-direction:column;gap:4px;align-items:stretch}}
.key{{font-size:12.5px;color:#51645F}} .key b{{color:#9A3412}}
</style></head><body><main>
<h1>FSI Vietnamese tone drills: {len(final)} clips</h1>
<p>Cut automatically from the public-domain 1967 pronunciation tapes (Southern Vietnamese, one low-pitched voice). Press any tile to hear it. The small curve on a tile is that clip's measured pitch; the dashed line is the speaker's level tone.</p>
<p class="key">Checks: all {len(syl)} single syllables have a pitch curve; {agree} match the tone the textbook gives them. Speech recognition heard {rc['matching_in_order']} of {rc['syllables']} syllables in the textbook's order. Of {len(phr)} phrase clips, {n_ok} were confirmed, {n_near} nearly, and {n_pos} rest on tape position alone. <b>Dashed orange tiles</b> are the doubtful ones; hover for the reason. No Vietnamese speaker has checked any of this by ear.</p>

<h2>The five Southern tones, as measured on the tape</h2>
<p>Each curve is the average of about 36 syllables. Descriptions are the textbook's own.</p>
<div class="tones">{''.join(cards)}</div>

<h2>Single syllables in contrasting pairs ({len(syl)} clips)</h2>
<p>Each block sets two tones against each other, as the textbook does. Tiles in the same column are usually the same syllable with a different tone.</p>
{''.join(pairs)}

<h2>Two-word phrases by tone sequence ({len(phr)} clips, {len(seqs)} sequences)</h2>
<p>Real phrases, grouped by the tone of each word. Most have a second take from the repeat-after-me part of the tape. The textbook gives no English meanings on these pages.</p>
{''.join(seqhtml)}
</main>
<script>
const A = {json.dumps(audio)};
const player = new Audio(); let cur = null;
document.addEventListener('click', e => {{
  const b = e.target.closest('.clip'); if (!b) return;
  if (cur) cur.classList.remove('on');
  cur = b; b.classList.add('on'); player.src = A[+b.dataset.i]; player.play();
}});
player.addEventListener('ended', () => cur && cur.classList.remove('on'));
</script></body></html>"""
open(dest + "/index.html", "w", encoding="utf-8").write(page)

print("exported", len(final), "clips;", len(syl), "syllables,", len(phr), "phrase clips,", len(seqs), "sequences")
print("phrase checks:", dict(collections.Counter(c["check"] for c in phr)))
print("distinct phrases:", len(set((tuple(c['tones']), c['text'], c['id'].split('-')[2]) for c in phr)),
      " with at least one confirmed/nearly take:", len(set((tuple(c['tones']), c['id'].split('-')[2]) for c in phr if not c['check'].startswith('placed'))))
print("flagged unclear in scan:", sorted(set(c["text"] for c in final if c.get("unclear"))))
print("position-only phrase clips:")
for c in phr:
    if c["check"].startswith("placed"): print(f"  ({c['tones'][0]})({c['tones'][1]}) {c['take']} '{c['text']}' | in context '{c['whisper_heard']}' | alone '{c['whisper_alone']}'")
print("page MB:", round(len(page) / 1e6, 2), " total audio s:", round(sum(c["duration"] for c in final), 1))
