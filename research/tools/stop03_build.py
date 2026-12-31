"""Build the six lessons of stop 3 (Bình Thuận, "Numbers and money") from the cut FSI clips.

Phrases, meanings and audio come from FSI lessons 7 and 8 (research/fsi-lesson07, fsi-lesson08), with a few phrases
already met in stops 1 and 2. See lessonkit.py: nothing Vietnamese is typed here except as a key to look a clip up.

Usage: python3 -I stop03_build.py <research dir> <output dir> <stop 1 dir> <stop 2 dir>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessonkit as K
from lessonkit import ALL, meet, choose_en, choose_vi, build, reply, ask, note, tone, different, same

R, OUT, EARLIER = sys.argv[1], sys.argv[2], sys.argv[3:]
K.init(R, ["fsi-lesson08", "fsi-lesson07", "fsi-lesson02", "fsi-lesson03", "fsi-lesson01", "fsi-lesson04", "fsi-lesson14"], EARLIER)

FSI7 = "FSI Vietnamese Basic Course, lesson 7, grammar notes"
FSI8 = "FSI Vietnamese Basic Course, lesson 8, grammar notes"

LESSONS = [
    {"id": "one-to-ten", "title": "One to ten", "goal": "Count from one to ten, and on to twelve, twenty and twenty-four.", "steps": [
        different(1, 3), tone(2, ALL, 1, 2), tone(4, ALL, 1, 4),
        meet("một"), meet("hai"), meet("ba"),
        choose_en("hai", ["một", "ba"]),
        meet("bốn"), meet("năm"),
        choose_vi("bốn", ["ba", "năm"]),
        meet("Tôi có hai cái.", "Có is have. Cái is a counting word for things: two of them."),
        meet("Tôi có sáu cái.", "Sáu is six."),
        meet("bảy"), meet("tám"), meet("mười"),
        choose_en("tám", ["bảy", "mười"]),
        ask("Tôi có năm cái.", "How many does the speaker have?", "5", ["4", "7"]),
        meet("Tôi có mười hai cái.", "Ten two: twelve."),
        meet("hai mươi bốn", "Two tens four: twenty-four. Ten on its own is mười; after another number it is mươi, with a level tone."),
        build("Tôi có mười cái.", ["ba", "hai"]),
        ask("Tôi có hai mươi bốn cái.", "How many does the speaker have?", "24", ["12", "14"]),
        meet("Tôi có hai chục cái.", "Chục is a ten. Hai chục is another way to say twenty."),
    ]},
    {"id": "want-to-buy", "title": "I want to buy…", "goal": "Say what you want to buy and how many, using the counting words.", "steps": [
        different(3, 5), tone(5, ALL, 3, 5), tone(3, ALL, 3, 5),
        meet("Ông muốn mua gì?", "Muốn is want. Mua is buy."),
        meet("Tôi muốn mua một cuốn tự-điển.", "Tự điển is dictionary. Between the number and the thing goes a counting word: cuốn for books."),
        meet("Tôi muốn mua một cái đồng-hồ.", "Đồng hồ is watch. Cái counts things with no class of their own."),
        meet("Tôi muốn mua một cây viết.", "Viết is pen. Cây counts long thin things: pens, umbrellas."),
        choose_en("Tôi muốn mua một cái đồng-hồ.", ["Tôi muốn mua một cây viết.", "Tôi muốn mua một cuốn tự-điển."]),
        meet("Tôi muốn mua một cái áo mưa.", "Áo mưa is raincoat."),
        reply("Ông muốn mua gì?", "Tôi muốn mua một cây viết.", ["Tôi có hai cái.", "Tôi tên Hải."]),
        meet("Ông muốn mua một cuốn sách, phải không?", "Sách is book."),
        meet("Dạ không. Tôi muốn mua hai cái.", "When it is clear what you mean, the counting word stands alone: two of them."),
        meet("Tôi muốn mua năm cuốn."),
        choose_vi("Tôi muốn mua sáu cây.", ["Tôi muốn mua năm cuốn.", "Tôi muốn mua mười cây."]),
        ask("Tôi muốn mua mười cây.", "How many does the speaker want?", "10", ["4", "2"]),
        meet("Ông muốn mua một tờ báo, phải không?", "Báo is newspaper. Tờ counts sheets of paper."),
        build("Tôi muốn mua một cây viết.", ["cuốn", "hai"]),
        choose_en("Tôi muốn mua bốn tờ.", ["Tôi muốn mua sáu cây.", "Tôi muốn mua hai cái."]),
        note("Five counting words", "Cuốn counts bound volumes such as books. Chiếc counts vehicles. Cây counts plants, pens and umbrellas. Tờ counts sheets of paper. Cái counts things that belong to no other class, such as watches and raincoats.", FSI7),
    ]},
    {"id": "how-much", "title": "How much is it?", "goal": "Ask a price and understand answers in tens and hundreds.", "steps": [
        different(2, 3), tone(3, ALL, 2, 3), tone(1, ALL, 1, 3),
        meet("Cuốn nầy giá bao nhiêu?", "Giá is cost. Bao nhiêu is how much. Cuốn nầy: this one, of books."),
        meet("Tờ báo nầy giá hai đồng.", "Đồng is the unit of money."),
        meet("Tờ nầy giá hai chục đồng.", "Two tens: twenty."),
        meet("Tờ nầy giá hai mươi đồng.", "Hai mươi and hai chục both mean twenty."),
        ask("Cái nầy giá bốn chục đồng.", "What is the price?", "40", ["14", "400"]),
        meet("Cây nầy giá bảy chục đồng."),
        ask("Cây nầy giá sáu chục đồng.", "What is the price?", "60", ["70", "16"]),
        meet("Cây viết nầy giá hai trăm đồng.", "Trăm is hundred."),
        meet("Cái nầy giá bao nhiêu?"),
        meet("Dạ sáu trăm năm chục đồng.", "Six hundreds, five tens: 650."),
        ask("Cái đó giá tám trăm năm chục đồng.", "What is the price?", "850", ["805", "580"]),
        reply("Cuốn nầy giá bao nhiêu?", "Dạ sáu trăm năm chục đồng.", ["Tôi muốn mua năm cuốn.", "Dạ không. Tôi muốn mua hai cái."]),
        meet("Còn cuốn đó giá bao nhiêu?", "Còn: and. Đó: that."),
        build("Cái nầy giá bao nhiêu?", ["đó", "mua"]),
        choose_en("Tờ nầy giá ba chục đồng.", ["Cây nầy giá bảy chục đồng.", "Cây viết nầy giá hai trăm đồng."]),
        ask("Xin lỗi cô. Cái nầy giá bao nhiêu? Dạ hai trăm mười đồng.", "What is the price?", "210", ["200", "120"]),
        note("Đồng and piasters", "The textbook translates đồng as piaster, the English name used for South Vietnam's money in 1967. Prices in these lessons are 1967 prices.", "FSI Vietnamese Basic Course, lesson 7, notes on the basic dialogue"),
    ]},
    {"id": "adding-up-cheaper", "title": "Adding up, and cheaper", "goal": "Add two prices up, say a price is too high, and ask for something cheaper.", "steps": [
        different(1, 4), tone(1, ALL, 1, 5), tone(2, ALL, 2, 4),
        meet("Cái nầy hai trăm. Cái đó một trăm.", "Cái nầy: this one. Cái đó: that one. In quick speech giá is left out."),
        meet("Tất cả ba trăm.", "Tất cả: all together."),
        ask("Cái nầy sáu trăm. Cái đó ba trăm.", "What do the two cost together?", "900", ["630", "600"]),
        meet("Tất cả chín trăm.", "Chín is nine."),
        ask("Cái nầy bốn chục. Cái đó ba chục.", "What do the two cost together?", "70", ["43", "34"]),
        meet("Sao mắc vậy?", "Mắc is expensive, from stop 2. Sao … vậy: how come it is so …?"),
        meet("Ông có cuốn nào rẻ hơn không?", "Hơn is more: rẻ hơn, cheaper. Cuốn nào: any one, of books."),
        meet("Tờ đó rẻ hơn."),
        meet("Cái đó tốt hơn.", "Tốt is good."),
        choose_en("Tờ đó rẻ hơn.", ["Cái đó tốt hơn.", "Chiếc đó cũ hơn."]),
        meet("Chiếc xe hơi đó mắc hơn chiếc nầy.", "Xe hơi is car; chiếc counts vehicles. Hơn followed by a thing: than."),
        ask("Bà có cuốn nào rẻ hơn không? Dạ có. Cuốn nầy rẻ hơn.", "Is there a cheaper one?", "Yes", ["No", "The answer is a price"]),
        meet("Vậy thì ông có cái nào rẻ hơn không?", "Vậy thì: in that case."),
        meet("Dạ tại cây đó tốt hơn.", "Tại: because."),
        build("Ông có cuốn nào rẻ hơn không?", ["mắc", "giá"]),
        meet("Vậy thì tôi mua cái nầy."),
        choose_vi("Vậy thì tôi mua cái nầy.", ["Vậy thì ông có cái nào rẻ hơn không?", "Tôi muốn mua hai cái."]),
        ask("Dạ sáu trăm năm chục đồng. Sao mắc vậy? Ông có cuốn nào rẻ hơn không?", "What does the customer think of the price?", "Too high", ["Very cheap", "About right"]),
    ]},
    {"id": "half-and-thousands", "title": "Halves and thousands", "goal": "Understand prices with a half, thousands, and the short forms people use.", "steps": [
        different(4, 5), tone(4, ALL, 4, 5), tone(5, ALL, 4, 5),
        meet("Tờ nầy giá một trăm năm mươi đồng."),
        meet("Tờ nầy giá một trăm rưỡi.", "Rưỡi is and a half. A hundred and a half: 150."),
        ask("Cuốn nầy giá bao nhiêu? Dạ ba trăm rưỡi.", "What is the price?", "350", ["300", "305"]),
        meet("Cái nầy ba ngàn.", "Ngàn is thousand."),
        meet("Dạ cái nầy tám ngàn."),
        meet("Dạ cái đó bảy ngàn rưỡi.", "Seven thousand and a half: 7500."),
        ask("Chiếc đó giá một ngàn năm trăm đồng.", "What is the price?", "1500", ["1050", "5100"]),
        ask("Tất cả ba ngàn bốn trăm.", "What is the total?", "3400", ["3004", "340"]),
        meet("Cái nầy giá hai trăm sáu mươi đồng, phải không?"),
        meet("Cái nầy giá hai trăm sáu, phải không?", "The short form: a bare number straight after trăm counts tens, so this is 260, not 206."),
        ask("Tôi có sáu trăm chín.", "How much does the speaker have?", "690", ["609", "960"]),
        meet("Ông Hải muốn mượn bốn ngàn tám trăm đồng.", "Mượn is borrow."),
        meet("Ông Hải muốn mượn bốn ngàn tám.", "After ngàn, a bare number counts hundreds: 4800."),
        ask("một ngàn hai", "Which number is it?", "1200", ["1002", "2100"]),
        choose_vi("Dạ cái đó bảy ngàn rưỡi.", ["Dạ cái nầy tám ngàn.", "Tờ nầy giá một trăm rưỡi."]),
        ask("Tất cả ba trăm rưỡi. Vậy thì rẻ lắm.", "What is the total?", "350", ["305", "3500"]),
        note("Short prices", "With money, the word đồng is usually dropped, and a bare number after trăm or ngàn counts the next unit down: hai trăm sáu is 260 and hai ngàn sáu is 2600. A real zero is said with a separate word, which these lessons do not practise.", FSI8),
    ]},
    {"id": "at-the-shop", "title": "At the shop", "goal": "Follow a whole purchase: ask to look, agree a price, and find out where to pay.", "steps": [
        different(2, 5), tone(3, ALL, 3, 4), tone(5, ALL, 1, 5),
        meet("Chào ông. Ông muốn mua gì?", "Word for word: what do you want to buy?"),
        meet("Dạ ở đây. Xin ông cứ coi.", "Coi is look. Xin ông cứ coi: please go ahead and look."),
        meet("Ông cho tôi coi.", "Cho is give, or let. Cho tôi coi: let me look."),
        meet("Dạ đây.", "Here you are."),
        reply("Ông cho tôi coi.", "Dạ đây.", ["Dạ không.", "Tất cả ba trăm."]),
        meet("Thôi được. Tôi mua cuốn nầy.", "Thôi được: well, all right."),
        meet("Thôi được. Ông bán cho tôi tám cái đi!", "Bán is sell. Bán cho tôi: sell to me. Đi at the end turns it into a friendly request."),
        meet("Cả hai cuốn bao nhiêu?", "Cả hai: both."),
        meet("Dạ tất cả một ngàn hai."),
        ask("Cả hai cuốn bao nhiêu? Dạ tất cả một ngàn hai.", "How much for both?", "1200", ["1002", "200"]),
        meet("Ông còn mua gì nữa không?", "Còn … nữa: still … more. Anything else?"),
        meet("Dạ không. Tôi trả tiền ở đâu?", "Trả tiền is pay."),
        meet("Dạ ở đằng kia.", "Over there."),
        reply("Ông còn mua gì nữa không?", "Dạ không. Tôi trả tiền ở đâu?", ["Dạ sáu trăm năm chục đồng.", "Tôi có hai cái."]),
        build("Tôi trả tiền ở đâu?", ["mua", "giá"]),
        reply("Tôi trả tiền ở đâu?", "Dạ ở đằng kia.", ["Dạ tất cả một ngàn hai.", "Dạ không."]),
        reply("Chào ông. Ông muốn mua gì?", "Tôi muốn mua một cuốn tự-điển.", ["Dạ ở đằng kia.", "Dạ tất cả một ngàn hai."]),
        ask("Ông còn mua gì nữa không? Dạ không. Tôi trả tiền ở đâu?", "What does the customer want to know?", "Where to pay", ["The price", "What else there is"]),
    ]},
    # Lesson 7 was added on 2026-12-29 from FSI lesson 4, so that every number from one to twelve is heard clearly:
    # the one-word clips of some numbers were too short to be confirmed by speech recognition.
    {"id": "every-number", "title": "Every number, on the clock", "goal": "Hear each number from one to twelve clearly, including six and nine, in one fixed sentence.", "steps": [
        meet("Bây giờ mấy giờ rồi?", "Bây giờ: now. Mấy giờ: what hour. Rồi: already. This sentence comes back at the next stop."),
        meet("Bây giờ một giờ rồi.", "Một giờ: one o'clock. Only the number changes in the sentences that follow."),
        meet("Bây giờ hai giờ rồi."),
        meet("Bây giờ ba giờ rồi."),
        choose_en("Bây giờ hai giờ rồi.", ["Bây giờ một giờ rồi.", "Bây giờ ba giờ rồi."]),
        meet("Bây giờ bốn giờ rồi."),
        meet("Bây giờ năm giờ rồi."),
        meet("Bây giờ sáu giờ rồi.", "Sáu: six."),
        ask("Bây giờ năm giờ rồi.", "What time is it?", "5 o'clock", ["4 o'clock", "6 o'clock"]),
        meet("Bây giờ bảy giờ rồi."),
        meet("Bây giờ tám giờ rồi."),
        meet("Bây giờ chín giờ rồi.", "Chín: nine."),
        meet("Bây giờ mười giờ rồi."),
        choose_vi("Bây giờ chín giờ rồi.", ["Bây giờ sáu giờ rồi.", "Bây giờ tám giờ rồi."]),
        ask("Bây giờ bảy giờ rồi.", "What time is it?", "7 o'clock", ["4 o'clock", "8 o'clock"]),
        meet("Bây giờ mười một giờ rồi.", "Ten one: eleven."),
        meet("Bây giờ mười hai giờ rồi.", "Ten two: twelve."),
        reply("Bây giờ mấy giờ rồi?", "Bây giờ sáu giờ rồi.", ["Tôi có sáu cái.", "Tất cả chín trăm."]),
        ask("Bây giờ mười giờ rồi.", "What time is it?", "10 o'clock", ["4 o'clock", "12 o'clock"]),
        build("Bây giờ chín giờ rồi.", ["sáu", "mười"]),
        ask("Bây giờ sáu giờ rồi.", "What time is it?", "6 o'clock", ["9 o'clock", "7 o'clock"]),
        ask("Bây giờ mười một giờ rồi.", "What time is it?", "11 o'clock", ["1 o'clock", "10 o'clock"]),
        build("Bây giờ mười hai giờ rồi.", ["một", "ba"]),
    ]},
    # Lesson 8 was added on 2026-12-29 from FSI lesson 14 (volume 2): ages, which need the numbers of this stop.
    {"id": "how-old", "title": "How old?", "goal": "Ask a child's age and an adult's, and understand the answer.", "steps": [
        meet("mấy tuổi", "Tuổi: years of age. Mấy: how many, when you expect a small number."),
        meet("Em mấy tuổi rồi?", "Em: you, said to a child."),
        meet("Dạ bốn tuổi."),
        meet("Dạ hai tuổi."),
        choose_en("Dạ bốn tuổi.", ["Dạ hai tuổi.", "mấy tuổi"]),
        reply("Em mấy tuổi rồi?", "Dạ bốn tuổi.", ["Tôi có hai cái.", "Tất cả chín trăm."]),
        meet("Con gái ông ấy mấy tuổi?", "Con: child. Con gái: daughter. Ông ấy: he, his."),
        meet("Đứa con trai thì sáu tuổi.", "Con trai: son. Đứa is the counting word for children. Thì: as for."),
        ask("Đứa con trai thì sáu tuổi.", "How old is the son?", "6", ["9", "4"]),
        meet("Dạ xin lỗi, ông bao nhiêu tuổi?", "Xin lỗi: excuse me. For an adult the question uses bao nhiêu, how much, the word you used for prices."),
        meet("Dạ tôi bốn mươi hai tuổi."),
        ask("Dạ tôi bốn mươi hai tuổi.", "How old is the speaker?", "42", ["24", "40"]),
        reply("Dạ xin lỗi, ông bao nhiêu tuổi?", "Dạ tôi bốn mươi hai tuổi.", ["Dạ bốn tuổi.", "Tôi có hai cái."]),
        meet("Mẹ ông ấy bây giờ bao nhiêu tuổi?"),
        meet("Mẹ ông ấy bây giờ bảy mươi ba tuổi."),
        ask("Mẹ ông ấy bây giờ bảy mươi ba tuổi.", "How old is his mother?", "73", ["37", "70"]),
        meet("Dạ nó năm nay mười sáu tuổi rồi.", "Nó: he or she, of a child. Năm nay: this year."),
        ask("Dạ nó năm nay mười sáu tuổi rồi.", "How old is the child?", "16", ["6", "60"]),
        meet("Anh Đoàn nhỏ hơn anh Châu bốn tuổi.", "Nhỏ hơn: smaller than, so younger than."),
        ask("Anh Đoàn nhỏ hơn anh Châu bốn tuổi.", "Who is the younger one?", "Đoàn", ["Châu", "They are the same age"]),
        build("Dạ tôi bốn mươi hai tuổi.", ["ba", "sáu"]),
        choose_vi("Dạ xin lỗi, ông bao nhiêu tuổi?", ["Em mấy tuổi rồi?", "Con gái ông ấy mấy tuổi?"]),
        build("Em mấy tuổi rồi?", ["bao", "nhiêu"]),
    ]},
]

# The checkpoint is a review lesson made from the lessons above; see checkpointkit.py.
from checkpointkit import checkpoint
LESSONS.append(checkpoint(LESSONS, 3))

K.write(OUT, {
    "stop": 3, "station": "Bình Thuận", "title": "Numbers and money", "built": "2026-12-29",
    "credits": [
        "Audio and phrases: FSI Vietnamese Basic Course, volume 1, lessons 1 to 4, 7 and 8, volume 2, lesson 14, and pronunciation tapes (1967, US public domain). Southern Vietnamese.",
    ],
}, LESSONS)
