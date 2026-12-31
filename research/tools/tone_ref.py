"""Tone drills as printed in the FSI Vietnamese Basic Course, Guide to Pronunciation (pp. xvii-xxxviii).
Tone numbers are the textbook's: 1 level, 2 high-rising, 3 mid-rising, 4 low-falling, 5 low-rising."""

TONES = {
    1: dict(fsi="Level", mark="none", vn="ngang",
            desc="Middle pitch and level contour."),
    2: dict(fsi="High-Rising", mark="acute (á)", vn="sắc",
            desc="Starts slightly higher than tone 1 and rises sharply."),
    3: dict(fsi="Mid-Rising", mark="hook or tilde (ả, ã)", vn="hỏi and ngã (one tone in the South)",
            desc="Starts lower than tone 1, falls slightly, then rises above tone 1 but not as high as tone 2."),
    4: dict(fsi="Low-Falling", mark="grave (à)", vn="huyền",
            desc="Starts lower than tone 1, falls to a lower pitch and levels off."),
    5: dict(fsi="Low-Rising", mark="dot below (ạ)", vn="nặng",
            desc="Starts where tone 4 ends, falls, then rises abruptly, with tightness in the throat."),
}

# Familiarization drills: the two printed rows of each tone pair.
FAMILIARIZATION = {
    (1, 2): ("phô xe mơ gia hư dê lo phi phu", "phố xé mớ giá xứ dế ló phí phú"),
    (1, 3): ("mơ xa gio lư nô phu phi le dê", "mở xã giỏ lử nổ phủ phỉ lẻ dễ ở"),
    (2, 3): ("mí phú giá xé nó há mớ hế lố", "mỹ phủ dã lử hả xẻ mở hễ lỗ"),
    (1, 4): ("la hô nê mu phi phơ di lư lo", "là hồ nề mù phì phờ gì lừ lò"),
    (2, 4): ("mớ giá ló hố phú xé phế xí", "mờ già lò hồ phù lè lề xì"),
    (3, 4): ("mỹ lễ hả mở lử xã phổ hổ dễ", "mì lề hà mờ lừ xà phò hò lè"),
    (1, 5): ("gia lô xa mơ lê me no nô dư", "dạ lộ xạ mợ lệ mẹ nọ nộ dự"),
    (2, 5): ("mí phú giá mé nó lố dế xứ mớ", "mị phụ dạ mẹ nọ lộ lệ dự mợ"),
    (3, 5): ("mở lã hễ phủ nỗ mỹ lử lõ lẻ", "mợ lạ hệ phụ nộ mị dự lọ hẹ"),
    (4, 5): ("hồ xà hè phù dừ lè lò mờ phì", "hộ xạ hệ phụ dự lẹ lọ mợ phị"),
}

# Two-tone sequence drills: real two-word phrases, keyed by the tone of each word.
SEQUENCES = {
    (1, 1): ["cô đi", "đi thi", "đi ra", "đi Nga", "đi vô", "phi cơ"],
    (1, 2): ["vô đó", "cô Phú", "khi đó", "ba bé", "thơ ký", "ba má", "thơ đó"],
    (2, 1): ["số ba", "má ra", "nó đi"],
    (2, 2): ["ghế đó", "ghé đó", "lá đó", "có đó"],
    (1, 3): ["đi ngủ", "che chở", "tô bể"],
    (3, 1): ["trả cho", "sẽ đi", "sử gia", "rể tre"],
    (2, 3): ["khá dở", "nó dở"],
    (3, 2): ["chỉ đó", "đỏ ké"],
    (3, 3): ["bỏ dở", "lở dở"],
    (1, 4): ["ba giờ", "xe đò", "đi về"],
    (4, 1): ["bà Ba", "tà ma", "cà phê", "nhà ga", "bà Nga"],
    (2, 4): ["tế đò", "có mà"],
    (4, 2): ["nhà đó", "tờ đó", "bà đó"],
    (3, 4): ["chả giò", "ở nhà"],
    (4, 3): ["đồ rẻ", "gà rẻ"],
    (4, 4): ["thì giờ", "chà là", "về nhà"],
    (1, 5): ["đi chợ", "cha mẹ", "ba chị"],
    (5, 1): ["dạ đi", "dạ xa", "bị hư", "bị đi"],
    (2, 5): ["nó lẹ", "ghé chợ"],
    (5, 2): ["dạ nhớ", "dạ có", "dạ ghé", "dạ khó", "dạ thế"],
    (3, 5): ["thổ mộ", "chỗ lạ", "nhổ mạ"],
    (5, 3): ["bị bể", "hạ sĩ"],
    (4, 5): ["bà chị", "nhà họ"],
    (5, 4): ["trị vì", "bị dè"],
    (5, 5): ["sự vụ", "tự sự"],
}

# Entries the scan does not let me read with confidence.
UNCLEAR = {
    "ghế đó": "the scan prints two near-identical entries here (ghế đó / ghé đó); which is which is unclear",
    "ghé đó": "the scan prints two near-identical entries here (ghế đó / ghé đó); which is which is unclear",
    "rể tre": "second word hard to read in the scan",
    "sử gia": "tone mark hard to read in the scan (sử or sữ)",
}

import unicodedata
_TONE_OF = {"\u0301": 2, "\u0309": 3, "\u0303": 3, "\u0300": 4, "\u0323": 5}
def tone_of(syllable):
    """Textbook tone number from the spelling."""
    for ch in unicodedata.normalize("NFD", syllable):
        if ch in _TONE_OF: return _TONE_OF[ch]
    return 1
def strip_tone(syllable):
    s = "".join(ch for ch in unicodedata.normalize("NFD", syllable.lower()) if ch not in _TONE_OF)
    return unicodedata.normalize("NFC", s)

if __name__ == "__main__":
    for k, (a, b) in FAMILIARIZATION.items():
        ta = [tone_of(s) for s in a.split()]; tb = [tone_of(s) for s in b.split()]
        assert set(ta) == {k[0]} and set(tb) == {k[1]}, (k, ta, tb)
    for k, ph in SEQUENCES.items():
        for p in ph:
            assert tuple(tone_of(s) for s in p.split()) == k, (k, p)
    print("reference ok:", sum(len(a.split()) + len(b.split()) for a, b in FAMILIARIZATION.values()), "single syllables,",
          sum(len(v) for v in SEQUENCES.values()), "two-word phrases")
