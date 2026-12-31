"""Second, independent reading of a lesson's pages: the Mac's text recognition (ocr_pdf.swift) instead of a second reader.
An entry of the first reading is confirmed when the machine reading of the same page (or the page before or after)
has the same letters and marks, in the same order, at any of the resolutions given. Confirmed entries are written out
as "reading b", so that mkref.py keeps exactly the phrases both readings give.
The machine misreads some marks every time (é as ó, ầ as â). So an entry also counts as confirmed when (1) the machine
reading has the same letters in the same order once marks are ignored (and e taken as o), and (2) every word of the entry, marks included,
is confirmed somewhere else: in a fully confirmed entry of this lesson, or in an earlier lesson's agreed phrase list.
usage: ocr_confirm.py <out reading b json> <out report json> <reading a json>[,<more>...] <known ref json>[,<more>...] <ocr json> [<ocr json> ...]"""
import json, sys, re, unicodedata, difflib, collections

out_b, out_report, a_files, known_files, ocr_files = sys.argv[1], sys.argv[2], sys.argv[3].split(","), [f for f in sys.argv[4].split(",") if f], sys.argv[5:]
nfc = lambda s: unicodedata.normalize("NFC", s)

def toks(s):
    s = nfc(s).lower().replace("-", " ")
    s = re.sub(r"[^\w\s]", " ", s)
    # the machine cannot tell the typewriter's l, 1 and i apart; no two Vietnamese words here differ only by that
    return [t.replace("1", "i").replace("l", "i") for t in s.split()]

def bare(t):
    t = unicodedata.normalize("NFD", t)
    # under a mark, the typewriter's e and o look alike to the machine (ghé read as ghó, để as đổ)
    return "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d").replace("e", "o")

def sents(t): return [x.strip() for x in re.split(r"(?<=[.?!])\s+(?=[^\s(])", t) if x.strip()]

# page -> list of token streams (one per resolution and column, lines top to bottom)
streams = collections.defaultdict(list); lines_of = collections.defaultdict(list)
for f in ocr_files:
    for page, rows in json.load(open(f, encoding="utf-8")).items():
        for col in (0, 1):
            part = sorted((r for r in rows if (r["x"] >= 0.5) == bool(col)), key=lambda r: r["y"])
            streams[int(page)].append([t for r in part for t in toks(r["text"])])
        # wide lines can start left and carry on past the middle: also one stream of everything, top to bottom
        streams[int(page)].append([t for r in sorted(rows, key=lambda r: (round(r["y"], 2), r["x"])) for t in toks(r["text"])])
        lines_of[int(page)] += [nfc(r["text"]) for r in rows]

def inside(needle, hay):
    n = len(needle)
    if not n: return False
    first = needle[0]
    return any(hay[i] == first and hay[i:i + n] == needle for i in range(len(hay) - n + 1))

bare_streams = {p: [[bare(t) for t in s] for s in ss] for p, ss in streams.items()}
def found(vi, page, loose=False):
    t = [bare(x) for x in toks(vi)] if loose else toks(vi)
    src = bare_streams if loose else streams
    return any(inside(t, s) for p in (page, page - 1, page + 1) for s in src.get(p, []))
def whole(vi, page, loose=False):
    return found(vi, page, loose) or (len(sents(vi)) > 1 and all(found(s, page, loose) for s in sents(vi)))

A = [x for f in a_files for x in json.load(open(f, encoding="utf-8"))]
for x in A: x["vi"] = " ".join(x["vi"].split())
known = set()
for f in known_files:
    for e in json.load(open(f, encoding="utf-8"))["entries"]: known.update(toks(e["vi"]))
exact = [x for x in A if whole(x["vi"], x["page"])]
for x in exact: known.update(toks(x["vi"]))
B, missing, tier2 = [], [], 0
for x in A:
    vi = x["vi"]
    if whole(vi, x["page"]): B.append(dict(x, confirmed="same letters and marks in the machine reading"))
    elif whole(vi, x["page"], loose=True) and all(t in known for t in toks(vi)):
        B.append(dict(x, confirmed="same letters in the machine reading; each word's marks confirmed elsewhere")); tier2 += 1
    else:
        near = difflib.get_close_matches(nfc(vi), lines_of.get(x["page"], []), n=1, cutoff=0.5)
        new = [t for t in toks(vi) if t not in known]
        missing.append(dict(page=x["page"], section=x["section"], kind=x["kind"], vi=vi, machine=near[0] if near else None,
                            letters_match=whole(vi, x["page"], loose=True), words_not_confirmed=new))
json.dump(B, open(out_b, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(missing, open(out_report, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"entries {len(A)} | same letters and marks {len(B) - tier2} | same letters, marks confirmed elsewhere {tier2} | not confirmed {len(missing)}")
print("words holding entries back:", collections.Counter(t for m in missing for t in m["words_not_confirmed"]).most_common(25))
