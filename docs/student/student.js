/*
 * Кабинет ученика. Открывается кнопкой «🎓 Кабинет» под полем ввода в чате бота.
 * Данные ученика приходят в ссылке (#d=…, сжатый JSON); бот проверяет всё, что отсюда приходит.
 *
 * Вкладки: Главная (ранг, неделя, что сделать сейчас), Задания (домашние задания учителя),
 * Практика (уроки-тесты по станции ученика), Прогресс (карта станций, отчёт учителя, навыки, темы).
 *
 * Результаты уроков копятся на телефоне (до 12) и уходят боту одной отправкой
 * вместе с отметками «сделано» — Telegram после отправки закрывает кабинет, а бот отвечает в чате.
 * Очки считает бот (с дневным пределом); здесь показана только оценка.
 */
(function () {
  "use strict";
  var t = SB.t, el = SB.el;

  SB.addTexts({
    ru: {
      sTitle: "Кабинет ученика", sTabHome: "Главная", sTabTasks: "Задания", sTabPractice: "Практика", sTabProgress: "Прогресс",
      sRank: "Ранг {r}", sPoints: "{n} очков", sToNext: "до ранга {r} — {n}", sTop: "Высший ранг",
      sToday: "Сегодня {n} из {cap}", sStreak: "{n} {w} подряд", sNoStreak: "Начните серию сегодня",
      day1: "день", day2: "дня", day5: "дней",
      sNow: "Сейчас", sDue: "до {d}", sOverdue: "просрочено", sNoDue: "без срока", sDueToday: "сегодня", sDueTomorrow: "завтра",
      sOpenTasks: "Все задания", sContinue: "Продолжить практику", sStart: "Начать урок",
      sGroups: "Мои группы", sWeekOf: "неделя {n} из {t}", sWeekN: "неделя {n}", sExamIn: "экзамен через {n} дн.",
      sExamToday: "экзамен сегодня", sTeacher: "учитель {n}", sStation: "станция {n}",
      sTasksEmpty: "Открытых заданий нет. Когда учитель задаст новое, оно появится здесь и в чате.",
      sTodo: "К сдаче", sDone: "Сделано", sMarkDone: "Сделано", sMarked: "Отмечено", sQuiz: "Тест к заданию",
      sSave: "Сохранить ({n})", sSaveHint: "Отметки и результаты уходят боту одной отправкой.",
      sPending: "Не отправлено: уроков {r}, отметок {h}", sSendNow: "Отправить",
      sStage: "Станция {s}", sNoContent: "Для этой станции уроков пока нет.", sLessons: "Уроки",
      sItems: "{n} заданий", sBest: "лучший {p}%", sNew: "новый", sLoadFail: "Не удалось загрузить уроки. Проверьте интернет и откройте кабинет снова.",
      sMathNote: "Задания по математике каждый раз новые.",
      sCheck: "Проверить", sNext: "Дальше", sFinish: "Завершить", sRight: "Верно", sWrongIs: "Правильно: {a}",
      sChoose: "Выберите правильный вариант", sType: "Впишите пропущенное", sTypeNum: "Впишите ответ",
      sOrder: "Составьте предложение", sMean: "Что значит это слово?", sPairs: "Соедините пары",
      sAnswer: "Ваш ответ", sQuit: "Выйти из урока? Результат не сохранится.",
      sResult: "{ok} из {n}", sResultSub: "верных ответов", sXpEst: "≈ +{n} очков после сохранения",
      sXpCap: "дневной предел почти исчерпан", sSaveResult: "Сохранить результат", sMore: "Ещё урок",
      sQueueFull: "Сохраните результаты: на телефоне уже 12 уроков.",
      sMap: "Карта станций", sNow2: "вы здесь", sPassed: "пройдена", sReport: "Отчёт учителя", sWeekRep: "неделя {d}",
      sNoReport: "Отчётов пока нет.", sLevel: "Уровень по неделям", sSkills: "Навыки", sSkillsOn: "оценка от {d}",
      sNoSkills: "Учитель ещё не оценивал навыки.", sTopics: "Темы", sLearned: "Выучено", sUnclear: "Повторить",
      sStar: "Звезда недели", sGoal: "Цель: {g}", sComment: "Комментарий учителя", sXpParts: "Практика {p} · задания {h} · отчёты {r} · звёзды {s}",
      sDemo: "Демо: данные выдуманы, сохранение не работает", sWeekAct: "Последние 7 дней",
      sTopicNow: "Тема урока: {t}", sOpenMap: "Прогресс"
    },
    uz: {
      sTitle: "Oʻquvchi kabineti", sTabHome: "Asosiy", sTabTasks: "Vazifalar", sTabPractice: "Mashq", sTabProgress: "Natijalar",
      sRank: "Daraja {r}", sPoints: "{n} ochko", sToNext: "{r} darajagacha — {n}", sTop: "Eng yuqori daraja",
      sToday: "Bugun {n} / {cap} ochko", sStreak: "{n} kun ketma-ket", sNoStreak: "Seriyani bugun boshlang",
      day1: "kun", day2: "kun", day5: "kun",
      sNow: "Hozir", sDue: "{d} gacha", sOverdue: "muddati oʻtgan", sNoDue: "muddatsiz", sDueToday: "bugun", sDueTomorrow: "ertaga",
      sOpenTasks: "Barcha vazifalar", sContinue: "Mashqni davom ettirish", sStart: "Darsni boshlash",
      sGroups: "Guruhlarim", sWeekOf: "{t} haftadan {n}-hafta", sWeekN: "{n}-hafta", sExamIn: "imtihongacha {n} kun",
      sExamToday: "imtihon bugun", sTeacher: "oʻqituvchi {n}", sStation: "bosqich {n}",
      sTasksEmpty: "Ochiq vazifalar yoʻq. Oʻqituvchi yangisini bersa, u shu yerda va chatda paydo boʻladi.",
      sTodo: "Topshirish kerak", sDone: "Bajarildi", sMarkDone: "Bajarildi", sMarked: "Belgilandi", sQuiz: "Vazifa testi",
      sSave: "Saqlash ({n})", sSaveHint: "Belgilar va natijalar botga bitta yuborish bilan ketadi.",
      sPending: "Yuborilmagan: darslar {r}, belgilar {h}", sSendNow: "Yuborish",
      sStage: "Bosqich {s}", sNoContent: "Bu bosqich uchun darslar hozircha yoʻq.", sLessons: "Darslar",
      sItems: "{n} ta topshiriq", sBest: "eng yaxshi {p}%", sNew: "yangi", sLoadFail: "Darslarni yuklab boʻlmadi. Internetni tekshirib, kabinetni qayta oching.",
      sMathNote: "Matematika topshiriqlari har safar yangi.",
      sCheck: "Tekshirish", sNext: "Keyingisi", sFinish: "Yakunlash", sRight: "Toʻgʻri", sWrongIs: "Toʻgʻri javob: {a}",
      sChoose: "Toʻgʻri variantni tanlang", sType: "Tushib qolgan soʻzni yozing", sTypeNum: "Javobni yozing",
      sOrder: "Gap tuzing", sMean: "Bu soʻz nimani anglatadi?", sPairs: "Juftlarni ulang",
      sAnswer: "Javobingiz", sQuit: "Darsdan chiqasizmi? Natija saqlanmaydi.",
      sResult: "{n} tadan {ok}", sResultSub: "toʻgʻri javob", sXpEst: "saqlangandan soʻng ≈ +{n} ochko",
      sXpCap: "kunlik chegara deyarli tugadi", sSaveResult: "Natijani saqlash", sMore: "Yana dars",
      sQueueFull: "Natijalarni saqlang: telefonda 12 ta dars toʻplandi.",
      sMap: "Bosqichlar xaritasi", sNow2: "siz shu yerdasiz", sPassed: "oʻtilgan", sReport: "Oʻqituvchi hisoboti", sWeekRep: "{d} haftasi",
      sNoReport: "Hisobotlar hozircha yoʻq.", sLevel: "Haftalar boʻyicha daraja", sSkills: "Koʻnikmalar", sSkillsOn: "{d} dagi baho",
      sNoSkills: "Oʻqituvchi hali koʻnikmalarni baholamagan.", sTopics: "Mavzular", sLearned: "Oʻzlashtirildi", sUnclear: "Takrorlash",
      sStar: "Hafta yulduzi", sGoal: "Maqsad: {g}", sComment: "Oʻqituvchi izohi", sXpParts: "Mashq {p} · vazifalar {h} · hisobotlar {r} · yulduzlar {s}",
      sDemo: "Demo: maʼlumotlar oʻylab topilgan, saqlash ishlamaydi", sWeekAct: "Soʻnggi 7 kun",
      sTopicNow: "Dars mavzusi: {t}", sOpenMap: "Natijalar"
    }
  });

  var RANKS = ["E", "D", "C", "B", "A", "S"];
  var QUEUE_MAX = 12;
  var D, demo = false, tab = "home", app = document.getElementById("app");
  var marks = {};            // {номер задания: 1/0} — ещё не отправленные отметки
  var queue = [];            // [[набор, всего, верно]] — ещё не отправленные уроки
  var banks = {};            // загруженные наборы уроков: {"en/a1": данные}

  // ---------------------------------------------------------------- демо

  var DEMO = (function () {
    var d = new Date(), today = SB.localDate(d);
    var plus = function (n) { var x = new Date(d.getTime()); x.setDate(x.getDate() + n); return SB.localDate(x); };
    return {
      v: 3, f: "stu", lang: "ru", today: today, cn: "Учебный центр",
      me: [1, "Мадина", "Мадина Ю."], xp: [742, 388, 120, 174, 60], rk: [2, 600, 1400], td: [26, 150], sk: 4, wa: "0110111",
      pr: { "en/a2/1": [88, 2], "en/a2/2": [62, 1] },
      g: [{
        id: 1, n: "10-А", sj: "Английский", sc: "en", tn: "Дилноза К.", hdr: "Курс A2 · неделя 6 из 8", days: "1,3,5", tm: "15:00",
        wkn: 6, wkt: 8, exd: plus(17), sst: "", cs: [7, "a2"], topic: "Unit 5. Present Perfect",
        stg: [[1, "Starter", "Для детей", "Буквы, цвета, числа", "k", 0, 2], [2, "Round-Up 1", "Для детей", "to be, have got", "k", 0, 4],
              [6, "Курс A1", "Основной курс", "Общение на простые темы", "m", 1, 2], [7, "Курс A2", "Основной курс", "Прошедшее время, путешествия", "m", 1, 2],
              [8, "Курс B1", "Основной курс", "Условные предложения, пассив", "m", 1, 2], [9, "Курс B2", "Основной курс", "Свободная речь", "m", 1, 2],
              [10, "Pre-CEFR", "Подготовка к CEFR", "", "c", 1, 2], [12, "Pre-IELTS", "Подготовка к IELTS", "", "i", 1, 2]],
        hist: "-4566578",
        rep: [plus(-3), [["Домашнее задание", 3, "Сделано полностью"], ["Новые слова", 2, "Знает большую часть"],
                          ["Грамматика", 2, "Понимает, иногда ошибается"], ["Говорение", 1, "Говорит с паузами"],
                          ["Аудирование", 2, "Понимает основное"]], "Стала увереннее на уроке. Больше говорить вслух.", 1,
              "Учить по 10 новых слов в день"],
        cr: [["Listening · Аудирование", 7, 6], ["Reading · Чтение", 8, 8], ["Writing · Письмо", 6, 5], ["Speaking · Говорение", 5, 5],
             ["Grammar · Грамматика", 7, 6], ["Vocabulary · Слова", 8, 7]], cro: plus(-10),
        tp: [["Past Simple", "There is / there are", "Travel words"], ["Present Perfect", "Irregular verbs"], [9, 2]]
      }, {
        id: 2, n: "М-5", sj: "Математика", sc: "math", tn: "Бахтиёр Р.", hdr: "5 класс", days: "2,4", tm: "16:30",
        wkn: 3, wkt: 0, exd: "", sst: "", cs: [25, "g5"], topic: "Дроби", stg: [], hist: "---5-667", rep: null, cr: [], cro: "",
        tp: [[], [], [0, 0]]
      }],
      hw: [[11, 1, "Unit 5: упражнения 3 и 4 на стр. 52, выучить 10 слов из рамки.", plus(1), "en/a2/2", 0, plus(-1)],
           [12, 2, "Решить задачи 112–118.", plus(3), "", 0, plus(-2)],
           [10, 1, "Написать 5 предложений о своих выходных (Past Simple).", plus(-2), "", 1, plus(-6)]]
    };
  })();

  // ---------------------------------------------------------------- помощники

  function it(tag, cls, iconName, text) {
    var e = el(tag, cls);
    if (iconName) e.appendChild(SB.icon(iconName));
    if (text !== undefined && text !== null) e.appendChild(document.createTextNode(text));
    return e;
  }
  function btn(cls, text, onClick, iconName) {
    var b = it("button", cls, iconName, text);
    b.type = "button";
    b.addEventListener("click", onClick);
    return b;
  }
  function tr(text) {                     // «яблоко|olma» -> по языку ученика
    if (typeof text !== "string" || text.indexOf("|") < 0) return text;
    var p = text.split("|");
    return SB.lang() === "uz" ? p[1] : p[0];
  }
  function daysTo(iso) { return iso ? Math.round((SB.parseISO(iso) - SB.parseISO(D.today)) / 86400000) : null; }
  function dm(iso) { var p = iso.split("-"); return p[2] + "." + p[1]; }
  function group(id) { return D.g.filter(function (g) { return g.id === id; })[0]; }
  function shuffle(list) {
    var a = list.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var x = a[i]; a[i] = a[j]; a[j] = x; }
    return a;
  }
  function norm(s) { return String(s).toLowerCase().replace(/[’`]/g, "'").replace(/[.!?]+$/, "").replace(/\s+/g, " ").trim(); }
  function lessonXp(n, ok) { return ok * 2 + (ok === n && n >= 5 ? 5 : 0); }
  function queuedXp() { return queue.reduce(function (a, r) { return a + lessonXp(r[1], r[2]); }, 0); }
  function storeKey() { return "stu:" + D.me[0]; }
  function persist() { SB.draftSet(storeKey(), { q: queue, m: marks }); }
  function pendingCount() { return queue.length + Object.keys(marks).length; }

  function hexBadge(letter, cls) {
    var box = el("span", "hexbadge" + (cls ? " " + cls : ""));
    var s = SB.svg("svg", { viewBox: "0 0 100 100", "aria-hidden": "true" });
    s.appendChild(SB.svg("path", { d: "M50 4 L90 27 L90 73 L50 96 L10 73 L10 27 Z", "class": "hb-out" }));
    s.appendChild(SB.svg("path", { d: "M50 14 L81 32 L81 68 L50 86 L19 68 L19 32 Z", "class": "hb-in" }));
    box.appendChild(s);
    box.appendChild(el("b", "", letter));
    return box;
  }

  // ---------------------------------------------------------------- каркас

  function screen(cls) {
    app.innerHTML = "";
    window.scrollTo(0, 0);
    var box = el("div", "screen " + (cls || ""));
    app.appendChild(box);
    return box;
  }

  function tabbar(hidden) {
    var bar = document.getElementById("tabbar");
    bar.classList.toggle("hidden", !!hidden);
    document.body.classList.toggle("with-tabs", !hidden);
    if (hidden) return;
    bar.innerHTML = "";
    var open = D.hw.filter(function (h) { return !h[5] && !(marks[h[0]] === 1); }).length;
    [["home", "home", t("sTabHome")], ["tasks", "checkbox", t("sTabTasks")], ["practice", "target", t("sTabPractice")],
     ["progress", "route", t("sTabProgress")]].forEach(function (x) {
      var b = el("button", "tab" + (tab === x[0] ? " active" : ""));
      b.type = "button";
      b.appendChild(SB.icon(x[1]));
      b.appendChild(el("span", "tab-label", x[2]));
      if (x[0] === "tasks" && open) b.appendChild(el("span", "tab-dot", String(open)));
      b.addEventListener("click", function () { if (x[0] !== tab) go(x[0]); });
      bar.appendChild(b);
    });
  }

  function go(name, dir) {
    if (name !== tab) SB.haptic("select");
    tab = name;
    SB.transition(dir || "tab", function () {
      tabbar(false);
      if (name === "tasks") tasksTab();
      else if (name === "practice") practiceTab();
      else if (name === "progress") progressTab();
      else homeTab();
    });
    SB.setBack(name === "home" ? null : function () { go("home", "pop"); });
    saveButton();
  }

  // Кнопка Telegram «Сохранить (N)» — пока есть неотправленные уроки или отметки
  function saveButton() {
    var n = pendingCount();
    SB.setSave(t("sSave", { n: n }), sendAll, n > 0);
  }

  function sendAll() {
    if (!pendingCount()) return;
    var payload = { v: 1, t: "stu", u: SB.uuid(), r: queue.slice(0, QUEUE_MAX),
                    h: Object.keys(marks).map(function (k) { return [+k, marks[k]]; }) };
    if (demo) { SB.toast(t("sDemo"), true); return; }
    SB.haptic("success");
    if (SB.send(payload) && !SB.api()) { queue = []; marks = {}; persist(); }
  }

  // ---------------------------------------------------------------- главная

  function homeTab() {
    var box = screen("s-home");
    var brand = el("div", "brand");
    brand.appendChild(SB.logo());
    brand.appendChild(el("span", "", D.cn || t("sTitle")));
    box.appendChild(brand);
    box.appendChild(el("h1", "s-hello", D.me[1]));
    if (demo) box.appendChild(el("p", "hint", t("sDemo")));
    box.appendChild(rankPanel());

    // сейчас: ближайшее задание и следующий урок
    var nowBox = el("div", "s-now");
    var todo = openTasks()[0];
    if (todo) nowBox.appendChild(taskRow(todo, true));
    var next = nextLesson();
    if (next) {
      var c = el("button", "s-next");
      c.type = "button";
      var ic = el("span", "s-next-ic");
      ic.appendChild(SB.icon("target"));
      c.appendChild(ic);
      var tx = el("span", "grow");
      tx.appendChild(el("b", "", t("sContinue")));
      tx.appendChild(el("small", "", next.label));
      c.appendChild(tx);
      c.appendChild(SB.icon("chevron"));
      c.addEventListener("click", function () { startLesson(next.g, next.n, next.title); });
      nowBox.appendChild(c);
    }
    if (nowBox.children.length) {
      box.appendChild(el("h2", "", t("sNow")));
      box.appendChild(nowBox);
    }
    if (pendingCount()) box.appendChild(pendingBar());

    box.appendChild(el("h2", "", t("sGroups")));
    D.g.forEach(function (g) { box.appendChild(groupRow(g)); });
  }

  function rankPanel() {
    var xp = D.xp[0], idx = D.rk[0], floor = D.rk[1], next = D.rk[2];
    var p = el("div", "rank-panel");
    var top = el("div", "rank-top");
    top.appendChild(hexBadge(RANKS[idx], idx === 5 ? "s" : ""));
    var right = el("div", "grow");
    right.appendChild(el("div", "rank-name", t("sRank", { r: RANKS[idx] })));
    var pts = el("div", "rank-xp");
    var num = el("b", "", "0");
    pts.appendChild(num);
    pts.appendChild(el("span", "", " " + t("sPoints", { n: "" }).trim()));
    right.appendChild(pts);
    SB.countUp(num, xp);
    var bar = el("div", "rank-bar");
    var fill = el("i");
    bar.appendChild(fill);
    right.appendChild(bar);
    right.appendChild(el("small", "rank-next", next ? t("sToNext", { r: RANKS[idx + 1], n: next - xp }) : t("sTop")));
    setTimeout(function () { fill.style.width = (next ? Math.min(100, 100 * (xp - floor) / (next - floor)) : 100) + "%"; }, 120);
    top.appendChild(right);
    p.appendChild(top);

    var week = el("div", "rank-week");
    var cells = el("div", "week-cells");
    var today = SB.parseISO(D.today);
    (D.wa || "0000000").split("").forEach(function (c, i) {
      var day = SB.addDays(today, i - 6);
      var cell = el("span", "wcell" + (c === "1" ? " on" : "") + (i === 6 ? " today" : ""));
      cell.appendChild(el("i"));
      cell.appendChild(el("small", "", SB.weekday(day)));
      cells.appendChild(cell);
    });
    week.appendChild(cells);
    var info = el("div", "rank-info");
    info.appendChild(el("span", "", D.sk ? t("sStreak", { n: D.sk, w: SB.plural(D.sk, [t("day1"), t("day2"), t("day5")]) }) : t("sNoStreak")));
    info.appendChild(el("span", "", t("sToday", { n: D.td[0], cap: D.td[1] })));
    week.appendChild(info);
    p.appendChild(week);
    return p;
  }

  function pendingBar() {
    var b = el("div", "pending-bar");
    b.appendChild(SB.icon("send"));
    b.appendChild(el("span", "grow", t("sPending", { r: queue.length, h: Object.keys(marks).length })));
    b.appendChild(btn("small-btn", t("sSendNow"), sendAll));
    return b;
  }

  function groupRow(g) {
    var r = el("div", "s-group");
    var head = el("div", "s-group-head");
    var tx = el("div", "grow");
    tx.appendChild(el("b", "", g.sj));
    tx.appendChild(el("small", "", g.n + (g.tn ? " — " + t("sTeacher", { n: g.tn }) : "")));
    head.appendChild(tx);
    var st = (g.stg || []).filter(function (s) { return s[0] === g.cs[0]; })[0];
    if (st) head.appendChild(el("span", "s-station", st[1]));
    r.appendChild(head);
    var meta = el("div", "meta");
    if (g.wkn) meta.appendChild(el("span", "mini-chip", g.wkt ? t("sWeekOf", { n: g.wkn, t: g.wkt }) : t("sWeekN", { n: g.wkn })));
    var dx = daysTo(g.exd);
    if (dx !== null && dx >= 0) meta.appendChild(it("span", "mini-chip" + (dx <= 7 ? " warn" : ""), "cap",
                                                    dx === 0 ? t("sExamToday") : t("sExamIn", { n: dx })));
    if (g.topic) meta.appendChild(el("span", "mini-chip", t("sTopicNow", { t: g.topic })));
    if (meta.children.length) r.appendChild(meta);
    if (g.wkt) {
      var segs = el("div", "s-weeks");
      for (var i = 1; i <= g.wkt; i++) segs.appendChild(el("i", i < g.wkn ? "on" : i === g.wkn ? "now" : ""));
      r.appendChild(segs);
    }
    return r;
  }

  // ---------------------------------------------------------------- задания

  function isDone(h) { return marks[h[0]] !== undefined ? marks[h[0]] === 1 : h[5] === 1; }
  function openTasks() {
    return D.hw.filter(function (h) { return !isDone(h); }).sort(function (a, b) {
      return (a[3] || "9999") < (b[3] || "9999") ? -1 : 1;
    });
  }

  function dueChip(h) {
    if (!h[3]) return el("span", "due", t("sNoDue"));
    var d = daysTo(h[3]);
    if (d < 0 && !isDone(h)) return el("span", "due late", t("sOverdue") + " · " + dm(h[3]));
    if (d === 0) return el("span", "due soon", t("sDueToday"));
    if (d === 1) return el("span", "due soon", t("sDueTomorrow"));
    return el("span", "due", t("sDue", { d: dm(h[3]) }));
  }

  function taskRow(h, compact) {
    var g = group(h[1]);
    var row = el("div", "task" + (isDone(h) ? " done" : ""));
    var mark = el("button", "task-mark");
    mark.type = "button";
    mark.setAttribute("aria-label", t("sMarkDone"));
    mark.appendChild(SB.icon("check"));
    mark.addEventListener("click", function () {
      var now = isDone(h) ? 0 : 1;
      if (now === h[5]) delete marks[h[0]]; else marks[h[0]] = now;
      persist();
      SB.haptic(now ? "success" : "select");
      row.classList.toggle("done", now === 1);
      if (now) SB.bump(mark);
      saveButton();
      tabbar(false);
    });
    row.appendChild(mark);
    var body = el("div", "grow");
    var top = el("div", "task-top");
    top.appendChild(el("span", "task-subj", g ? g.sj : ""));
    top.appendChild(dueChip(h));
    body.appendChild(top);
    body.appendChild(el("p", "task-text" + (compact ? " clamp" : ""), h[2]));
    if (h[4] && !compact) {
      var q = h[4].split("/");
      body.appendChild(btn("small-btn", t("sQuiz"), function () { startLesson(groupBySubject(q[0]), +q[2], null, q[1]); }, "target"));
    }
    if (compact) {
      row.classList.add("link-row");
      body.addEventListener("click", function () { go("tasks", "push"); });
    }
    row.appendChild(body);
    return row;
  }
  function groupBySubject(sc) { return D.g.filter(function (g) { return g.sc === sc; })[0] || D.g[0]; }

  function tasksTab() {
    var box = screen("s-tasks");
    box.appendChild(el("h1", "", t("sTabTasks")));
    if (!D.hw.length) { box.appendChild(el("div", "empty-state", t("sTasksEmpty"))); return; }
    var open = openTasks(), done = D.hw.filter(isDone);
    if (open.length) {
      box.appendChild(el("h2", "", t("sTodo") + " · " + open.length));
      open.forEach(function (h) { box.appendChild(taskRow(h)); });
    }
    if (done.length) {
      box.appendChild(el("h2", "", t("sDone")));
      done.forEach(function (h) { box.appendChild(taskRow(h)); });
    }
    box.appendChild(el("p", "hint", t("sSaveHint")));
  }

  // ---------------------------------------------------------------- практика

  function bankKey(g) { return g.sc + "/" + (g.sc === "math" ? g.cs[1] : g.cs[1]); }

  function loadBank(g, done) {
    var key = bankKey(g);
    if (banks[key]) return done(banks[key]);
    if (g.sc === "math") {
      var grade = SBMath.grade(g.cs[1]);
      banks[key] = grade ? { title: g.sj, sets: SBMath.sets(grade, SB.lang()).map(function (s) { return { n: s[0], t: s[1], count: s[2] }; }),
                             gen: grade } : { sets: [] };
      return done(banks[key]);
    }
    if (g.sc !== "en" || !g.cs[1]) { banks[key] = { sets: [] }; return done(banks[key]); }
    fetch("../content/en/" + g.cs[1] + ".json", { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (data) {
      data.sets.forEach(function (s) { s.count = s.items.length; });
      banks[key] = data;
      done(data);
    }).catch(function () { banks[key] = null; done(null); });
  }

  function nextLesson() {
    var out = null;
    D.g.some(function (g) {
      var key = bankKey(g), bank = banks[key];
      if (!bank || !bank.sets || !bank.sets.length) return false;
      var s = bank.sets.filter(function (x) { return !D.pr[key + "/" + x.n]; })[0] || bank.sets[0];
      out = { g: g, n: s.n, title: s.t, label: g.sj + " — " + s.t };
      return true;
    });
    return out;
  }

  function practiceTab() {
    var box = screen("s-practice");
    box.appendChild(el("h1", "", t("sTabPractice")));
    if (pendingCount()) box.appendChild(pendingBar());
    D.g.forEach(function (g) {
      var sec = el("section", "lesson-group");
      var head = el("div", "lesson-head");
      head.appendChild(el("b", "", g.sj));
      var st = (g.stg || []).filter(function (s) { return s[0] === g.cs[0]; })[0];
      head.appendChild(el("small", "", st ? t("sStage", { s: st[1] }) : g.n));
      sec.appendChild(head);
      var list = el("div", "lesson-list");
      list.appendChild(el("div", "skeleton"));
      sec.appendChild(list);
      box.appendChild(sec);
      loadBank(g, function (bank) {
        list.innerHTML = "";
        if (bank === null) { list.appendChild(el("div", "error-box", t("sLoadFail"))); return; }
        if (!bank.sets.length) { list.appendChild(el("div", "empty-state", t("sNoContent"))); return; }
        bank.sets.forEach(function (s, i) { list.appendChild(lessonRow(g, s, i)); });
        if (bank.gen) list.appendChild(el("p", "hint", t("sMathNote")));
      });
    });
  }

  function lessonRow(g, s, i) {
    var code = bankKey(g) + "/" + s.n;
    var best = D.pr[code];
    var done = queue.filter(function (r) { return r[0] === code; }).map(function (r) { return Math.round(100 * r[2] / r[1]); });
    var pct = Math.max.apply(null, [best ? best[0] : -1].concat(done));
    var row = el("button", "lesson" + (pct >= 0 ? " passed" : ""));
    row.type = "button";
    var num = el("span", "lesson-num", String(i + 1));
    row.appendChild(num);
    var tx = el("span", "grow");
    tx.appendChild(el("b", "", s.t));
    tx.appendChild(el("small", "", t("sItems", { n: s.count }) + " · " + (pct >= 0 ? t("sBest", { p: pct }) : t("sNew"))));
    row.appendChild(tx);
    if (pct >= 0) {
      var ring = SB.ring(pct, 34, 4, "lesson-ring");
      row.appendChild(ring);
    } else row.appendChild(SB.icon("chevron"));
    row.addEventListener("click", function () { startLesson(g, s.n, s.t); });
    return row;
  }

  // ---------------------------------------------------------------- урок

  var L = null;   // текущий урок

  function startLesson(g, n, title, stage) {
    if (queue.length >= QUEUE_MAX) { SB.toast(t("sQueueFull"), true); return; }
    var proceed = function (bank) {
      if (!bank || !bank.sets) { SB.toast(t("sLoadFail"), true); return; }
      var set = bank.sets.filter(function (s) { return s.n === n; })[0];
      if (!set) { SB.toast(t("sNoContent"), true); return; }
      var items = bank.gen ? SBMath.make(bank.gen, n, SB.lang()) : shuffle(set.items).slice(0, 10);
      L = { g: g, code: bankKey(g) + "/" + n, title: title || set.t, items: items, i: 0, ok: 0, answer: null, checked: false };
      SB.setSave(t("save"), function () {}, false);
      SB.setBack(quitLesson);
      SB.transition("push", function () { tabbar(true); renderItem(); });
    };
    if (stage && stage !== g.cs[1]) {
      // задание учителя к другой станции (редко): грузим нужный набор
      var g2 = { sc: g.sc, cs: [0, stage], sj: g.sj };
      return loadBank(g2, proceed);
    }
    loadBank(g, proceed);
  }

  function quitLesson() {
    if (!L || L.i === 0) return endLesson();
    SB.confirm(t("sQuit"), function (ok) { if (ok) endLesson(); });
  }
  function endLesson() { L = null; go("practice", "pop"); }

  function renderItem() {
    var item = L.items[L.i];
    L.answer = null; L.checked = false;
    var box = screen("lesson-screen");
    var top = el("div", "lesson-top");
    top.appendChild(btn("icon-btn quiet", "", quitLesson, "close"));
    var prog = el("div", "progress");
    var fill = el("span");
    fill.style.width = (100 * L.i / L.items.length) + "%";
    prog.appendChild(fill);
    top.appendChild(prog);
    top.appendChild(el("small", "lesson-count", (L.i + 1) + "/" + L.items.length));
    box.appendChild(top);
    requestAnimationFrame(function () { fill.style.width = (100 * (L.i + 0.35) / L.items.length) + "%"; });

    var body = el("div", "lesson-body");
    var kindText = { ch: "sChoose", gap: item.num ? "sTypeNum" : "sType", ord: "sOrder", mean: "sMean", pair: "sPairs" }[item.k];
    body.appendChild(el("div", "lesson-kind", t(kindText)));
    var render = { ch: renderChoice, mean: renderChoice, gap: renderGap, ord: renderOrder, pair: renderPairs }[item.k];
    render(body, item);
    box.appendChild(body);

    var foot = el("div", "lesson-foot");
    var fb = el("div", "feedback hidden");
    foot.appendChild(fb);
    var action = btn("btn", t("sCheck"), function () { L.checked ? nextItem() : check(item, fb, action); });
    action.disabled = item.k !== "pair";
    if (item.k === "pair") action.classList.add("hidden");
    L.action = action;
    foot.appendChild(action);
    box.appendChild(foot);
  }

  function ready(on) { if (L.action) L.action.disabled = !on; }

  function renderChoice(body, item) {
    if (item.k === "mean") body.appendChild(el("div", "lesson-word", item.w));
    else body.appendChild(el("div", "lesson-q", item.q));
    var order = shuffle(item.o.map(function (o, i) { return i; }));
    var list = el("div", "opts");
    order.forEach(function (i) {
      var b = btn("opt", tr(item.o[i]), function () {
        if (L.checked) return;
        Array.prototype.forEach.call(list.children, function (x) { x.classList.remove("sel"); });
        b.classList.add("sel");
        L.answer = i;
        SB.haptic("select");
        ready(true);
      });
      b.dataset.i = i;
      list.appendChild(b);
    });
    body.appendChild(list);
  }

  function renderGap(body, item) {
    var q = el("div", "lesson-q");
    var parts = item.q.split("___");
    q.appendChild(document.createTextNode(parts[0]));
    var input = el("input", "gap-input");
    input.type = "text";
    input.autocomplete = "off";
    input.setAttribute("autocapitalize", "off");
    input.setAttribute("spellcheck", "false");
    if (item.num) input.setAttribute("inputmode", "decimal");
    input.setAttribute("aria-label", t("sAnswer"));
    input.addEventListener("input", function () { L.answer = input.value; ready(norm(input.value).length > 0); });
    input.addEventListener("keydown", function (e) { if (e.key === "Enter" && L.action && !L.action.disabled) L.action.click(); });
    if (parts.length > 1) { q.appendChild(input); q.appendChild(document.createTextNode(parts.slice(1).join("___"))); }
    body.appendChild(q);
    if (parts.length === 1) { input.classList.add("wide"); body.appendChild(input); }
    if (item.h) body.appendChild(el("p", "hint", "(" + item.h + ")"));
    setTimeout(function () { try { input.focus(); } catch (e) { /* клавиатура откроется по нажатию */ } }, 350);
    L.input = input;
  }

  function renderOrder(body, item) {
    var words = item.a.split(" ");
    var tiles = shuffle(words.concat(item.x || []));
    var line = el("div", "order-line");
    var bank = el("div", "order-bank");
    var picked = [];
    var sync = function () {
      L.answer = picked.map(function (b) { return b.textContent; }).join(" ");
      ready(picked.length > 0);
    };
    tiles.forEach(function (w) {
      var b = btn("tile", w, function () {
        if (L.checked) return;
        SB.haptic("select");
        if (b.parentNode === bank) { line.appendChild(b); picked.push(b); }
        else { bank.appendChild(b); picked.splice(picked.indexOf(b), 1); }
        sync();
      });
      bank.appendChild(b);
    });
    body.appendChild(line);
    body.appendChild(bank);
  }

  function renderPairs(body, item) {
    var left = el("div", "pair-col"), right = el("div", "pair-col");
    var pairs = item.p, done = 0, mistakes = 0, chosen = null;
    shuffle(pairs.map(function (p, i) { return i; })).forEach(function (i) {
      var b = btn("tile pair-l", pairs[i][0], function () { choose(b, "l"); });
      b.dataset.i = i; left.appendChild(b);
    });
    shuffle(pairs.map(function (p, i) { return i; })).forEach(function (i) {
      var b = btn("tile pair-r", tr(pairs[i][1]), function () { choose(b, "r"); });
      b.dataset.i = i; right.appendChild(b);
    });
    function choose(b, side) {
      if (b.classList.contains("matched")) return;
      if (!chosen || chosen.side === side) {
        if (chosen) chosen.b.classList.remove("sel");
        chosen = { b: b, side: side }; b.classList.add("sel"); SB.haptic("select"); return;
      }
      var a = chosen.b;
      chosen = null;
      a.classList.remove("sel");
      if (a.dataset.i === b.dataset.i) {
        a.classList.add("matched"); b.classList.add("matched"); SB.haptic("success"); done++;
        if (done === pairs.length) {
          L.answer = mistakes;
          var fb = document.querySelector(".feedback");
          L.action.classList.remove("hidden");
          check(item, fb, L.action);
        }
      } else {
        mistakes++; SB.haptic("error");
        [a, b].forEach(function (x) { x.classList.add("wrong"); setTimeout(function () { x.classList.remove("wrong"); }, 400); });
      }
    }
    var grid = el("div", "pairs");
    grid.appendChild(left); grid.appendChild(right);
    body.appendChild(grid);
  }

  function check(item, fb, action) {
    var right, shown;
    if (item.k === "ch" || item.k === "mean") {
      right = L.answer === item.a;
      shown = tr(item.o[item.a]);
      Array.prototype.forEach.call(document.querySelectorAll(".opt"), function (b) {
        if (+b.dataset.i === item.a) b.classList.add("right");
        else if (b.classList.contains("sel")) b.classList.add("wrong");
      });
    } else if (item.k === "gap") {
      right = item.a.some(function (a) { return norm(a) === norm(L.answer || ""); });
      shown = item.a[0];
      if (L.input) { L.input.disabled = true; L.input.classList.add(right ? "right" : "wrong"); }
    } else if (item.k === "ord") {
      right = norm(L.answer || "") === norm(item.a);
      shown = item.a;
      var line = document.querySelector(".order-line");
      if (line) line.classList.add(right ? "right" : "wrong");
    } else {
      right = L.answer === 0;       // пары: верно, если без единой ошибки
      shown = null;
    }
    L.checked = true;
    if (right) L.ok++;
    SB.haptic(right ? "success" : "error");
    fb.className = "feedback " + (right ? "ok" : "bad");
    fb.innerHTML = "";
    fb.appendChild(SB.icon(right ? "checkCircle" : "alert"));
    fb.appendChild(el("span", "", right ? t("sRight") : shown ? t("sWrongIs", { a: shown }) : t("sPairs")));
    action.textContent = L.i + 1 < L.items.length ? t("sNext") : t("sFinish");
    action.disabled = false;
    var fill = document.querySelector(".lesson-top .progress > span");
    if (fill) fill.style.width = (100 * (L.i + 1) / L.items.length) + "%";
  }

  function nextItem() {
    L.i++;
    if (L.i < L.items.length) {
      SB.transition("push", renderItem);
      return;
    }
    var result = [L.code, L.items.length, L.ok];
    queue.push(result);
    persist();
    SB.transition("push", function () { resultScreen(result); });
  }

  function resultScreen(r) {
    var box = screen("lesson-result");
    var pct = Math.round(100 * r[2] / r[1]);
    var ring = SB.ring(pct, 168, 10, "result-ring");
    var mid = el("span", "ring-mid");
    mid.appendChild(el("b", "", t("sResult", { ok: r[2], n: r[1] })));
    mid.appendChild(el("small", "", t("sResultSub")));
    ring.appendChild(mid);
    box.appendChild(ring);
    box.appendChild(el("h1", "center", L.title));
    var left = Math.max(0, D.td[1] - D.td[0] - (queuedXp() - lessonXp(r[1], r[2])));
    var est = Math.min(lessonXp(r[1], r[2]), left);
    box.appendChild(el("p", "result-xp", t("sXpEst", { n: est }) + (est < lessonXp(r[1], r[2]) ? " — " + t("sXpCap") : "")));
    var row = el("div", "btn-row column");
    row.appendChild(btn("btn", t("sSaveResult"), sendAll));
    row.appendChild(btn("btn ghost", t("sMore"), function () { L = null; go("practice", "pop"); }));
    box.appendChild(row);
    SB.setBack(function () { L = null; go("practice", "pop"); });
    saveButton();
    if (r[2] === r[1]) SB.haptic("success");
  }

  // ---------------------------------------------------------------- прогресс

  function progressTab() {
    var box = screen("s-progress");
    box.appendChild(el("h1", "", t("sTabProgress")));
    var parts = el("p", "hint", t("sXpParts", { p: D.xp[1], h: D.xp[2], r: D.xp[3], s: D.xp[4] }));
    box.appendChild(parts);
    D.g.forEach(function (g) {
      box.appendChild(el("h2", "", g.sj + " — " + g.n));
      if (g.stg && g.stg.length) box.appendChild(stationMap(g));
      box.appendChild(reportCard(g));
      box.appendChild(levelCard(g));
      if (g.cr && g.cr.length) box.appendChild(skillsCard(g));
      if (g.tp && (g.tp[2][0] || g.tp[2][1])) box.appendChild(topicsCard(g));
    });
  }

  function stationMap(g) {
    var c = el("div", "card st-map");
    c.appendChild(el("h3", "ctitle", t("sMap")));
    var idx = -1;
    g.stg.forEach(function (s, i) { if (s[0] === g.cs[0]) idx = i; });
    var cur = idx >= 0 ? g.stg[idx] : null;
    // своя ветка: детские станции — только пока ученик на них; CEFR и IELTS — обе, пока путь не выбран
    var show = g.stg.filter(function (s) {
      if (!cur) return true;
      if (s[4] === "k") return cur[4] === "k";
      if (s[4] === "c") return cur[4] !== "i";
      if (s[4] === "i") return cur[4] !== "c";
      return true;
    });
    var list = el("ol", "st-list");
    show.forEach(function (s) {
      var i = g.stg.indexOf(s);
      var state = i < idx ? "done" : i === idx ? "now" : "next";
      var li = el("li", "st " + state);
      var mark = el("span", "st-mark");
      if (state === "done") mark.appendChild(SB.icon("check"));
      li.appendChild(mark);
      var tx = el("span", "grow");
      tx.appendChild(el("b", "", s[1]));
      if (state === "now") tx.appendChild(el("small", "", t("sNow2") + (s[3] ? " — " + s[3] : "")));
      else if (s[3] && state === "next") tx.appendChild(el("small", "", s[3]));
      li.appendChild(tx);
      list.appendChild(li);
    });
    c.appendChild(list);
    return c;
  }

  function reportCard(g) {
    var c = el("div", "card");
    var head = el("div", "card-head");
    head.appendChild(el("h3", "ctitle", t("sReport")));
    if (g.rep) head.appendChild(el("small", "hint", t("sWeekRep", { d: dm(g.rep[0]) })));
    c.appendChild(head);
    if (!g.rep) { c.appendChild(el("p", "hint", t("sNoReport"))); return c; }
    if (g.rep[3]) c.appendChild(it("div", "star-line", "starFill", t("sStar")));
    g.rep[1].forEach(function (a) {
      var m = el("div", "metric");
      var tx = el("div", "grow");
      tx.appendChild(el("b", "", a[0]));
      tx.appendChild(el("small", "", a[2]));
      m.appendChild(tx);
      var seg = el("span", "seg3 seg4");
      for (var i = 0; i < 4; i++) seg.appendChild(el("i", i <= a[1] ? "on l" + a[1] : ""));
      m.appendChild(seg);
      c.appendChild(m);
    });
    if (g.rep[4]) c.appendChild(it("p", "goal-line", "flag", t("sGoal", { g: g.rep[4] })));
    if (g.rep[2]) {
      var q = el("blockquote", "teacher-note");
      q.appendChild(el("small", "", t("sComment")));
      q.appendChild(el("p", "", g.rep[2]));
      c.appendChild(q);
    }
    return c;
  }

  function levelCard(g) {
    var c = el("div", "card");
    c.appendChild(el("h3", "ctitle", t("sLevel")));
    var cols = el("div", "cols");
    (g.hist || "").split("").forEach(function (ch, i, all) {
      var col = el("div", "col" + (i === all.length - 1 ? " now" : "") + (ch === "-" ? " none" : ""));
      var bar = el("i");
      bar.style.height = "0%";
      col.appendChild(bar);
      col.appendChild(el("small", "", ch === "-" ? "—" : Math.round(+ch / 9 * 100) + "%"));
      cols.appendChild(col);
      setTimeout(function () { bar.style.height = ch === "-" ? "12%" : Math.max(8, +ch / 9 * 100) + "%"; }, 80 + i * 40);
    });
    c.appendChild(cols);
    return c;
  }

  function skillsCard(g) {
    var c = el("div", "card");
    var head = el("div", "card-head");
    head.appendChild(el("h3", "ctitle", t("sSkills")));
    if (g.cro) head.appendChild(el("small", "hint", t("sSkillsOn", { d: dm(g.cro) })));
    c.appendChild(head);
    if (!g.cr.some(function (x) { return x[1]; })) { c.appendChild(el("p", "hint", t("sNoSkills"))); return c; }
    c.appendChild(SB.radar(g.cr.map(function (x) { return x[0].split(" · ")[0]; }), g.cr.map(function (x) { return x[1]; }),
                           g.cr.map(function (x) { return x[2]; })));
    return c;
  }

  function topicsCard(g) {
    var c = el("div", "card");
    c.appendChild(el("h3", "ctitle", t("sTopics")));
    [[0, "learned", "sLearned", "checkCircle"], [1, "unclear", "sUnclear", "repeat"]].forEach(function (x) {
      if (!g.tp[x[0]].length) return;
      var grp = el("div", "topic-group");
      var h = it("h4", x[1], x[3], t(x[2]) + " ");
      h.appendChild(el("small", "", String(g.tp[2][x[0]])));
      grp.appendChild(h);
      var chips = el("div", "kchips");
      g.tp[x[0]].forEach(function (title) { chips.appendChild(el("span", "kchip " + x[1], title)); });
      grp.appendChild(chips);
      c.appendChild(grp);
    });
    return c;
  }

  // ---------------------------------------------------------------- запуск

  SB.load(DEMO, function (d, isDemo, again) {
    D = d;
    D.g = D.g || []; D.hw = D.hw || []; D.pr = D.pr || {}; D.xp = D.xp || [0, 0, 0, 0, 0];
    D.rk = D.rk || [0, 0, 200]; D.td = D.td || [0, 150];
    demo = isDemo;
    SB.demoMode = isDemo;
    if (again) {                        // после сохранения: свежие очки и задания, тот же экран
      queue = []; marks = {}; persist(); L = null;
      return go(tab, "none");
    }
    var saved = SB.draftGet(storeKey());
    if (saved) {
      queue = (saved.q || []).slice(0, QUEUE_MAX);
      var ids = D.hw.map(function (h) { return h[0]; });
      Object.keys(saved.m || {}).forEach(function (k) {
        var h = D.hw.filter(function (x) { return x[0] === +k; })[0];
        if (h && ids.indexOf(+k) >= 0 && h[5] !== saved.m[k]) marks[k] = saved.m[k];
      });
    }
    document.title = t("sTitle");
    if (!SB.api()) SB.splash(D.cn || t("sTitle"), t("sTitle"));
    // наборы уроков грузим сразу: на главной появится «Продолжить практику»
    var pending = D.g.length;
    if (!pending) return go("home", "none");
    var first = true;
    D.g.forEach(function (g) {
      loadBank(g, function () {
        pending--;
        if (first && pending === 0) { first = false; if (tab === "home") go("home", "none"); }
      });
    });
    var startTab = (/[?&]tab=(\w+)/.exec(location.search) || [])[1];
    go(["home", "tasks", "practice", "progress"].indexOf(startTab) >= 0 ? startTab : "home", "none");
  }, { view: "student" });
})();
