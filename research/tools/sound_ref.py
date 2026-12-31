"""What the FSI Guide to Pronunciation prints for the vowel and consonant drills (volume 1, pages xi-xvii and xxv-xxxii;
PDF pages 7-13 and 21-28), typed from the page images, and the textbook's own English hint for each letter.

Tape 1 (charts 2-10) pairs every vowel with the same seven consonants, all on the level tone.
Tape 4 (charts 12-25) gives one row of real words per new consonant, with tones.
"""
import unicodedata

nfc = lambda s: unicodedata.normalize("NFC", s)

# ---- tape 1: vowels. chart number -> (vowel, the seven syllables m ph x n l d h as printed) ----
VOWELS = {
    2: ("i", "mi phi xi ni ly di hi"),
    3: ("ê", "mê phê xê nê lê dê hê"),
    4: ("e", "me phe xe ne le de he"),
    5: ("a", "ma pha xa na la gia ha"),
    6: ("o", "mo pho xo no lo do ho"),
    7: ("ô", "mô phô xô nô lô dô hô"),
    8: ("u", "mu phu xu nu lu du hu"),
    9: ("ư", "mư phư xư nư lư dư hư"),
    10: ("ơ", "mơ phơ xơ nơ lơ giơ hơ"),
}
CONSONANTS_1 = ["m", "ph", "x", "n", "l", "d", "h"]
# the mimicry drill that repeats each syllable three times: 'B' for charts 2 and 8, 'C' for the others
MIMICRY = {k: ("B" if k in (2, 8) else "C") for k in VOWELS}
# chart 10's mimicry drill starts with the vowel alone
MIMICRY_LEAD = {10: "ơ"}

# "The symbol ... stands for a sound somewhat like ..." (charts 1-10 and 12-25), word for word
HINT = {
    "m": "'m' in 'man'", "ph": "'ph' in 'photo'", "x": "'s' in 'sun'", "n": "'n' in 'now'", "l": "'l' in 'line'",
    "d": "'y' in 'yet'", "gi": "'y' in 'yet'", "h": "'h' in 'hog'",
    "i": "'i' in 'machine'", "ê": "'e' in 'late'", "e": "'e' in 'keg'", "a": "'ah' in 'bah'", "o": "'aw' in 'saw'",
    "ô": "'o' in 'obey'", "u": "'u' in 'thru'", "ư": "'u' in 'sugar'", "ơ": "'u' in 'mug'",
    "b": "'b' in 'bat'", "v": "'v' in 'revue'", "t": "'t' in 'top'", "th": "'t' in 'top'", "đ": "'d' in 'do'",
    "ch": "'ch' in 'chop'", "tr": "'tr' in 'trot'", "nh": "'n' in 'menu'", "s": "'s' in 'sugar'", "r": "'r' in 'red'",
    "c": "'c' in 'cat'", "kh": "'ch' in German 'ach'", "g": "'g' in 'gun'", "ng": "'ng' in 'singer'",
}
# the footnotes that change how a hint should be read, shortened but not added to
HINT_NOTE = {
    "t": "Without the puff of breath that follows the English sound.",
    "th": "With a stronger puff of breath than in English.",
    "ch": "Without the puff of breath that follows the English sound.",
    "c": "Without the puff of breath that follows the English sound. Also written k.",
    "tr": "Said with the curled-back tip of the tongue touching the roof of the mouth. Not an English 'tr'.",
    "s": "But curl back the tip of the tongue.",
    "v": "Some Southern speakers say it like the 'y' in 'yet', the same as d.",
    "d": "Also written gi. This is the Southern sound.",
    "i": "Also written y.",
    "g": "Also written gh.",
    "ng": "Also written ngh.",
}

# ---- tape 4: consonants. chart number -> (consonant, familiarization row: first column, then second column) ----
# Tone marks on these pages are written in by hand; a syllable is used in a lesson only when the machine
# reading shows the same spelling and the measured pitch fits its tone (see sounds_cut.py).
CONSONANTS = {
    12: ("b", "ba bà bế bể bị bổ bộ bò bỏ bờ"),
    13: ("v", "va và về vô vỡ vợ"),
    14: ("t", "tà tế tệ tô tú tủ tò từ"),
    15: ("th", "tha thả thê thế thi thì thu thủ thơ thợ"),
    16: ("đ", "đã để đệ đi đồ đó đò"),
    17: ("ch", "cha chả chà chê chi chỉ chị cho chủ chớ chợ"),
    18: ("tr", "tra trả trà tre trễ tro trù trở"),
    19: ("nh", "nha nhà nhì nhẹ nho nhỏ nhớ nhờ như"),
    20: ("s", "sa sẽ sĩ so sọ số sờ sứ"),
    21: ("r", "ra rẻ rễ rõ rô"),
    22: ("c", "cá cà ký kỹ có cô cũ cơ cứ"),
    23: ("kh", "khá khi khí kho khó khổ khu"),
    24: ("g", "ga gả gà ghi ghé ghế gổ"),
    25: ("ng", "nga nghe nghi nghĩ ngổ ngó ngủ"),
}

MARK = {"\u0301": 2, "\u0309": 3, "\u0303": 3, "\u0300": 4, "\u0323": 5}


def tone_of(syllable):
    for ch in unicodedata.normalize("NFD", syllable):
        if ch in MARK:
            return MARK[ch]
    return 1


def loose(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")


def sound_class(s):
    """Letters that stand for one sound in the South, folded together, so a recogniser's spelling can be compared."""
    s = loose(s)
    for a, b in (("ngh", "ng"), ("gh", "g"), ("gi", "y"), ("ph", "f"), ("qu", "w"), ("k", "c"), ("x", "s"), ("d", "y"), ("v", "y"), ("z", "y"), ("j", "y")):
        s = s.replace(a, b)
    return s.replace("y", "i") if s in ("ly", "ky") else s


# =====================================================================================================================
# Tapes 6 and 7: final consonants, the short vowels and the vowel combinations (volume 1, pages xl-li; PDF pages 36-47).
# Typed from the page images, columns left to right. Each word is said once in drill A and once more in the mimicry drill.
# =====================================================================================================================

# chart -> (key of its hint, the label a lesson shows, familiarization words)
FINALS = {
    27: ("-m", "-m", "tim em kém tám giùm hôm tôm cơm"),
    28: ("-nh", "-nh", "kinh đình tính anh hạnh rãnh in xin chín đến bến"),
    29: ("-ng", "-ng", "hàng đang tháng kén ngàn còn đón ơn lớn sơn"),
    30: ("ă", "ă", "lắm năm măng thắng trắng đằng ăn lằn bắn cắn"),
    31: ("â", "â", "đấng cần bận hân vân ngấn lấn tân"),
    32: ("-p", "-p", "kịp bếp đẹp gặp ấp chạp đạp giúp lớp"),
    33: ("-ch", "-ch", "ếch ách cách mạch ít mệt chết tết"),
    34: ("-c", "-c", "các nhạc bác chực Đức mét mặt vặt tất trợt"),
    35: ("-ong", "-ong, -ông, -ung", "long xong chồng ông không hổng cũng đúng trung bốn lộn hôn khốn thun bún"),
    36: ("-oc", "-oc, -ôc, -uc", "tốt lột một mốt phút chút đọc học chúc"),
}
# group -> (label, familiarization words). Group 4 has a second drill, A2, read by two speakers.
DIPHTHONGS = {
    1: ("vowel + i or y", "hai bài cái tại phải ngày ấy thấy đây thôi tôi nói coi giỏi mới tới vui túi tuổi cuối rưỡi người"),
    2: ("ia, ua, ưa", "kia tia nghĩa thia lia mua lúa rủa bùa lụa mưa lứa nữa lửa lựa uống muốn cuốn xuống cuộc buộc ương thường đường trường được lượt biết Việt chiếc việc miệng"),
    3: ("vowel + o or u", "nhiêu thiếu hiểu nhiều liệu theo méo hẻo mèo mẹo kêu nếu dểu lều rệu lau báo bảo chào đạo lâu sấu mẫu chầu đậu hưu cứu cừu cựu rượu"),
    4: ("u or o before the vowel", "truy súy lụy huy nguy huỳnh xoe nhoe khỏe Huế tòa hòa hoàn toàn thoáng oánh soát thuật ngoài khuya nguyên chuyện tuyết"),
}
QU = "qua quẹo quấy quay"
# Words whose handwritten marks I could not read with certainty on the page. For these the machine reading of the page
# does not count as a second reading: speech recognition has to hear the printed word.
UNSURE = {"măng", "trắng", "bác", "mặt", "vặt", "chực", "hổng", "khốn", "mới", "rưỡi", "rủa", "lửa", "dểu", "sấu"}

# "stand(s) for a sound somewhat like ...", word for word (chart 33 says "approximately like")
END_HINT = {
    "-m": "'m' in 'jam'",
    "-nh": "'n' in 'ten'",
    "-ng": "'ng' in 'song'",
    "ă": "'ah' in 'bah', shortened, or 'a' in 'sofa'",
    "â": "'a' in 'sofa'",
    "-p": "'p' in 'stop'",
    "-ch": "'t' in 'hat'",
    "-c": "'k' in 'take'",
    "-ong": "'ng' in 'song' and 'm' in 'sum' pronounced simultaneously",
    "-oc": "'k' in 'take' and 'p' in 'stop' pronounced simultaneously",
}
# the chart's own conditions and footnotes, shortened but not added to
END_NOTE = {
    "-m": "The vowel before it is short, and the lips stay closed.",
    "-nh": "A final -n sounds the same after i or ê.",
    "-ng": "A final -n sounds the same after most vowels: not after i or ê, and not after ô or u.",
    "ă": "A short vowel. It is never the last letter of a syllable.",
    "â": "A short vowel, here before -n or -ng. It is never the last letter of a syllable. Before -m and -p, â and ă sound the same.",
    "-p": "The lips close and do not open again.",
    "-ch": "A final -t sounds the same after i or ê.",
    "-c": "A final -t sounds the same after most vowels: not after i or ê, and not after ô or u.",
    "-ong": "After o, ô or u the lips close at the end. A final -n sounds the same after ô or u. Ông is said as if spelled ong.",
    "-oc": "After o, ô or u the lips close at the end. A final -t sounds the same after ô or u.",
}
# the textbook's description of each group of combinations (pages xlvii-li), shortened but not added to
GROUP_TEXT = {
    1: "A vowel followed by i or y: start on the first vowel and glide to the sound of i. Uôi is said like ui, and ươi like ưi.",
    2: "Ia, ua and ưa, and inside a word iê, uô and ươ: start on the first vowel and glide to a neutral sound, about the a of sofa.",
    3: "A vowel followed by o or u: start on the first vowel and glide to the sound of u in flu. Iêu is said as if spelled iu, and ươu like ưu.",
    4: "U or o before another vowel is a quick w-like glide, said with rounded lips: oa, oe, uy, uê. Careful: in lua the main vowel is u, in loa it is a; in tui it is u, in tuy it is y.",
}

_ONSETS = ("ngh", "ng", "nh", "gh", "gi", "kh", "ph", "th", "tr", "ch", "qu", "b", "c", "d", "đ", "g", "h", "k", "l", "m", "n", "p", "r", "s", "t", "v", "x")


def parts(word):
    """(onset, vowel letters, final consonant) of a written syllable, tone mark removed."""
    w = unicodedata.normalize("NFD", word.lower())
    w = nfc("".join(c for c in w if c not in MARK))
    on = next((o for o in _ONSETS if w.startswith(o)), "")
    if on == "gi" and len(w) > 2 and w[2] not in "aăâeêoôơuư":      # gì, giêng: the i is the vowel
        on = "d" if w in ("gi",) else "gi"
    rest = w[len(on):]
    if on == "gi" and not rest: on, rest = "d", "i"
    fin = next((f for f in ("ng", "nh", "ch", "m", "n", "p", "t", "c") if rest.endswith(f)), "")
    return on, rest[:len(rest) - len(fin)] if fin else rest, fin


def southern_key(word):
    """Spellings that the textbook says sound alike in the South get the same key. Used only to keep two answer
    options from sounding the same; it is deliberately generous in what it folds together."""
    on, v, f = parts(word)
    on = {"gi": "y", "d": "y", "v": "y", "x": "s", "k": "c", "q": "c", "gh": "g", "ngh": "ng", "tr": "ch", "qu": "w"}.get(on, on)
    front = v in ("i", "ê", "y")
    lips = v[-1:] in ("o", "ô", "u") and v not in ("uô",)
    if f in ("n", "ng", "nh"): f = "N1" if (f == "nh" or (f == "n" and front)) else "N3" if (lips and (f == "ng" or v[-1:] in ("ô", "u"))) else "N2"
    if f in ("t", "c", "ch"): f = "T1" if (f == "ch" or (f == "t" and front)) else "T3" if (lips and (f == "c" or v[-1:] in ("ô", "u"))) else "T2"
    v = {"ay": "ây", "uôi": "ui", "ươi": "ưi", "iêu": "iu", "ươu": "ưu", "yê": "iê", "y": "i"}.get(v, v)
    if f in ("m", "p"): v = {"â": "ă", "iê": "i"}.get(v, v)
    if f == "N3" and v == "ô": v = "o"
    tone = tone_of(word)
    return (on, v, f, tone)
