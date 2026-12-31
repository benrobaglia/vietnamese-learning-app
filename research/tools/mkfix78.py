"""Write the rulings file for a lesson: rulings typed on the command line, plus English for short-form drill
responses that the book leaves untranslated (the tutor line of the same item says the same amount in full).
usage: mkfix78.py <reading json> <out json> <base rulings as json> <section>=<text to delete from the tutor's English> ..."""
import json, sys
reading, out, base = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
rows = json.load(open(reading, encoding="utf-8"))
use = base.get("use", {}); en = dict(base.get("en", {})); n = 0
for spec in sys.argv[4:]:
    sec, cut = spec.split("=", 1)
    s = [x for x in rows if x["section"] == sec and x["kind"] == "sentence"]
    assert len(s) % 2 == 0, sec
    for tutor, student in zip(s[0::2], s[1::2]):
        assert tutor["pair"] == student["pair"], (sec, tutor["vi"])
        if student["en"] is None and tutor["en"]:
            en[use.get(student["vi"], student["vi"])] = tutor["en"].replace(cut, "") if cut else tutor["en"]; n += 1
base["en"] = dict(en, **base.get("en_extra", {}))
json.dump(base, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("English taken from the tutor line of the same drill item:", n)
