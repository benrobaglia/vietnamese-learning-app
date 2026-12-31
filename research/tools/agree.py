import json,sys,re,unicodedata
nfc=lambda s:unicodedata.normalize("NFC",s)
key=lambda s:" ".join(re.sub(r"[^\w\s]"," ",nfc(s).lower().replace("-"," ")).split())
A,B=[{key(x["vi"]) for x in json.load(open(p,encoding="utf-8")) if x["kind"]!="cue"} for p in sys.argv[1:3]]
print("distinct A",len(A),"B",len(B),"both",len(A&B),"either",len(A|B)); print("A only",sorted(A-B)); print("B only",sorted(B-A))
