"""Render research/syllabus/syllabus.json as a readable page (index.html beside it).

Usage: python3 syllabus_page.py path/to/syllabus.json path/to/index.html
"""
import json
import sys
from html import escape as e

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
S, LEG = d["sources"], d["status_legend"]
per = d["lessons_per_stop"]
count = lambda x: x["built"]["lessons"] if x.get("built") else per   # built stops may have more than the planned number
stops = d["stops"]


def chip(status):
    return f'<span class="chip {status}">{e(LEG[status])}</span>'


def ref(r):
    s = S[r["source"]]
    bits = [f'<span class="src">{e(s["name"])}</span> <span class="part">{e(r["part"])}</span> {chip(r["status"])}']
    if r.get("grammar"):
        bits.append('<span class="gram">' + " · ".join(e(g) for g in r["grammar"]) + "</span>")
    if r.get("note"):
        bits.append(f'<span class="note">{e(r["note"])}</span>')
    return "<li>" + "".join(bits) + "</li>"


def audio_of(stop):
    st = [r["status"] for r in stop["refs"] if r["source"] == "fsi"]
    if "cut" in st:
        return "cut"
    if "tape" in st:
        return "tape"
    return "none"


def stop_html(s):
    cls = "stop open" if s.get("open") else "stop"
    return f'''<li class="{cls}" id="stop-{s["n"]}">
  <div class="dot" aria-hidden="true">{s["n"]}</div>
  <div class="body">
    <div class="head"><h3>{e(s["station"])}</h3><span class="unit">{e(s["title"])}</span></div>
    <p class="cando">{e(s["can_do"])}</p>
    {f'<p class="built"><a href="{e(s["built"]["url"])}">{s["built"]["lessons"]} lessons built, the last a checkpoint: open them</a></p>' if s.get("built") else ''}
    <ul class="refs">{"".join(ref(r) for r in s["refs"])}</ul>
  </div>
</li>'''


def span(lv):   # a level with one stop names its station once
    return e(lv["from"]) if lv["from"] == lv["to"] else f'{e(lv["from"])} to {e(lv["to"])}'


def n_stops(n):
    return f'{n} stop' if n == 1 else f'{n} stops'


def level_html(lv):
    mine = [s for s in stops if s["level"] == lv["id"]]
    return f'''<section class="level" id="level-{lv["id"].lower()}" aria-labelledby="h-{lv["id"]}">
  <header class="lvhead">
    <div class="tag">{lv["id"]}</div>
    <div>
      <h2 id="h-{lv["id"]}">{e(lv["name"])}</h2>
      <p class="stretch">{span(lv)} · {n_stops(len(mine))} · {sum(count(x) for x in mine)} lessons</p>
      <p class="goal">{e(lv["goal"])}</p>
      <dl class="facts"><div><dt>Built on</dt><dd>{e(lv["backbone"])}</dd></div><div><dt>Southern audio</dt><dd>{e(lv["audio"])}</dd></div></dl>
    </div>
  </header>
  <ol class="line">{"".join(stop_html(s) for s in mine)}</ol>
</section>'''


def track_html(t):
    feeds = "".join(ref(r) for r in t["feeds"])
    return f'''<article class="track"><h3>{e(t["name"])}</h3><p class="runs">{e(t["runs"])}</p><p>{e(t["what"])}</p>{f'<ul class="refs">{feeds}</ul>' if feeds else ''}</article>'''


def source_html(k):
    s = S[k]
    rows = [("Level, in its own words", s["own_level"]), ("Contents", s["contents"]), ("Accent", s["dialect"]),
            ("Audio", s["audio"]), ("Licence", s["licence"]), ("What was checked", s["checked"])]
    return f'''<article class="source"><h3><a href="{e(s["url"])}">{e(s["name"])}</a></h3><p class="runs">{e(s["by"])}</p>
<dl class="facts">{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in rows)}</dl></article>'''


n_cut = sum(audio_of(s) == "cut" for s in stops)
n_tape = sum(audio_of(s) == "tape" for s in stops)
n_open = sum(bool(s.get("open")) for s in stops)
n_none = len(stops) - n_cut - n_tape
overview = "".join(
    f'<a class="ov" href="#level-{lv["id"].lower()}"><span class="tag">{lv["id"]}</span><span class="ovname">{e(lv["name"])}</span>'
    f'<span class="ovline">{span(lv)}</span>'
    f'<span class="ovline">{n_stops(sum(s["level"] == lv["id"] for s in stops))}</span></a>'
    for lv in d["levels"])

CSS = """
:root{ /* layout: one reading column; the rail runs down the left of each level, south first */
  --bg:#F3F6F4; --surface:#FFFFFF; --ink:#0F2420; --muted:#51645F; --line:#CFDAD6;
  --jade:#0A7C5C; --jade-ink:#075E46; --jade-tint:#DDF1E9;
  --lantern:#FFC53D; --lantern-ink:#6B4A00; --lantern-tint:#FFF3D1;
  --warn-ink:#9A3412; --warn-tint:#FDE9DD;
  --font:'Be Vietnam Pro',system-ui,-apple-system,'Segoe UI',sans-serif;
}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){ color-scheme:dark;
  --bg:#0D1917; --surface:#152521; --ink:#E9F1EE; --muted:#9FB4AD; --line:#2A423C;
  --jade:#4CC9A0; --jade-ink:#8BE3C4; --jade-tint:#143A2F;
  --lantern:#FFC53D; --lantern-ink:#FFDB85; --lantern-tint:#3A2F0E;
  --warn-ink:#FFA57D; --warn-tint:#40210F; } }
:root[data-theme="dark"]{ color-scheme:dark;
  --bg:#0D1917; --surface:#152521; --ink:#E9F1EE; --muted:#9FB4AD; --line:#2A423C;
  --jade:#4CC9A0; --jade-ink:#8BE3C4; --jade-tint:#143A2F;
  --lantern:#FFC53D; --lantern-ink:#FFDB85; --lantern-tint:#3A2F0E;
  --warn-ink:#FFA57D; --warn-tint:#40210F; }
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);font-size:16px;line-height:1.5}
main{max-width:860px;margin:0 auto;padding:40px 20px 72px;display:flex;flex-direction:column;gap:40px}
h1,h2,h3,p,ul,ol,dl,dd{margin:0;padding:0}
h1{font-size:34px;line-height:1.15;font-weight:800;letter-spacing:-0.01em;text-wrap:balance}
h2{font-size:24px;line-height:1.2;font-weight:800;text-wrap:balance}
h3{font-size:19px;line-height:1.25;font-weight:800}
a{color:var(--jade-ink)}
a:focus-visible{outline:3px solid var(--lantern);outline-offset:2px;border-radius:6px}
.lede{max-width:65ch;color:var(--muted);font-size:17px}
.top{display:flex;flex-direction:column;gap:16px}
.overview{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.ov{display:flex;flex-direction:column;gap:2px;padding:14px 16px;background:var(--surface);border:1px solid var(--line);border-radius:16px;text-decoration:none;color:var(--ink)}
.ovname{font-weight:800;font-size:17px;margin-top:6px}
.ovline{font-size:14px;color:var(--muted)}
.tag{display:inline-flex;align-items:center;justify-content:center;width:44px;height:28px;border-radius:999px;background:var(--lantern);color:#0F2420;font-weight:800;font-size:14px;flex-shrink:0}
.ready{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px;color:var(--muted)}
.ready b{color:var(--ink);font-variant-numeric:tabular-nums}
.legend{display:flex;flex-wrap:wrap;gap:8px}
.chip{display:inline-block;font-size:12px;font-weight:600;line-height:1.3;padding:2px 9px;border-radius:999px;white-space:nowrap;border:1px solid transparent;vertical-align:1px}
.chip.cut{background:var(--jade-tint);color:var(--jade-ink)}
.chip.tape{background:var(--lantern-tint);color:var(--lantern-ink)}
.chip.titles,.chip.recalled,.chip.read{background:transparent;color:var(--muted);border-color:var(--line)}
.chip.unread{background:var(--warn-tint);color:var(--warn-ink)}
.level{display:flex;flex-direction:column;gap:18px}
.lvhead{display:flex;gap:14px;align-items:flex-start;padding:18px;background:var(--surface);border:1px solid var(--line);border-radius:20px}
.lvhead>div:last-child{display:flex;flex-direction:column;gap:6px;min-width:0}
.stretch{font-size:14px;font-weight:600;color:var(--jade-ink)}
.goal{max-width:62ch}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:8px 20px;margin-top:6px}
.facts dt{font-size:12px;font-weight:700;letter-spacing:0.04em;text-transform:uppercase;color:var(--muted)}
.facts dd{font-size:14px}
.line{list-style:none;display:flex;flex-direction:column;position:relative;padding-left:2px}
.line::before{content:"";position:absolute;left:15px;top:6px;bottom:6px;width:4px;border-radius:2px;background:var(--line)}
.stop{display:grid;grid-template-columns:30px minmax(0,1fr);gap:16px;padding:12px 0;position:relative}
.dot{width:30px;height:30px;border-radius:50%;background:var(--jade);color:var(--bg);font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums;box-shadow:0 0 0 4px var(--bg)}
.stop.open .dot{background:var(--bg);color:var(--warn-ink);border:3px dashed var(--warn-ink)}
.body{display:flex;flex-direction:column;gap:6px;min-width:0}
.head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}
.unit{font-size:15px;font-weight:600;color:var(--jade-ink)}
.cando{max-width:62ch}
.built{font-size:14px;font-weight:700}
.refs{list-style:none;display:flex;flex-direction:column;gap:6px;font-size:14px;margin-top:2px}
.refs li{display:block;padding-left:12px;border-left:2px solid var(--line)}
.src{font-weight:700}
.part{color:var(--muted)}
.gram,.note{display:block;color:var(--muted);font-size:13px}
.gram{font-style:italic}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}
.track,.source{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:8px;font-size:15px;min-width:0}
.source .facts{grid-template-columns:1fr}
.runs{font-size:13px;font-weight:600;color:var(--muted)}
.sec{display:flex;flex-direction:column;gap:14px}
.sec>p{max-width:65ch;color:var(--muted)}
.gaps{list-style:none;display:flex;flex-direction:column;gap:10px}
.gaps li{display:grid;grid-template-columns:minmax(0,150px) minmax(0,1fr);gap:4px 16px;padding:12px 0;border-top:1px solid var(--line)}
.gaps .where{font-weight:700;font-size:14px;color:var(--warn-ink)}
.small{font-size:13px;color:var(--muted);max-width:70ch}
@media (max-width:520px){ h1{font-size:28px} .gaps li{grid-template-columns:1fr} .lvhead{flex-direction:column} }
"""

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Đi syllabus map</title>
<meta name="claude:search" content="A syllabus map for a Vietnamese course laid out as a train line from Sài Gòn to Hà Nội. Twenty-one stops in five levels, A0 to B2, each listing the textbook chapters, tapes and phrasebook sections it draws on and how far each has been checked. A reading page with a vertical rail of numbered stops, side tracks for tones and stories, and a list of gaps. Also a course outline or curriculum plan.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,400;0,600;0,700;0,800;1,400&display=swap">
<style>{CSS}</style>
</head>
<body>
<main>
<header class="top">
  <h1>Sài Gòn to Hà Nội in {len(stops)} stops</h1>
  <p class="lede">The course follows the railway north. Each stop is one unit of {per} lessons or a few more, {sum(count(x) for x in stops)} lessons in all, and each level ends at a big station. Under every stop is the free material it draws on and how far that material has been checked.</p>
  <nav class="overview" aria-label="Levels">{overview}</nav>
  <p class="ready"><span><b>{n_cut}</b> {"stop" if n_cut == 1 else "stops"} with Southern audio cut</span><span><b>{n_tape}</b> with audio on tape, not downloaded</span><span><b>{n_none}</b> with no Southern course audio</span><span><b>{n_open}</b> without a theme yet</span></p>
  <div class="legend" aria-label="Status labels">{"".join(chip(k) for k in LEG)}</div>
</header>
{"".join(level_html(lv) for lv in d["levels"])}
<section class="sec" aria-labelledby="h-tracks">
  <h2 id="h-tracks">Running alongside the line</h2>
  <p>These are not stops. They run in parallel and fill the rest of each ride.</p>
  <div class="grid">{"".join(track_html(t) for t in d["tracks"])}</div>
</section>
<section class="sec" aria-labelledby="h-gaps">
  <h2 id="h-gaps">Gaps and unchecked parts</h2>
  <ul class="gaps">{"".join(f'<li><span class="where">{e(g["where"])}</span><span>{e(g["what"])}</span></li>' for g in d["gaps"])}</ul>
</section>
<section class="sec" aria-labelledby="h-sources">
  <h2 id="h-sources">Sources</h2>
  <div class="grid">{"".join(source_html(k) for k in S)}</div>
</section>
<footer class="small">{" ".join(e(n) for n in d["notes"])} Updated {e(d["updated"])}.</footer>
</main>
</body>
</html>
'''
open(out, "w", encoding="utf-8").write(html)
print("stops", len(stops), "lessons", sum(count(x) for x in stops), "| audio cut", n_cut, "tape", n_tape, "none", n_none, "| open", n_open, "| bytes", len(html.encode()))
