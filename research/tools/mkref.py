"""Merge two independent readings of a lesson's drill pages, plus a reading of its dialogue, into one phrase list.
Only phrases that both readings give with identical letters and marks are kept; the rest need a ruling in <fixes json>.
usage: mkref.py <out json> <source text> <reading a> <reading b> <dialogue json> <fixes json>
fixes json: {"use": {wrong or disputed spelling: spelling to use}, "en": {phrase: corrected English, for a misprint in the book}, "drop": [phrases], "respell": {...}, "aliases": {...}, "rewrite": {heard word: book spelling of several syllables}}"""
import json, sys, re, unicodedata, collections
out, source, pa, pb, pd, pf = sys.argv[1:7]
nfc = lambda s: unicodedata.normalize("NFC", s)
def key(s): return " ".join(re.sub(r"[^\w\s]", " ", nfc(s).lower().replace("-", " ")).split())
def loose(s):
    t = unicodedata.normalize("NFD", key(s)); return "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
fx = json.load(open(pf, encoding="utf-8"))
USE = {key(k): nfc(v) for k, v in fx.get("use", {}).items()}; DROP = {key(k) for k in fx.get("drop", [])}
WHO = {"ᵐ": "to a man", "ʷ": "to an older or married woman", "ᵍ": "to a young woman"}
def english(e):
    if not e: return None
    e = " ".join(e.split()).strip()
    if len(e) > 1 and e[0] in "'‘" : e = e.strip("'‘’. ") 
    who = [WHO[c] for c in "ᵐʷᵍ" if c in e]
    for c in WHO: e = e.replace(c, "")
    e = e.replace("·ᶠ", "").replace("ᶠ", "")   # raised f = "familiar" (anh, chị); the lessons explain it in a note instead
    e = e.replace("[", "").replace("]", "")
    e = re.sub(r"(\d)\$", r"\1 piasters", e)   # the 1967 book writes piasters as a dollar sign after the figure
    e = re.sub(r",(?=[a-z])", ", ", e)
    return e + (f" ({who[0]})" if len(who) == 1 else "")
def kind(vi):
    body = vi.rstrip(".?!")
    if re.search(r"[.?!]\s", body): return "line"
    return "phrase" if vi[-1:] in ".?!" else "word"
def read(p):
    rows = []
    for x in json.load(open(p, encoding="utf-8")):
        if x["kind"] == "cue": continue
        vi = nfc(" ".join(x["vi"].split()))
        vi = USE.get(key(vi), vi)
        if key(vi) not in DROP: rows.append((vi, english(x.get("en"))))
    return rows
A, B = read(pa), read(pb)
ka, kb = {key(v) for v, _ in A}, {key(v) for v, _ in B}
entries = collections.OrderedDict(); pending = []
for vi, en in A:
    k = key(vi)
    if k in kb:
        if k not in entries: entries[k] = dict(vi=vi, en=en, kind=kind(vi), basis="two readings of the drill pages agree")
        elif not entries[k]["en"] and en: entries[k]["en"] = en
    else: pending.append(("A only", vi))
for vi, en in B:
    k = key(vi)
    if k not in ka: pending.append(("B only", vi))
    elif not entries[k]["en"] and en: entries[k]["en"] = en
confirmed = {t for e in entries.values() for t in key(e["vi"]).split()}
single = []
for x in json.load(open(pd, encoding="utf-8")):
    vi = nfc(x["vi"]); k = key(vi)
    if k in entries:
        if not entries[k]["en"]: entries[k]["en"] = x["en"]; entries[k]["basis"] += "; English: " + (x.get("basis") or "dialogue pages")
        continue
    new = [t for t in k.split() if t not in confirmed]
    entries[k] = dict(vi=vi, en=x["en"], kind=x["kind"], basis=x.get("basis") or "dialogue pages, one reading" + ("" if not new else "; words seen nowhere else: " + " ".join(new)))
    if new: single.append((vi, new))
# a printed line of several sentences also gives each sentence on its own, when Vietnamese and English split the same way
def sents(t): return [x.strip() for x in re.split(r"(?<=[.?!])(?<!Mr\.)(?<!Mrs\.)(?<!Lit\.)\s+(?=[^\s(])", t) if x.strip()]
added = 0
for e in list(entries.values()):
    if e["kind"] != "line" or not e["en"]: continue
    m = re.search(r"\s*(\(to [^)]*\))$", e["en"]); who = m.group(1) if m else ""
    vs, es = sents(e["vi"]), sents(e["en"][:m.start()] if m else e["en"])
    if len(vs) != len(es) or len(vs) < 2: continue
    for v, en in zip(vs, es):
        if key(v) not in entries and key(v) not in DROP:
            entries[key(v)] = dict(vi=v, en=(en + " " + who).strip(), kind="phrase", basis="one sentence of a longer printed line: " + e["vi"]); added += 1
print("sentences taken out of longer lines:", added)
ENFIX = {key(k): v for k, v in fx.get("en", {}).items()}
for k, v in ENFIX.items():
    assert k in entries, k
    entries[k]["printed_english"] = entries[k]["en"]; entries[k]["en"] = v
# same letters, different marks inside the final list
byl = collections.defaultdict(set)
for e in entries.values():
    for t in key(e["vi"]).split(): byl[loose(t)].add(t)
noen = [e["vi"] for e in entries.values() if not e["en"]]
for k in [k for k, e in entries.items() if not e["en"]]: del entries[k]   # nothing to show a learner: left out
json.dump(dict(source=source, respell=fx.get("respell", {}), aliases=fx.get("aliases", {}), rewrite=fx.get("rewrite", {}), entries=list(entries.values())),
          open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("entries", len(entries), dict(collections.Counter(e["kind"] for e in entries.values())))
print("not agreed by both readings (left out):", pending)
print("dialogue words with no second reading:", single)
print("no English printed (left out):", len(noen), noen[:12])
print("letter groups with more than one marking:", {l: sorted(v) for l, v in byl.items() if len(v) > 1})
