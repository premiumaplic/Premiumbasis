"""Уроки практики по английскому для кабинета ученика -> docs/content/en/*.json.

Задания написаны для центра. Чтобы поправить или добавить: измените списки ниже и запустите
    python scripts/build_content.py
(без параметров файлы пишутся в docs/content/en). Номера уроков (n) не меняйте — по ним
бот считает лучший результат ученика; новый урок добавляйте в конец списка станции.

Типы заданий: ch — выбор (a — номер верного варианта), gap — вписать пропущенное (___),
ord — составить предложение из слов (x — лишние слова), mean — значение слова, pair — 4 пары.
Перевод пишется «русский|узбекский».
"""
import json, sys
from pathlib import Path

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "docs" / "content" / "en"

def ch(q, opts, a): return {"k": "ch", "q": q, "o": opts, "a": a}
def gap(q, ans, h=None):
    d = {"k": "gap", "q": q, "a": ans if isinstance(ans, list) else [ans]}
    if h: d["h"] = h
    return d
def ord_(sentence, extra=()): 
    d = {"k": "ord", "a": sentence}
    if extra: d["x"] = list(extra)
    return d
def mean(w, opts, a=0): return {"k": "mean", "w": w, "o": opts, "a": a}
def pair(*pairs): return {"k": "pair", "p": [list(p) for p in pairs]}

S = {}

S["starter"] = ("Starter", [
  ("Colours and numbers", [
    pair(("red", "красный|qizil"), ("blue", "синий|koʻk"), ("green", "зелёный|yashil"), ("yellow", "жёлтый|sariq")),
    mean("black", ["чёрный|qora", "белый|oq", "серый|kulrang"]),
    mean("white", ["белый|oq", "красный|qizil", "розовый|pushti"]),
    pair(("one", "один|bir"), ("two", "два|ikki"), ("three", "три|uch"), ("four", "четыре|toʻrt")),
    ch("2 + 3 = ___", ["four", "five", "six"], 1),
    ch("How many? ● ● ● ● ● ● ●", ["seven", "eight", "six"], 0),
    gap("one, two, three, ___, five", "four"),
    ch("The sky is ___.", ["blue", "black", "orange"], 0),
  ]),
  ("Animals and the classroom", [
    pair(("cat", "кошка|mushuk"), ("dog", "собака|it"), ("bird", "птица|qush"), ("fish", "рыба|baliq")),
    mean("horse", ["лошадь|ot", "корова|sigir", "овца|qoʻy"]),
    pair(("book", "книга|kitob"), ("pen", "ручка|ruchka"), ("desk", "парта|parta"), ("bag", "сумка|sumka")),
    mean("teacher", ["учитель|oʻqituvchi", "ученик|oʻquvchi", "мама|ona"]),
    ch("A ___ can fly.", ["bird", "fish", "dog"], 0),
    ch("I write with a ___.", ["pen", "chair", "door"], 0),
    gap("It is a ___. Meow!", "cat"),
    ord_("It is a dog"),
  ]),
  ("Family and hello", [
    pair(("mother", "мама|ona"), ("father", "папа|ota"), ("sister", "сестра|opa-singil"), ("brother", "брат|aka-uka")),
    ch("— Hello! — ___!", ["Hello", "Goodbye", "Thank you"], 0),
    ch("— What is your name? — ___ Aziz.", ["My name is", "I am fine", "Goodbye"], 0),
    ch("— How are you? — I'm ___, thank you.", ["fine", "seven", "red"], 0),
    mean("friend", ["друг|doʻst", "дом|uy", "школа|maktab"]),
    gap("Good ___! (утро / ertalab)", "morning"),
    ord_("My name is Madina"),
    ord_("This is my mother"),
  ]),
])

S["roundup1"] = ("Round-Up 1", [
  ("To be: am, is, are", [
    ch("I ___ a pupil.", ["am", "is", "are"], 0),
    ch("She ___ my sister.", ["are", "is", "am"], 1),
    ch("They ___ in the garden.", ["is", "am", "are"], 2),
    gap("We ___ friends.", "are"),
    gap("It ___ a big apple.", "is"),
    ch("___ you ten?", ["Is", "Are", "Am"], 1),
    ch("He ___ not at home.", ["is", "are", "am"], 0),
    ord_("Are they your brothers", ["is"]),
  ]),
  ("Have got and plurals", [
    ch("I ___ a new bike.", ["have got", "has got"], 0),
    ch("She ___ long hair.", ["have got", "has got"], 1),
    ch("one box — two ___", ["boxs", "boxes", "box"], 1),
    ch("one child — three ___", ["childs", "children", "childrens"], 1),
    gap("one bus — two ___", "buses"),
    ch("one mouse — four ___", ["mouses", "mice", "mices"], 1),
    ch("___ he got a cat?", ["Has", "Have", "Is"], 0),
    ord_("We have got two dogs", ["has"]),
  ]),
])

S["roundup2"] = ("Round-Up 2", [
  ("Present Simple", [
    ch("My brother ___ football on Sundays.", ["play", "plays", "playing"], 1),
    ch("We ___ to school by bus.", ["go", "goes", "going"], 0),
    ch("She ___ like milk.", ["don't", "doesn't", "isn't"], 1),
    gap("He ___ (watch) TV every evening.", "watches"),
    ch("___ your mum work in a bank?", ["Do", "Does", "Is"], 1),
    gap("I ___ (not / eat) meat.", ["don't eat", "do not eat"]),
    ch("The sun ___ in the east.", ["rise", "rises", "rising"], 1),
    ord_("Does she speak English", ["do"]),
  ]),
  ("Present Continuous", [
    ch("Look! The baby ___.", ["sleeps", "is sleeping", "sleep"], 1),
    ch("We ___ a test now.", ["are writing", "write", "is writing"], 0),
    gap("I ___ (read) a comic at the moment.", ["am reading", "'m reading"]),
    ch("What ___ you doing?", ["is", "are", "do"], 1),
    ch("He ___ his homework now.", ["does", "is doing", "do"], 1),
    ch("She usually walks, but today she ___ a bike.", ["rides", "is riding", "ride"], 1),
    gap("They ___ (not / play) now. They are tired.", ["aren't playing", "are not playing"]),
    ord_("Why are you laughing", ["do"]),
  ]),
])

S["roundup3"] = ("Round-Up 3", [
  ("Past Simple", [
    ch("Yesterday we ___ to the zoo.", ["go", "went", "goes"], 1),
    ch("She ___ a letter last week.", ["writes", "wrote", "writed"], 1),
    gap("I ___ (play) chess with my dad yesterday.", "played"),
    ch("Did you ___ the film?", ["saw", "see", "seen"], 1),
    ch("They ___ at home last night.", ["was", "were", "are"], 1),
    gap("He ___ (not / come) to school on Monday.", ["didn't come", "did not come"]),
    pair(("buy", "bought"), ("eat", "ate"), ("take", "took"), ("make", "made")),
    ord_("Where did you go last summer", ["went"]),
  ]),
  ("Was, were and time words", [
    ch("I ___ ill two days ago.", ["was", "were", "am"], 0),
    ch("___ it cold yesterday?", ["Were", "Was", "Did"], 1),
    ch("We met him ___.", ["last Friday", "next Friday", "every Friday"], 0),
    gap("There ___ many people at the party.", "were"),
    ch("She lived in Samarkand ___ 2020.", ["in", "on", "at"], 0),
    ch("The lesson started ___ nine o'clock.", ["in", "on", "at"], 2),
    mean("yesterday", ["вчера|kecha", "завтра|ertaga", "сегодня|bugun"]),
    ord_("It was a sunny day", ["were"]),
  ]),
])

S["roundup4"] = ("Round-Up 4", [
  ("Future and plans", [
    ch("Look at the clouds! It ___ rain.", ["is going to", "will", "goes to"], 0),
    ch("I think robots ___ do our homework one day.", ["will", "are going", "going to"], 0),
    ch("We ___ visit Grandma on Sunday. We have tickets.", ["are going to", "will to", "go to"], 0),
    gap("I promise I ___ (help) you.", ["will help", "'ll help"]),
    ch("___ you come to my party?", ["Will", "Are", "Do"], 0),
    gap("She ___ (not / be) late again.", ["won't be", "will not be"]),
    mean("tomorrow", ["завтра|ertaga", "вчера|kecha", "никогда|hech qachon"]),
    ord_("What are you going to do", ["will"]),
  ]),
  ("Comparatives and superlatives", [
    ch("A car is ___ than a bike.", ["fast", "faster", "fastest"], 1),
    ch("This is the ___ book in the library.", ["old", "older", "oldest"], 2),
    ch("My bag is ___ than yours.", ["heavyer", "heavier", "more heavy"], 1),
    gap("Today is ___ (hot) than yesterday.", "hotter"),
    ch("English is ___ than Maths for me.", ["more easy", "easier", "easiest"], 1),
    ch("It's the ___ film I've ever seen.", ["bad", "worse", "worst"], 2),
    gap("This exercise is ___ (difficult) than the first one.", "more difficult"),
    ord_("Tashkent is bigger than Bukhara", ["biggest"]),
  ]),
])

S["a1"] = ("A1", [
  ("Daily routine", [
    ch("I usually ___ up at seven.", ["get", "gets", "getting"], 0),
    ch("She ___ her teeth twice a day.", ["brush", "brushes", "brushing"], 1),
    ch("We have lunch ___ noon.", ["in", "at", "on"], 1),
    gap("He never ___ (drink) coffee.", "drinks"),
    ch("How often ___ you go swimming?", ["do", "does", "are"], 0),
    mean("always", ["всегда|doim", "иногда|baʼzan", "никогда|hech qachon"]),
    ch("My classes start ___ Monday.", ["in", "at", "on"], 2),
    ord_("I go to bed at ten", ["goes"]),
  ]),
  ("There is, there are, some, any", [
    ch("There ___ a park near my house.", ["is", "are", "am"], 0),
    ch("There ___ two banks in this street.", ["is", "are", "be"], 1),
    ch("Is there ___ milk in the fridge?", ["some", "any", "a"], 1),
    ch("I'd like ___ water, please.", ["some", "any", "an"], 0),
    gap("There ___ any shops in the village.", ["aren't", "are not"]),
    ch("How ___ apples do you need?", ["much", "many", "lot"], 1),
    ch("How ___ sugar do you take?", ["much", "many", "few"], 0),
    ord_("Are there any eggs in the box", ["is"]),
  ]),
  ("Can, can't and questions", [
    ch("Can you ___ a bike?", ["ride", "rides", "riding"], 0),
    ch("Penguins ___ fly.", ["can", "can't", "aren't"], 1),
    ch("___ is your birthday? — In May.", ["What", "When", "Who"], 1),
    ch("___ is that man? — He's my uncle.", ["Who", "Where", "How"], 0),
    ch("___ do you live? — In Chilanzar.", ["Where", "When", "Why"], 0),
    gap("___ old are you?", "How"),
    mean("why", ["почему|nega", "где|qayerda", "кто|kim"]),
    ord_("Can I open the window", ["opens"]),
  ]),
])

S["a2"] = ("A2", [
  ("Past Simple and Past Continuous", [
    ch("I ___ TV when the phone rang.", ["watched", "was watching", "am watching"], 1),
    ch("While she was cooking, he ___ the table.", ["laid", "was laying", "lays"], 1),
    ch("We ___ the museum and then had lunch.", ["visited", "were visiting", "visit"], 0),
    gap("What ___ you doing at 8 pm yesterday?", "were"),
    ch("The lights went out while we ___ dinner.", ["had", "were having", "have"], 1),
    gap("I ___ (lose) my keys last week.", "lost"),
    ch("She ___ to London three years ago.", ["moved", "has moved", "was moving"], 0),
    ord_("It was raining when we left", ["rained"]),
  ]),
  ("Present Perfect", [
    ch("I ___ never ___ sushi.", ["have / eaten", "has / eat", "did / eat"], 0),
    ch("She has lived here ___ 2019.", ["for", "since", "ago"], 1),
    ch("We have known each other ___ ten years.", ["since", "for", "during"], 1),
    ch("___ you ever been to Khiva?", ["Did", "Have", "Were"], 1),
    gap("He has ___ (just / finish) his project.", "just finished"),
    ch("I haven't seen that film ___.", ["already", "yet", "ever"], 1),
    ch("They ___ the tickets yesterday.", ["bought", "have bought", "buy"], 0),
    ord_("Have you finished your homework yet", ["did"]),
  ]),
  ("Vocabulary: travel and town", [
    pair(("ticket", "билет|chipta"), ("station", "вокзал|vokzal"), ("luggage", "багаж|yuk"), ("journey", "поездка|safar")),
    mean("crowded", ["переполненный|gavjum", "пустой|boʻsh", "тихий|tinch"]),
    mean("to book", ["бронировать|band qilmoq", "читать|oʻqimoq", "терять|yoʻqotmoq"]),
    ch("Excuse me, how do I ___ to the bank?", ["get", "go to", "arrive"], 0),
    ch("Turn left ___ the traffic lights.", ["at", "on", "in"], 0),
    ch("The museum is ___ the bank and the café.", ["between", "among", "behind of"], 0),
    gap("The train ___ (leave) at 6:30 tomorrow morning.", "leaves"),
    ord_("Could you tell me the way to the station", ["say"]),
  ]),
])

S["b1"] = ("B1", [
  ("Conditionals 0, 1, 2", [
    ch("If you heat ice, it ___.", ["melts", "will melt", "melted"], 0),
    ch("If it rains tomorrow, we ___ at home.", ["stay", "will stay", "would stay"], 1),
    ch("If I ___ more time, I would learn Korean.", ["have", "had", "will have"], 1),
    ch("If I were you, I ___ apologise.", ["will", "would", "am"], 1),
    gap("Unless you hurry, you ___ (miss) the bus.", ["will miss", "'ll miss"]),
    ch("What would you do if you ___ a million dollars?", ["win", "won", "will win"], 1),
    gap("If she ___ (not / study), she won't pass.", ["doesn't study", "does not study"]),
    ord_("I would travel more if I had money", ["will"]),
  ]),
  ("Passive voice", [
    ch("English ___ all over the world.", ["speaks", "is spoken", "is speaking"], 1),
    ch("The bridge ___ in 1890.", ["was built", "built", "is built"], 0),
    ch("The results ___ next week.", ["will announce", "will be announced", "are announcing"], 1),
    gap("This cake ___ (make) by my grandmother yesterday.", "was made"),
    ch("Our classroom ___ every day.", ["is cleaned", "cleans", "is cleaning"], 0),
    ch("The thief ___ by the police last night.", ["caught", "was caught", "has caught"], 1),
    gap("Plov ___ (cook) in a big kazan.", "is cooked"),
    ord_("The letter was sent on Monday", ["send"]),
  ]),
  ("Reported speech and vocabulary", [
    ch("She said, \"I am tired.\" → She said that she ___ tired.", ["is", "was", "were"], 1),
    ch("He told me he ___ the film before.", ["saw", "had seen", "has seen"], 1),
    ch("\"I will call you.\" → He said he ___ call me.", ["will", "would", "can"], 1),
    ch("She asked me where I ___.", ["live", "lived", "do live"], 1),
    mean("reliable", ["надёжный|ishonchli", "ленивый|dangasa", "шумный|shovqinli"]),
    mean("to postpone", ["откладывать|kechiktirmoq", "отменять|bekor qilmoq", "ускорять|tezlashtirmoq"]),
    pair(("make", "a decision"), ("do", "homework"), ("take", "a photo"), ("pay", "attention")),
    ord_("She asked if I was ready", ["am"]),
  ]),
])

S["b2"] = ("B2", [
  ("Mixed conditionals and wishes", [
    ch("If I had studied harder, I ___ a doctor now.", ["would be", "would have been", "will be"], 0),
    ch("I wish I ___ how to swim.", ["know", "knew", "have known"], 1),
    ch("I wish you ___ so much noise last night.", ["didn't make", "hadn't made", "wouldn't make"], 1),
    ch("If only it ___ raining!", ["stops", "would stop", "will stop"], 1),
    gap("If she ___ (not / miss) the train, she would have arrived on time.", ["hadn't missed", "had not missed"]),
    ch("It's time we ___ home.", ["go", "went", "will go"], 1),
    ch("I'd rather you ___ the window.", ["opened", "open", "to open"], 0),
    ord_("I wish I had listened to you", ["have"]),
  ]),
  ("Modals of deduction", [
    ch("He didn't answer. He ___ be asleep.", ["must", "can't", "should"], 0),
    ch("That ___ be Anvar — he's in Bukhara this week.", ["must", "can't", "might"], 1),
    ch("She ___ have forgotten; she wrote it down.", ["can't", "must", "should"], 0),
    ch("The road is wet. It ___ have rained.", ["must", "can't", "needn't"], 0),
    ch("I'm not sure. He ___ come later.", ["might", "must", "can't"], 0),
    ch("You ___ have told me! I would have helped.", ["should", "must", "can"], 0),
    mean("inevitable", ["неизбежный|muqarrar", "случайный|tasodifiy", "ненужный|keraksiz"]),
    ord_("They might have missed the bus", ["must"]),
  ]),
  ("Word formation and collocations", [
    gap("Her ___ (decide) surprised everyone.", "decision"),
    gap("The instructions were very ___ (help).", "helpful"),
    gap("He answered the question ___ (correct).", "correctly"),
    gap("It's ___ (possible) to finish this in an hour. (opposite)", "impossible"),
    ch("Our team ___ a lot of progress this term.", ["did", "made", "had"], 1),
    ch("The teacher ___ an exception for him.", ["made", "did", "took"], 0),
    ch("She is ___ for her excellent memory.", ["famous", "known as", "popular with"], 0),
    pair(("heavy", "rain"), ("strong", "coffee"), ("high", "temperature"), ("deep", "sleep")),
  ]),
])

S["precefr"] = ("Pre-CEFR", [
  ("Grammar review", [
    ch("By the time we arrived, the film ___.", ["started", "had started", "has started"], 1),
    ch("She ___ here for five years by next June.", ["will work", "will have worked", "works"], 1),
    ch("Not only ___ late, but he also forgot the tickets.", ["he was", "was he", "he is"], 1),
    ch("The more you practise, ___ you get.", ["the better", "better", "the best"], 0),
    gap("I'm used to ___ (get) up early.", "getting"),
    ch("He denied ___ the window.", ["to break", "breaking", "break"], 1),
    ch("I'd like ___ the manager, please.", ["to speak to", "speaking to", "speak"], 0),
    ord_("Hardly had I sat down when the phone rang", ["have"]),
  ]),
  ("Reading strategies vocabulary", [
    mean("to skim", ["просматривать бегло|koʻz yugurtirmoq", "переводить|tarjima qilmoq", "запоминать|yodlamoq"]),
    mean("main idea", ["главная мысль|asosiy fikr", "мелкая деталь|mayda tafsilot", "заголовок|sarlavha"]),
    mean("to infer", ["делать вывод|xulosa chiqarmoq", "перечислять|sanab oʻtmoq", "спорить|bahslashmoq"]),
    ch("A word with the same meaning is a ___.", ["synonym", "antonym", "suffix"], 0),
    ch("\"However\" shows ___.", ["contrast", "result", "example"], 0),
    ch("\"Therefore\" shows ___.", ["contrast", "result", "time"], 1),
    pair(("furthermore", "in addition"), ("nevertheless", "however"), ("consequently", "as a result"), ("for instance", "for example")),
    ord_("The writer's main purpose is to inform", ["informs"]),
  ]),
])

S["cefr"] = ("CEFR", [
  ("Use of English", [
    ch("The project was a success, ___ the small budget.", ["despite", "although", "however"], 0),
    ch("___ he was tired, he kept working.", ["Despite", "Although", "In spite"], 1),
    ch("She is said ___ the best student in the class.", ["to be", "being", "be"], 0),
    ch("I'd rather ___ at home tonight.", ["stay", "to stay", "staying"], 0),
    gap("Had I known, I ___ (tell) you.", ["would have told", "'d have told"]),
    ch("The report needs ___ before Friday.", ["checking", "to check", "check"], 0),
    ch("He insisted ___ paying for dinner.", ["on", "in", "for"], 0),
    ord_("Rarely do we see such talent", ["we do"]),
  ]),
  ("Vocabulary in context", [
    mean("to undermine", ["подрывать|zaiflashtirmoq", "поддерживать|qoʻllab-quvvatlamoq", "объяснять|tushuntirmoq"]),
    mean("thorough", ["тщательный|puxta", "быстрый|tez", "поверхностный|yuzaki"]),
    mean("to cope with", ["справляться с|uddalamoq", "сравнивать с|solishtirmoq", "спорить с|bahslashmoq"]),
    ch("Prices have ___ sharply this year.", ["risen", "raised", "arisen"], 0),
    ch("The government plans to ___ taxes.", ["rise", "raise", "arise"], 1),
    ch("He was ___ a difficult choice.", ["faced with", "faced to", "facing at"], 0),
    pair(("take", "into account"), ("come", "to a conclusion"), ("bear", "in mind"), ("draw", "attention to")),
    gap("She works ___ a freelance designer.", "as"),
  ]),
])

S["preielts"] = ("Pre-IELTS", [
  ("Academic grammar", [
    ch("The number of students ___ increased.", ["has", "have", "are"], 0),
    ch("A number of students ___ absent.", ["was", "were", "is"], 1),
    ch("The graph shows ___ sharp rise in sales.", ["a", "the", "an"], 0),
    ch("Sales rose ___ 20% in 2023.", ["by", "with", "on"], 0),
    ch("Sales rose ___ 1,000 units.", ["to", "at", "in"], 0),
    gap("Prices increased ___ (significant) in 2022.", "significantly"),
    ch("Compared ___ 2010, fewer people smoke now.", ["with", "than", "as"], 0),
    ord_("The chart illustrates the number of visitors", ["illustrate"]),
  ]),
  ("Task 1 language", [
    pair(("rose", "went up"), ("fell", "went down"), ("peaked", "reached the highest point"), ("remained stable", "stayed the same")),
    ch("Prices ___ steadily between 2015 and 2020.", ["increased", "increase", "increasing"], 0),
    ch("There was a ___ decline in 2021.", ["dramatic", "dramatically", "drama"], 0),
    ch("Unemployment fell ___.", ["slight", "slightly", "slighter"], 1),
    mean("fluctuate", ["колебаться|oʻzgarib turmoq", "исчезать|yoʻqolmoq", "удваиваться|ikki baravar oshmoq"]),
    mean("approximately", ["приблизительно|taxminan", "точно|aniq", "постепенно|asta-sekin"]),
    ch("Overall, ___ is clear that car use grew.", ["it", "this", "there"], 0),
    ord_("Overall the figures rose over the period", ["rises"]),
  ]),
])

S["ielts"] = ("IELTS", [
  ("Task 2 and cohesion", [
    ch("Some people prefer public transport. ___, others choose to drive.", ["However", "Moreover", "Therefore"], 0),
    ch("This essay will discuss both views and give my ___.", ["opinion", "opinions of me", "own"], 0),
    ch("___ this, governments should invest in education.", ["In light of", "Despite of", "Because"], 0),
    ch("Many believe that cities are too crowded. ___, others enjoy them.", ["Conversely", "Therefore", "Furthermore"], 0),
    mean("detrimental", ["вредный|zararli", "полезный|foydali", "временный|vaqtinchalik"]),
    mean("to mitigate", ["смягчать|yumshatmoq", "усиливать|kuchaytirmoq", "игнорировать|eʼtiborsiz qoldirmoq"]),
    pair(("widespread", "common"), ("crucial", "very important"), ("to tackle", "to deal with"), ("a drawback", "a disadvantage")),
    ord_("In conclusion the benefits outweigh the drawbacks", ["outweighs"]),
  ]),
  ("Listening and speaking language", [
    ch("— Could you spell your surname? — Sure, it's ___.", ["K-A-R-I-M-O-V", "Karimov's", "a Karimov"], 0),
    ch("The meeting has been moved ___ Thursday.", ["to", "at", "in"], 0),
    ch("I'd say I'm a ___ person — I like planning ahead.", ["well-organised", "well-organise", "good organising"], 0),
    ch("That's a tricky question. Let me ___ about it.", ["think", "thinking", "thought"], 0),
    gap("I've been learning English ___ six years.", "for"),
    mean("to elaborate", ["подробно объяснять|batafsil tushuntirmoq", "перебивать|gapni boʻlmoq", "сокращать|qisqartirmoq"]),
    ch("If I had to choose, I'd ___ for the first option.", ["go", "take", "make"], 0),
    ord_("What I enjoy most is meeting new people", ["enjoys"]),
  ]),
])

OUT.mkdir(parents=True, exist_ok=True)
index = {"subject": "en", "stages": {}}
total = 0
for code, (title, sets) in S.items():
    data = {"subject": "en", "stage": code, "title": title,
            "sets": [{"n": i + 1, "t": t, "items": items} for i, (t, items) in enumerate(sets)]}
    for st in data["sets"]:
        for it in st["items"]:
            if it["k"] in ("ch", "mean"):
                assert 0 <= it["a"] < len(it["o"]), (code, it)
            total += 1
    (OUT / f"{code}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    index["stages"][code] = [[s["n"], s["t"], len(s["items"])] for s in data["sets"]]
(OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("sets", sum(len(v[1]) for v in S.values()), "items", total)
