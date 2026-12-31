"""Add a drill's spoken cues (bare number words) to a lesson's extra entries. A cue is kept only if both readings give it;
its English is the cue's own printed gloss, or the word the regex finds in the English of the response that uses the cue.
usage: mkcues.py <reading a> <reading b> <dialogue json> <out json> <section> <regex with one group>"""
import json, re, sys, unicodedata
pa, pb, pd, out, section, rx = sys.argv[1:7]
nfc = lambda s: unicodedata.normalize("NFC", s)
def cues(p):
    rows = json.load(open(p, encoding="utf-8")); found = {}
    for i, x in enumerate(rows):
        if x["section"] == section and x["kind"] == "cue":
            low = lambda t: nfc(t).lower().replace("rưõi", "rưỡi")   # the cue starts the response with a capital; rưõi is a misprint in lesson 4
            nxt = next(y for y in rows[i + 1:] if y["kind"] == "sentence" and low(x["vi"]) in low(y["vi"]))
            found.setdefault(nfc(x["vi"]), (x["en"], nfc(nxt["vi"]), nxt["en"]))
    return found
a, b = cues(pa), cues(pb)
extra = []
for vi, (en, svi, sen) in a.items():
    if vi not in b: print("only one reading has cue", vi); continue
    word = en or re.search(rx, sen).group(1)
    extra.append(dict(vi=vi, en=word, kind="word", basis=f"drill cue, two readings agree; English from the response that uses it: {svi} = {sen}"))
    print(f"  {vi} = {word}")
json.dump(json.load(open(pd, encoding="utf-8")) + extra, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
