"""Build the eight lessons of stop 5 (Nha Trang, "Going out to eat") from the cut FSI clips.

Phrases, meanings and audio come from FSI lesson 6 (research/fsi-lesson06), with a few phrases already met in
stops 1 to 4. See lessonkit.py: nothing Vietnamese is typed here except as a key to look a clip up.

Tone clips: the pool of tone syllables is small, so a stop may reuse them, except those of the two stops before it
(the last two folders given).

Usage: python3 -I stop05_build.py <research dir> <output dir> <stop 1 dir> <stop 2 dir> <stop 3 dir> <stop 4 dir>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lessonkit as K
from lessonkit import ALL, meet, choose_en, choose_vi, build, reply, ask, note, tone, different, same

R, OUT, EARLIER = sys.argv[1], sys.argv[2], sys.argv[3:]
K.init(R, ["fsi-lesson06", "fsi-lesson04", "fsi-lesson05", "fsi-lesson08", "fsi-lesson07", "fsi-lesson02", "fsi-lesson03", "fsi-lesson01", "fsi-lesson12"], EARLIER[-2:])

FSI6 = "FSI Vietnamese Basic Course, lesson 6, grammar notes"
FSI6D = "FSI Vietnamese Basic Course, lesson 6, notes on the basic dialogue"
HOW = "How is he going?"
FSI12 = "FSI Vietnamese Basic Course, lesson 12, drills"

LESSONS = [
    {"id": "hungry", "title": "I'm hungry", "goal": "Say you are hungry and ask someone to come and eat with you.", "steps": [
        different(1, 2), tone(1, ALL, 1, 2), tone(4, ALL, 1, 4),
        meet("Tôi đói bụng rồi.", "Đói bụng: hungry. Rồi: already."),
        meet("Tôi muốn ăn.", "Muốn before a verb: want to. Ăn: eat."),
        meet("Tôi muốn đi ăn.", "Đi before another verb: go and …"),
        choose_en("Tôi muốn đi.", ["Tôi muốn ăn.", "Tôi muốn đi ăn."]),
        meet("Ông muốn đi ăn với tôi không?", "Với tôi: with me."),
        meet("Muốn chớ!", "Chớ after the verb: of course. The verb of the question is repeated."),
        reply("Ông muốn đi ăn với tôi không?", "Muốn chớ!", ["Tôi không có đồng-hồ.", "Bây giờ hai giờ rồi."]),
        meet("Ông muốn đi mua với tôi không?"),
        choose_en("Ông muốn đi học với tôi không?", ["Ông muốn đi mua với tôi không?", "Ông muốn đi ăn với tôi không?"]),
        meet("Chừng nào chúng ta đi ăn?", "Chúng ta: we, you and I."),
        meet("Tôi muốn đợi ông ấy."),
        meet("Tôi muốn trở lại Việt-Nam."),
        ask("Tôi muốn mua.", "What does the speaker want?", "To buy it", ["To go and eat", "To wait for him"]),
        build("Tôi muốn đi ăn.", ["đợi", "mua"]),
        ask("Ông muốn đi ăn với tôi không? Muốn chớ!", "Does the second speaker want to come?", "Yes, of course", ["No", "Not yet"]),
    ]},
    {"id": "where-to-eat", "title": "Where shall we eat?", "goal": "Ask where someone plans to eat, and suggest a place.", "steps": [
        different(3, 4), tone(3, ALL, 3, 4), tone(2, ALL, 2, 3),
        meet("Ông định đi ăn ở đâu?", "Định before a verb: plan to. Ăn ở đâu: eat where."),
        meet("nhà hàng Thanh-Thế", "Nhà hàng: a smart shop or restaurant. Thanh-Thế is its name."),
        meet("Thôi, lại nhà hàng Thanh-Thế đi!", "Thôi: well. Đi at the very end makes a suggestion: how about …"),
        meet("cũng được", "Word for word: also possible."),
        reply("Ông định đi ăn ở đâu?", "Thôi, lại nhà hàng Thanh-Thế đi!", ["Muốn chớ!", "Tôi đói bụng rồi."]),
        meet("Thôi, lại khách-sạn Majestic đi!"),
        choose_en("Thôi, lại trường đi!", ["Thôi, lại khách-sạn Majestic đi!", "Thôi, lại nhà hàng Thanh-Thế đi!"]),
        meet("Tôi định đi nhà băng."),
        meet("Tôi định đi lại nhà ga."),
        meet("Tôi còn định đi lại nhà ga nữa.", "Còn … nữa: too, as well."),
        ask("Tôi định đi lại trường.", "Where does the speaker plan to go?", "The school", ["The station", "The bank"]),
        meet("Tôi muốn ăn ở đây."),
        meet("Tôi chưa ăn ở đây."),
        meet("Tôi mới ăn ở đây.", "Mới before the verb, with no time given: just."),
        choose_en("Tôi không ăn ở đây.", ["Tôi muốn ăn ở đây.", "Tôi chưa ăn ở đây."]),
        build("Ông định đi ăn ở đâu?", ["muốn", "gì"]),
        note("Muốn and định", "Muốn before a verb means want to, would like to. Định before a verb means plan to, expect to. Không goes in front of either: Tôi không muốn đợi is I don't want to wait.", FSI6),
    ]},
    {"id": "how-to-go", "title": "How shall we go?", "goal": "Ask how to get there, and name seven ways of travelling.", "steps": [
        different(2, 4), tone(2, ALL, 2, 5), tone(5, ALL, 2, 5),
        meet("Vậy thì chúng ta đi bằng gì?", "Vậy thì: in that case. Bằng gì: by what means."),
        meet("Thôi, chúng ta đi bộ lại đó đi!", "Đi bộ: walk. Lại đó: to that place."),
        meet("xe tắc-xi"),
        meet("xe hơi"),
        meet("xe xích-lô", "A pedicab: the passenger sits in front, the driver pedals behind."),
        meet("Ông ấy đi bằng gì?"),
        meet("Ông ấy đi bằng xe hơi."),
        ask("Ông ấy đi bằng xe tắc-xi.", HOW, "By taxi", ["By car", "By pedicab"]),
        meet("Ông ấy đi bằng xe lửa.", "Xe lửa: train."),
        meet("Ông ấy đi bằng máy bay.", "Máy bay: airplane."),
        meet("Ông ấy đi bằng xe buýt.", "Xe buýt: a bus in town. Xe đò runs between towns."),
        ask("Ông ấy đi bằng xe đò.", HOW, "By bus between towns", ["By train", "By airplane"]),
        choose_vi("Ông ấy đi bằng xe xích-lô.", ["Ông ấy đi bằng xe tắc-xi.", "Ông ấy đi bằng xe hơi."]),
        reply("Vậy thì chúng ta đi bằng gì?", "Thôi, chúng ta đi bằng xe xích-lô đi!", ["Muốn chớ!", "Tôi muốn ăn ở đây."]),
        ask("Dạ cô ấy đến đây bằng xe xích-lô.", "How is she coming here?", "By pedicab", ["By taxi", "On foot"]),
        meet("Tôi cũng không có xe hơi."),
        build("Vậy thì chúng ta đi bằng gì?", ["đâu", "bộ"]),
        note("Với and bằng", "Với is with a person: đi ăn với tôi, go and eat with me. Bằng is by means of a thing: đi bằng xe tắc-xi, go by taxi. Đi xe tắc-xi, without bằng, is take a taxi.", FSI6),
    ]},
    {"id": "cant-be-long", "title": "I can't be gone long", "goal": "Say what you can and cannot do, and ask whether something is possible.", "steps": [
        different(1, 5), tone(1, ALL, 1, 5), tone(4, ALL, 4, 5),
        meet("Tôi không đi lâu được.", "Được after the verb: can. Không … được: cannot. Lâu: long, of time."),
        meet("Sao vậy?"),
        meet("Ông đi được không?"),
        meet("Ông đợi được không?"),
        meet("Tôi không đợi được."),
        reply("Ông đợi được không?", "Tôi không đợi được.", ["Muốn chớ!", "Ông ấy đi bằng xe hơi."]),
        meet("Sao ông không đợi được?"),
        meet("Ông đến được không?"),
        meet("Mai tôi không đến được."),
        choose_en("Sao mai ông không đến được?", ["Sao ông không đợi được?", "Ông đến được không?"]),
        meet("Ông đi bây giờ được không?"),
        meet("Dạ chắc được."),
        meet("Tôi ăn ở đây được."),
        meet("Đi Đà-Lạt bằng xe hơi được không?", "With no subject: can one go …"),
        meet("Đi Nha-Trang bằng máy bay được không?", "Nha Trang is this stop's own station."),
        meet("Đi Đà-Nẵng bằng xe lửa được không?"),
        choose_vi("Đi Nha-Trang bằng máy bay được không?", ["Đi Đà-Lạt bằng xe hơi được không?", "Đi Đà-Nẵng bằng xe lửa được không?"]),
        build("Tôi không đi lâu được.", ["chưa", "muốn"]),
        note("Được: can", "Được after the verb phrase means can: Tôi đi được is I can go. With không before the verb it means cannot: Tôi không đi Huế được is I can't go to Hue. Cũng được, word for word also possible, is how you say that will do.", FSI6),
    ]},
    {"id": "in-an-hour", "title": "In one more hour", "goal": "Say how long from now something will happen, in minutes, hours, days, weeks, months or years.", "steps": [
        different(2, 3), tone(3, ALL, 3, 5), tone(5, ALL, 3, 5),
        meet("Tại chừng một giờ nữa tôi phải có mặt ở sở.", "Một giờ nữa: one more hour. Có mặt: be present. Sở: office."),
        meet("Tôi phải có mặt ở sở."),
        meet("Tôi phải có mặt ở đây."),
        choose_en("Tôi phải có mặt ở đó.", ["Tôi phải có mặt ở đây.", "Tôi phải có mặt ở sở."]),
        meet("Chừng năm phút nữa tôi đi."),
        meet("Chừng năm giờ nữa tôi đi.", "Giờ is both o'clock and hour."),
        meet("Chừng năm ngày nữa tôi đi.", "Ngày: day."),
        meet("Chừng năm tuần nữa tôi đi.", "Tuần: week."),
        meet("Chừng năm tháng nữa tôi đi.", "Tháng: month."),
        meet("Chừng năm năm nữa tôi đi.", "Năm is both five and year."),
        choose_en("Chừng năm tuần nữa tôi đi.", ["Chừng năm ngày nữa tôi đi.", "Chừng năm tháng nữa tôi đi."]),
        ask("Dạ chừng mười lăm phút nữa tôi mới đi.", "When will the speaker go?", "In about 15 minutes", ["In about 50 minutes", "At about 3:15"]),
        ask("Dạ chừng bốn tháng nữa tôi mới trở lại.", "When will the speaker come back?", "In about four months", ["In about four weeks", "At about 4:00"]),
        meet("Vậy thì bốn mươi lăm phút nữa tôi trở lại."),
        reply("Sao vậy?", "Tại chừng một giờ nữa tôi phải có mặt ở sở.", ["Muốn chớ!", "Thôi, lại nhà hàng Thanh-Thế đi!"]),
        build("Tôi phải có mặt ở sở.", ["nữa", "bộ"]),
        note("Ba giờ and ba giờ nữa", "Ba giờ ông ấy trở lại is he'll be back at three o'clock. Ba giờ nữa ông ấy trở lại is he'll be back in three more hours. Nữa after a length of time counts forward from now.", FSI6),
    ]},
    {"id": "lets-take-a-taxi", "title": "Let's take a taxi", "goal": "Follow the whole conversation, from being hungry to getting in the taxi.", "steps": [
        different(4, 5), tone(3, ALL, 3, 4), tone(1, ALL, 1, 3),
        meet("Thôi vậy thì đi xe tắc-xi đi!"),
        meet("Vậy cũng được."),
        meet("Thôi, đi."),
        reply("Ông muốn đi ăn với tôi không?", "Muốn chớ!", ["Sao vậy?", "Tôi không đợi được."]),
        reply("Ông định đi ăn ở đâu?", "Thôi, lại nhà hàng Thanh-Thế đi!", ["Ông ấy đi bằng xe lửa.", "Tôi phải có mặt ở đây."]),
        reply("Vậy thì chúng ta đi bằng gì?", "Thôi, chúng ta đi bộ lại đó đi!", ["Tôi mới ăn ở đây.", "Dạ chắc được."]),
        reply("Thôi, chúng ta đi bộ lại đó đi!", "Tôi không đi lâu được.", ["Tôi đói bụng rồi.", "Ông ấy đi bằng gì?"]),
        reply("Sao vậy?", "Tại chừng một giờ nữa tôi phải có mặt ở sở.", ["Tôi muốn ăn ở đây.", "Chừng năm năm nữa tôi đi."]),
        reply("Thôi vậy thì đi xe tắc-xi đi!", "Vậy cũng được. Thôi, đi.", ["Tôi đói bụng rồi.", "Sao vậy?"]),
        meet("Anh định đi ăn ở đâu?", "Between friends, anh takes the place of ông."),
        meet("Anh có xe hơi không? Tôi không có."),
        reply("Anh có xe hơi không? Tôi không có.", "Tôi cũng không có xe hơi.", ["Muốn chớ!", "Tôi không đi lâu được."]),
        meet("Thôi, chúng ta đi bằng xe tắc-xi đi! Vậy cũng được."),
        ask("Cô đi bằng xe tắc-xi đi! Tại mười giờ bà ấy phải có mặt ở đó.", "When does she have to be there?", "At 10:00", ["In ten minutes", "At 12:00"]),
        ask("Thôi, chúng ta đi với anh Phương đi!", "What does the speaker suggest?", "Going with Phuong", ["Waiting for Phuong", "Going by pedicab"]),
        build("Ông muốn đi ăn với tôi không?", ["định", "bằng"]),
        note("Thôi … đi!", "Thôi at the start is well, said when settling something. Đi at the very end of a sentence turns it into a suggestion: Lại khách-sạn Majestic đi! is how about going to the Majestic Hotel?", FSI6),
        note("Chúng ta: we", "Chúng ta is we only when the person you are talking to is included: you and I, or we and you.", FSI6D),
    ]},
    # Lessons 7 and 8 were added on 2026-12-29 from FSI lesson 12 (volume 2), to cover ordering food and drinks.
    {"id": "what-to-drink", "title": "What will you have?", "goal": "Understand the waiter's question and order something to drink.", "steps": [
        tone(1, ALL, 1, 3), tone(3, ALL, 1, 3),
        meet("Dạ hai ông dùng gì?", "Dùng: a polite word for have, whether it is food or drink. Hai ông: you two gentlemen."),
        meet("Ông Smith, ông uống gì?", "Uống: drink."),
        meet("cà-phê"),
        meet("Anh đem cho tôi một tách cà-phê.", "Anh: you, to a waiter or to a man of about your own age. Đem cho tôi: bring me. Tách: cup."),
        meet("Anh đem cho tôi một tách nước trà.", "Nước trà: tea. Nước is water, and it starts the names of many drinks."),
        meet("Anh đem cho tôi một ly sữa.", "Ly: glass. Sữa: milk."),
        choose_en("Anh đem cho tôi một tách nước trà.", ["Anh đem cho tôi một tách cà-phê.", "Anh đem cho tôi một ly sữa."]),
        meet("Anh đem cho tôi một ly nước lạnh.", "Nước lạnh: cold water."),
        reply("Dạ hai ông dùng gì?", "Anh đem cho tôi một tách cà-phê.", ["Tôi đói bụng rồi.", "Muốn chớ!"]),
        meet("nước đá", "Ice."),
        meet("Đừng quên cho nước đá nghe!", "Đừng: don't. Quên: forget. Nghe at the end makes it friendly: will you?"),
        meet("Dạ được."),
        reply("Đừng quên cho nước đá nghe!", "Dạ được.", ["Dạ hai ông dùng gì?", "Ông Smith, ông uống gì?"]),
        meet("Anh đem cho tôi hai chai la-ve.", "Chai: bottle. La-ve: beer."),
        meet("Tôi kêu cà-phê.", "Kêu: order."),
        meet("Tôi uống sữa."),
        ask("Tôi uống nước trà.", "What is the speaker drinking?", "Tea", ["Milk", "Coffee"]),
        meet("Ông dùng cà-phê không?"),
        meet("Ông dùng đường và sữa không?", "Đường: sugar. Và: and."),
        choose_vi("Anh đem cho tôi một ly nước lạnh.", ["Anh đem cho tôi một ly sữa.", "Anh đem cho tôi một tách nước trà."]),
        build("Anh đem cho tôi một ly sữa.", ["tách", "hai"]),
        note("La-ve", "La-ve is the word for beer on these 1967 recordings. I believe the usual word today is bia; that is my own knowledge, and there is no recording of it here.", FSI12),
    ]},
    {"id": "ordering-food", "title": "Ordering food", "goal": "Order rice, soup, meat and fish, ask for what is missing on the table, and say how it tastes.", "steps": [
        tone(2, ALL, 2, 4), tone(4, ALL, 2, 4),
        meet("Hai ông ăn gì không?", "With không at the end, gì is anything, not what."),
        meet("Tôi kêu cơm.", "Cơm: cooked rice."),
        meet("Tôi ăn canh.", "Canh: soup."),
        meet("Tôi kêu thịt.", "Thịt: meat."),
        choose_en("Tôi kêu cơm.", ["Tôi kêu thịt.", "Tôi kêu cà-phê."]),
        meet("Anh đem cho tôi một chén cơm.", "Chén: small bowl."),
        meet("Anh đem cho tôi một tô canh.", "Tô: large bowl."),
        meet("Anh đem cho tôi một dĩa thịt.", "Dĩa: dish, plate."),
        meet("Anh đem cho tôi hai dĩa cá.", "Cá: fish."),
        choose_en("Anh đem cho tôi một tô canh.", ["Anh đem cho tôi một chén cơm.", "Anh đem cho tôi một dĩa thịt."]),
        ask("Cô Liên kêu ba dĩa thịt.", "What did Miss Lien order?", "Three dishes of meat", ["Two dishes of fish", "Three bowls of rice"]),
        meet("Ông cho tôi xin nước mắm.", "Cho tôi xin: may I have. Nước mắm: fish sauce."),
        meet("Ông cho tôi xin muối.", "Muối: salt."),
        meet("Ông cho tôi xin đường."),
        choose_en("Ông cho tôi xin nước lạnh.", ["Ông cho tôi xin nước mắm.", "Ông cho tôi xin nước trà."]),
        meet("Thịt đó có bỏ ớt.", "Có bỏ: has … in it. Ớt: red pepper, chilli."),
        meet("Ông thấy cái đó có cay không?", "Thấy: find. Cay: spicy."),
        meet("Ông thấy thịt nầy có mặn không?", "Mặn: salty."),
        meet("Ông thấy nước mắm nầy có ngon không?", "Ngon: tasty, good to eat."),
        meet("Dạ cũng ngon."),
        reply("Ông thấy nước mắm nầy có ngon không?", "Dạ cũng ngon.", ["Dạ được.", "Tôi kêu cơm."]),
        meet("Tôi kêu hai dĩa thôi.", "Thôi at the end: just, only."),
        meet("Tôi không muốn kêu canh."),
        build("Anh đem cho tôi một chén cơm.", ["tô", "dĩa"]),
        ask("Anh đem cho tôi hai dĩa cá.", "What is the speaker asking for?", "Two dishes of fish", ["A dish of meat", "Two bowls of soup"]),
        note("The container does the counting", "Một chén cơm is a small bowl of rice, một tô canh a large bowl of soup, một dĩa thịt a dish of meat, một ly sữa a glass of milk, một tách cà-phê a cup of coffee, hai chai la-ve two bottles of beer. The word for the container sits between the number and the food.", FSI12),
    ]},
]

# The checkpoint is a review lesson made from the lessons above; see checkpointkit.py.
from checkpointkit import checkpoint
LESSONS.append(checkpoint(LESSONS, 5))

K.write(OUT, {
    "stop": 5, "station": "Nha Trang", "title": "Going out to eat", "built": "2026-12-29",
    "credits": [
        "Audio and phrases: FSI Vietnamese Basic Course, volume 1, lessons 1 to 8, volume 2, lesson 12, and pronunciation tapes (1967, US public domain). Southern Vietnamese.",
    ],
}, LESSONS)
