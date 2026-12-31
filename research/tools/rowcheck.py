"""Row-level check: does Whisper hear the textbook's syllables, in order, inside each drill row?
usage: rowcheck.py <tones manifest> <whisper dir>   (updates the manifest)"""
import sys, os, json, re, unicodedata, difflib, collections
sys.path.insert(0, os.path.dirname(__file__))
import tonelib as T
man_path, wdir, tapes = sys.argv[1:4]; A = {}
man = json.load(open(man_path, encoding="utf-8"))
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")
    s = re.sub(r"[^a-z]", "", s)
    s = re.sub(r"^(gi|d|y|z)", "y", s)          # d, gi, y are one sound in the South
    return s.replace("ph", "f").replace("x", "s").replace("y", "i") if s else s
rows = collections.OrderedDict()
for c in man["clips"]:
    if c["kind"] == "syllable": rows.setdefault(c["id"][:9], []).append(c)
W = {}
tot_ref = tot_heard = tot_ok = 0; report = []
for key, cs in rows.items():
    tape = cs[0]["tape"]
    if tape not in W: W[tape] = T.words_of(f"{wdir}/pron{tape}-words.json")[1]
    lo, hi = cs[0]["source_start"] - 0.7, cs[-1]["source_end"] + 0.5
    heard = [x["w"] for x in W[tape] if lo <= x["s"] and x["e"] <= hi and norm(x["w"])]
    ref = [norm(c["text"]) for c in cs]; got = [norm(h) for h in heard]
    if len(got) < len(ref) - 2:
        # Whisper skipped this row on the full tape: listen to the row on its own
        import mlx_whisper, numpy as np
        if tape not in A: A[tape] = T.load(f"{tapes}/pron{tape}-16k.wav")
        a, sr = A[tape]
        seg = np.concatenate([np.zeros(8000, np.float32), a[int((lo + 0.3) * sr):int(hi * sr)], np.zeros(8000, np.float32)])
        r = mlx_whisper.transcribe(seg, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="vi", condition_on_previous_text=False, verbose=False)
        alone = re.sub(r"[-.,…!?]", " ", r["text"]).split()
        if len([h for h in alone if norm(h)]) > len(got):
            heard = [h for h in alone if norm(h)]; got = [norm(h) for h in heard]
    sm = difflib.SequenceMatcher(None, ref, got, autojunk=False)
    ok = sum(b.size for b in sm.get_matching_blocks())
    tot_ref += len(ref); tot_heard += len(got); tot_ok += ok
    report.append(dict(row=cs[0]["drill"] + f", tone ({cs[0]['tone']})", textbook=" ".join(c["text"] for c in cs), whisper=" ".join(heard), in_order=ok, of=len(ref)))
    print(f"{key} tone {cs[0]['tone']}: {ok}/{len(ref)} in order | textbook: {' '.join(c['text'] for c in cs)} | whisper: {' '.join(heard)}")
print(f"\nrows: {len(rows)}; syllables {tot_ref}; whisper heard {tot_heard} words; {tot_ok} match the textbook in order ({100 * tot_ok / tot_ref:.0f}%)")
man["row_check"] = dict(syllables=tot_ref, whisper_words=tot_heard, matching_in_order=tot_ok, rows=report)
json.dump(man, open(man_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
