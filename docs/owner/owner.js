/*
 * Приложение руководителя (владелец, менеджер).
 * Когда приложение связано с ботом: вкладки Обзор · Ученики · Группы · Люди · Ещё, все настройки здесь
 * («Люди» — кто учитель, саппорт, менеджер; открывается и кнопкой «Настроить роли» в чате).
 * Запасной режим (связи нет): данные в ссылке кнопки, вкладки Обзор · Учителя · Группы · Станции.
 * Владелец видит только итоги: имена учеников — имя и первая буква фамилии.
 */
(function () {
  "use strict";

  var el = SB.el, t = SB.t;
  var app = document.getElementById("app");
  var D, demo = false, tab = "home", gFilter = "all", teacherFilter = null;

  // поля группы в ссылке
  var G = { id: 0, name: 1, tIdx: 2, sc: 3, sj: 4, stage: 5, n: 6, done: 7, lvl: 8, prev: 9, hints: 10,
            exd: 11, wkn: 12, wkt: 13, stars: 14, skills: 15 };

  function mondayISO(back) {
    var d = new Date(), wd = (d.getDay() + 6) % 7;
    return SB.iso(SB.addDays(d, -wd - 7 * back));
  }
  var DEMO = {
    v: 2, f: "owner", lang: "ru", today: SB.localDate(), wk: mondayISO(0), center: "Учебный центр", att: false,
    k: [96, 81, 8, 5],
    t: [[1, "Дилноза А.", 0], [2, "Бахтиёр Р.", 0], [3, "Гульнора С.", 0], [4, "Сардор К.", 0], [5, "Саида К.", 1]],
    g: [[1, "10-А", 0, "en", "Английский", "Курс A1", 14, 14, 7, 6, 1, SB.iso(SB.addDays(new Date(), 5)), 7, 8, 2, 74],
        [2, "Kids-2", 0, "en", "Английский", "Roundup 3", 11, 6, 6, 6, 2, "", 9, 0, 1, 61],
        [3, "11-Б", 1, "en", "Английский", "Курс B1", 12, 12, 8, 7, 0, SB.iso(SB.addDays(new Date(), 30)), 4, 8, 3, 80],
        [4, "IELTS-1", 1, "en", "Английский", "IELTS", 9, 3, 6, 7, 3, "", 6, 0, 0, 68],
        [5, "М-5", 2, "math", "Математика", "5 класс", 13, 13, 5, 4, 1, "", 11, 0, 1, 66],
        [6, "М-8", 2, "math", "Математика", "8 класс", 12, 9, 6, 6, 0, "", 3, 0, 0, -1],
        [7, "Рус-1", 3, "ru", "Русский", "", 15, 0, -1, 5, 0, "", 5, 0, 0, -1],
        [8, "Kor-1", 3, "ko", "Корейский", "", 10, 7, 5, 5, 1, "", 2, 0, 0, 58]],
    hist: [[mondayISO(7), 70, 96], [mondayISO(6), 82, 96], [mondayISO(5), 88, 96], [mondayISO(4), 79, 96],
           [mondayISO(3), 91, 96], [mondayISO(2), 93, 96], [mondayISO(1), 95, 96], [mondayISO(0), 64, 96]],
    grades: [40, 160, 310, 230],
    dist: [["Английский", [["Starter", 0, "Для детей"], ["Roundup 1", 3, "Для детей"], ["Roundup 2", 5, "Для детей"],
                           ["Roundup 3", 11, "Для детей"], ["Roundup 4", 2, "Для детей"], ["Курс A1", 14, "Общий английский"],
                           ["Курс A2", 4, "Общий английский"], ["Курс B1", 12, "Общий английский"], ["Курс B2", 3, "Общий английский"],
                           ["Pre-IELTS", 2, "Экзамен IELTS"], ["IELTS", 9, "Экзамен IELTS"]]],
           ["Математика", [["4 класс", 2, "1–4 класс"], ["5 класс", 13, "5–8 класс"], ["8 класс", 12, "5–8 класс"]]]],
    risk: [["Жасур А.", "10-А", "Риск не сдать экзамен", "уровень 45% при проходном 60%"],
           ["Нигора Х.", "IELTS-1", "Резкий спад: говорение", "было 2,5, стало 1"],
           ["Ислом М.", "Kids-2", "Домашка проседает", "недели: 09.11–14.11, 16.11–21.11"]],
    good: [["Севара О.", "11-Б", "Похвалите", "средний балл растёт 3 недели подряд"],
           ["Мадина Ю.", "10-А", "★ Звезда недели", ""]]
  };

  SB.addTexts({
    ru: {
      oTitle: "Панель центра", oOverview: "Обзор", oTeachers: "Учителя", oGroups: "Группы", oStations: "Станции",
      oCenter: "Панель центра", oWeek: "Неделя {w}", oReports: "отчёты недели",
      oStudents: "учеников", oConsent: "с согласием", oGroupsK: "групп", oTeachersK: "учителей",
      oActions: "Команды боту", oRemind: "Напомнить учителям", oRemindSub: "у кого есть незаполненные отчёты",
      oRemindAsk: "Отправить напоминание учителям, у которых не заполнены отчёты этой недели?",
      oExport: "Выгрузить отчёты в Excel", oExportSub: "эта и прошлая неделя: все ученики, оценки, цели, комментарии",
      oSummary: "Сводка в чат", oSummarySub: "отчёты, оценки, экзамены", oBackup: "Бэкап сейчас", oBackupSub: "в закрытый канал",
      oByWeeks: "Отчёты по неделям, %", oGrades: "Оценки недели", oInflated: "Почти все ответы «отлично» — возможно, оценки завышены",
      oExams: "Экзамены скоро", oNoExams: "В ближайшие 3 недели экзаменов нет", oInDays: "через {n} дн.", oToday: "сегодня",
      oHelp: "Кому нужна помощь", oPraise: "Кого похвалить", oNobody: "Пока никого",
      oFilled: "{d} из {n}", oLevel: "уровень", oSkills: "навыки {v}/10", oSupport: "саппорт · все группы", oNoTeacher: "без учителя", oHints: "подсказок: {n}",
      fAll: "Все", fBehind: "Отстают", fExams: "Экзамены", fHints: "Подсказки",
      oAllGroups: "Все группы", oOnStation: "учеников на станциях", oNoMap: "Нет предметов с картой станций",
      oDataAt: "Данные на момент нажатия кнопки. Чтобы обновить — «🔄 Обновить» в чате.",
      oDemo: "Демо: все имена и цифры выдуманы", oStars: "★ {n}", oWeekOf: "нед. {n}/{t}", oWeekN: "нед. {n}",
      g0: "слабо", g1: "так себе", g2: "хорошо", g3: "отлично", oTeacherGroups: "Группы учителя {n}",
      oMore: "Ещё", oStudentsTab: "Ученики", oAddGroup: "Группа", oAddTeacher: "Учитель",
      oDataAt2: "Данные обновляются сами после каждого сохранения.",
      pPeople: "Люди", pLead: "Руководство", pOwner: "Владелец", pManager: "Менеджер", pYou: "Вы", pNone: "не назначен",
      pLeadFoot: "Владелец задан в настройках бота на компьютере (config.ini). Менеджер работает в приложении наравне с владельцем, но не назначает менеджера.",
      pTeachers: "Учителя", pAddTeacher: "Добавить учителя", pTeacher: "Учитель", pSupport: "Саппорт-учитель",
      pOff: "без доступа", pAll: "все группы", pG1: "группа", pG2: "группы", pG5: "групп", pFilled: "Отчёты недели: {d} из {n}",
      pOwnerSub: "задан на компьютере центра", pAssign: "Назначить",
      pTeachFoot: "Учитель узнаёт свой Telegram ID командой /myid в боте и присылает вам.",
      pStudents: "Ученики", pInvites: "Ученики и приглашения", pStuFoot: "Ученик подключает кабинет по приглашению: его даёт учитель или вы в разделе «Ученики».",
      pRoles: "Кто что может", pROwner: "всё, включая назначение менеджера", pRManager: "всё, кроме назначения менеджера",
      pRTeacher: "свои группы: отчёты, домашние задания, ученики", pRSupport: "все группы центра", pRStudent: "только свой кабинет",
      pStudent: "Ученик", pOwnerId: "Вы · Telegram ID {id}",
      gBack: "Группы", gTeacher: "Учитель", gChange: "Сменить", gNoTeacher: "Учитель не назначен", gPickTeacher: "Учитель группы",
      gSchedule: "Расписание", gDays: "Дни", gTime: "Время", gStart: "Начало", gSettings: "Название, предмет, этап, дни",
      gStudents: "Ученики · {n}", gAddStudent: "Добавить ученика", gNoStudents: "В группе пока нет учеников.",
      gReport: "отчёт недели есть", gNoReport: "нет отчёта за неделю", gCab: "кабинет", gNoConsent: "без согласия", gAllDone: "все заполнены", gLeft: "осталось {n}",
      gHintsN: "подсказок: {n}", gStudentFoot: "Линия справа — уровень ученика за последние 8 недель по недельным отчётам.",
      gWeek: "Отчёты недели", gExam: "Экзамен", gStage: "Неделя", gActions: "Группа",
      gArchive: "Отправить группу в архив", gArchiveFoot: "История отчётов сохранится. Вернуть группу можно в «Группы» → «Архив групп».",
      gMove: "Перевести в другую группу", gUnenroll: "Убрать из группы", gInvite: "Прислать приглашение в кабинет",
      gUnenrollAsk: "Убрать {n} из группы {g}? Ученик останется в центре, история сохранится.",
      gNew: "Новый ученик", gFromCenter: "Уже есть в центре", gFullName: "Имя и фамилия", gLang: "Язык карточки",
      gConsent: "Родитель согласен на карточки", gAdd: "Добавить в группу", gSearch: "Поиск по имени",
      gNobodyFree: "Все ученики центра уже в этой группе.", gArchived: "Архив групп · {n}", gRestore: "Вернуть",
      gRestoreAsk: "Вернуть группу {n}? Учеников нужно будет записать заново.", gMoveTo: "Куда перевести",
      gNameBad: "Нужно имя и фамилия: от 3 до 60 знаков, без цифр.", gHintsTitle: "Подсказки учителю"
    },
    uz: {}
  });

  function it(tag, cls, iconName, text) {
    var e = el(tag, cls);
    if (iconName) e.appendChild(SB.icon(iconName));
    if (text !== undefined && text !== null) e.appendChild(document.createTextNode(text));
    return e;
  }

  function pctOf(a, b) { return b ? Math.round(100 * a / b) : 0; }
  function daysTo(iso) { return iso ? Math.round((SB.parseISO(iso) - SB.parseISO(D.today)) / 86400000) : null; }
  function lvlPct(l) { return l < 0 ? null : Math.round(l / 9 * 100); }
  function teacherName(i) { return i >= 0 && D.t[i] ? D.t[i][1] : t("oNoTeacher"); }

  function screen() {
    app.innerHTML = "";
    window.scrollTo(0, 0);
    var box = el("div", "screen");
    app.appendChild(box);
    return box;
  }
  function stagger(container) {
    for (var i = 0; i < container.children.length; i++) {
      container.children[i].classList.add("rise");
      container.children[i].style.animationDelay = Math.min(i * 45, 400) + "ms";
    }
  }
  function head(box, title, extra) {
    var h = el("div", "tabhead");
    var tr = el("div", "title-row");
    tr.appendChild(el("h1", "", title));
    h.appendChild(tr);
    if (extra) h.appendChild(extra);
    else if (D.center && !full()) h.appendChild(el("span", "group-chip", D.center));
    box.appendChild(h);
  }

  // ---------------------------------------------------------------- ученики центра (вкладка)
  var studentsData = null;
  function studentsTab() {
    var mount = function (data) { studentsData = data; if (tab === "students") SBStudents.mount(data, demo); };
    if (studentsData) return mount(studentsData);
    if (demo) return mount(null);
    var box = screen();
    var wait = el("div", "loading");
    wait.appendChild(SB.spinner("big"));
    box.appendChild(wait);
    SB.apiView("students").then(mount).catch(function () { SB.fail(t("apiOffline"), studentsTab); });
  }

  function full() { return !!SB.api() || demo; }        // руководитель всё делает в приложении
  function tabbar() {
    var tabs = full()
      ? [["home", "home", t("oOverview")], ["students", "cap", t("oStudentsTab")], ["groups", "users", t("oGroups")],
         ["teachers", "user", t("pPeople")], ["more", "sliders", t("oMore")]]
      : [["home", "home", t("oOverview")], ["teachers", "user", t("oTeachers")], ["groups", "users", t("oGroups")],
         ["stations", "map", t("oStations")]];
    SB.tabs(document.getElementById("tabbar"), tabs, tab, function (name) {
      if (name === tab && name === "groups" && openGid) return closeGroup();
      openGid = null;
      go(name);
    });
  }

  function go(name, keepFilter) {
    if (name !== tab) SB.haptic("select");
    tab = name;
    if (!keepFilter) teacherFilter = null;
    tabbar();
    SB.setSave(t("save"), function () {}, false);
    SB.setBack(name === "home" ? null : function () { go("home"); });
    if (name === "teachers") return full() ? peopleTab() : teachersTab();
    if (name === "groups") return openGid ? groupScreen(openGid) : groupsTab();
    if (name === "stations") return stationsTab();
    if (name === "students") return studentsTab();
    if (name === "more") return SBAdmin.moreTab(screen());
    return homeTab();
  }

  function send(kind, ask) {
    var run = function () { SB.haptic("success"); SB.send({ v: 1, u: SB.uuid(), t: kind }); };
    if (ask) SB.confirm(ask, function (ok) { if (ok) run(); }); else run();
  }

  // ---------------------------------------------------------------- обзор

  function totals() {
    var n = 0, done = 0;
    D.g.forEach(function (g) { n += g[G.n]; done += g[G.done]; });
    return [done, n];
  }

  function homeTab() {
    var box = screen();
    var tot = totals(), p = pctOf(tot[0], tot[1]);
    var hero = el("div", "hero2");
    var left = el("div", "hero-left");
    left.appendChild(el("small", "", t("oCenter")));
    left.appendChild(el("div", "title", D.center || "SchoolBot"));
    var chips = el("div", "hero-chips");
    var mon = SB.parseISO(D.wk);
    chips.appendChild(el("span", "hchip", t("oWeek", { w: SB.weekRange(mon) })));
    chips.appendChild(el("span", "hchip", t("oFilled", { d: tot[0], n: tot[1] })));
    left.appendChild(chips);
    hero.appendChild(left);
    var r = SB.ring(p, 92, 10, "hero-ring");
    var mid = el("span", "ring-mid");
    var num = el("b");
    mid.appendChild(num);
    mid.appendChild(el("small", "", "%"));
    r.appendChild(mid);
    r.appendChild(el("span", "ring-cap", t("oReports")));
    SB.countUp(num, p);
    hero.appendChild(r);
    box.appendChild(hero);
    if (demo) box.appendChild(el("p", "hint center", t("oDemo")));

    var kpi = el("div", "kpis");
    [[D.k[0], t("oStudents"), "cap"], [D.k[1], t("oConsent"), "pen"], [D.k[2], t("oGroupsK"), "users"],
     [D.k[3], t("oTeachersK"), "user"]].forEach(function (k) {
      var c = el("div", "kpi");
      c.appendChild(it("span", "kpi-icon", k[2]));
      var b = el("b");
      SB.countUp(b, k[0]);
      c.appendChild(b);
      c.appendChild(el("small", "", k[1]));
      kpi.appendChild(c);
    });
    box.appendChild(kpi);

    box.appendChild(el("h2", "", t("oActions")));
    var acts = el("div");
    acts.appendChild(action("bell", t("oRemind"), t("oRemindSub"), "orange", function () { send("o_remind", t("oRemindAsk")); }));
    acts.appendChild(action("download", t("oExport"), t("oExportSub"), "violet", function () { send("o_export"); }));
    acts.appendChild(action("file", t("oSummary"), t("oSummarySub"), "blue", function () { send("o_summary"); }));
    acts.appendChild(action("database", t("oBackup"), t("oBackupSub"), "green", function () { send("o_backup"); }));
    box.appendChild(acts);

    // отчёты по неделям
    var ch = el("div", "card");
    ch.appendChild(el("h3", "ctitle", t("oByWeeks")));
    var cols = el("div", "cols");
    D.hist.forEach(function (w, i) {
      var v = w[2] ? 100 * w[1] / w[2] : null;
      var col = el("span", "col" + (i === D.hist.length - 1 ? " now" : "") + (v === null ? " none" : ""));
      var fill = el("i");
      col.appendChild(el("small", "colval", v === null ? "" : Math.round(v) + ""));
      col.appendChild(fill);
      col.appendChild(el("small", "", SB.parseISO(w[0]).getDate() + "." + (SB.parseISO(w[0]).getMonth() + 1)));
      cols.appendChild(col);
      var h = v === null ? 6 : Math.max(6, v * 0.85);
      setTimeout(function () { fill.style.height = h + "%"; }, 60 + i * 40);
    });
    ch.appendChild(cols);
    box.appendChild(ch);

    // оценки недели
    var sum = D.grades.reduce(function (a, b) { return a + b; }, 0);
    if (sum) {
      var gc = el("div", "card");
      gc.appendChild(el("h3", "ctitle", t("oGrades")));
      var bar = el("div", "stack-bar");
      D.grades.forEach(function (c, i) {
        var part = el("i", "g" + i);
        part.style.width = (100 * c / sum) + "%";
        bar.appendChild(part);
      });
      gc.appendChild(bar);
      var legend = el("div", "legend");
      D.grades.forEach(function (c, i) {
        var l = el("span", "");
        l.appendChild(el("i", "g" + i));
        l.appendChild(document.createTextNode(t("g" + i) + " " + Math.round(100 * c / sum) + "%"));
        legend.appendChild(l);
      });
      gc.appendChild(legend);
      if (sum >= 20 && D.grades[3] / sum >= 0.8) gc.appendChild(el("div", "error-box", t("oInflated")));
      box.appendChild(gc);
    }

    // экзамены скоро
    var soon = D.g.filter(function (g) { var d = daysTo(g[G.exd]); return d !== null && d >= 0 && d <= 21; })
      .sort(function (a, b) { return daysTo(a[G.exd]) - daysTo(b[G.exd]); });
    box.appendChild(el("h2", "", t("oExams")));
    if (!soon.length) box.appendChild(el("div", "empty-state", t("oNoExams")));
    soon.forEach(function (g) {
      var d = daysTo(g[G.exd]);
      var row = el("div", "hintrow " + (d <= 7 ? "bad" : "good"));
      var tx = el("span", "grow");
      tx.appendChild(el("b", "", g[G.name] + " · " + g[G.stage]));
      tx.appendChild(el("span", "sub", teacherName(g[G.tIdx]) + " · " + SB.parseISO(g[G.exd]).getDate() + "." +
                        (SB.parseISO(g[G.exd]).getMonth() + 1)));
      row.appendChild(tx);
      row.appendChild(el("span", "mini-chip " + (d <= 7 ? "warn" : ""), d === 0 ? t("oToday") : t("oInDays", { n: d })));
      box.appendChild(row);
    });

    box.appendChild(people(t("oHelp"), D.risk, "bad"));
    box.appendChild(people(t("oPraise"), D.good, "good"));
    if (full()) stationsInto(box);
    box.appendChild(el("p", "hint center footer", full() ? t("oDataAt2") : t("oDataAt")));
    stagger(box);
  }

  function action(icon, title, subText, color, onClick) {
    var b = el("button", "action-row " + color);
    b.type = "button";
    var qi = el("span", "qicon");
    qi.appendChild(SB.icon(icon));
    b.appendChild(qi);
    var tx = el("span", "grow");
    tx.appendChild(el("b", "", title));
    tx.appendChild(el("span", "sub", subText));
    b.appendChild(tx);
    b.appendChild(SB.icon("chevron"));
    b.addEventListener("click", onClick);
    return b;
  }

  function people(title, items, cls) {
    var c = el("div", "card people " + cls);
    c.appendChild(el("h3", "ctitle", title));
    if (!items.length) c.appendChild(el("p", "hint", t("oNobody")));
    items.forEach(function (x, i) {
      var row = el("div", "person");
      row.appendChild(SB.avatar(x[0], i + (cls === "bad" ? 3 : 0)));
      var tx = el("span", "grow");
      tx.appendChild(el("span", "pname", x[0] + " · " + x[1]));
      tx.appendChild(el("small", "psub", x[2] + (x[3] ? ": " + x[3] : "")));
      row.appendChild(tx);
      c.appendChild(row);
    });
    return c;
  }

  // ---------------------------------------------------------------- учителя

  function addButton(text, onClick) {
    if (!full()) return null;
    var b = el("button", "nav-add");
    b.type = "button";
    b.setAttribute("aria-label", text);
    b.appendChild(SB.icon("plus"));
    b.addEventListener("click", function () { SB.haptic("select"); onClick(); });
    return b;
  }
  function teachersTab() {
    var box = screen();
    head(box, t("oTeachers"), addButton(t("oAddTeacher"), function () { SBAdmin.teacherSheet(null); }));
    var list = el("div");
    D.t.forEach(function (tc, i) {
      var groups = D.g.filter(function (g) { return g[G.tIdx] === i; });
      var n = 0, done = 0, hints = 0, lv = [];
      groups.forEach(function (g) { n += g[G.n]; done += g[G.done]; hints += g[G.hints]; if (g[G.lvl] >= 0) lv.push(g[G.lvl]); });
      var p = pctOf(done, n);
      var b = el("button", "srow");
      b.type = "button";
      var r = SB.ring(p, 56, 6, "lvl-ring " + (p >= 90 ? "lvhi" : p >= 50 ? "lvmid" : "lvlo"));
      r.appendChild(el("b", "ring-num", n ? p + "%" : "—"));
      b.appendChild(r);
      var mid = el("span", "grow");
      mid.appendChild(el("b", "", tc[1]));
      var meta = el("span", "meta");
      if (tc[2]) meta.appendChild(it("span", "role-chip", "lifebuoy", t("oSupport")));
      meta.appendChild(el("span", "mini-chip", groups.length + " " + t("oGroupsK")));
      if (n) meta.appendChild(el("span", "mini-chip " + (done === n ? "ok" : "todo"), t("oFilled", { d: done, n: n })));
      if (hints) meta.appendChild(it("span", "mini-chip warn", "alert", String(hints)));
      mid.appendChild(meta);
      b.appendChild(mid);
      var avg = lv.length ? Math.round(lv.reduce(function (a, c) { return a + c; }, 0) / lv.length / 9 * 100) : null;
      var right = el("span", "sright");
      right.appendChild(el("small", "", avg === null ? "—" : avg + "%"));
      right.appendChild(el("span", "hint", t("oLevel")));
      b.appendChild(right);
      b.addEventListener("click", function () {
        if (full()) return SBAdmin.teacherSheet(tc[0]);
        teacherFilter = i; gFilter = "all"; go("groups", true);
      });
      list.appendChild(b);
    });
    box.appendChild(list);
    stagger(list);
  }

  // ---------------------------------------------------------------- люди и роли (руководитель в приложении)

  function personRow(av, title, sub, value, onClick, dim, meta) {
    var b = el(onClick ? "button" : "div", "cell person" + (dim ? " dim" : ""));
    if (onClick) { b.type = "button"; b.addEventListener("click", function () { SB.haptic("select"); onClick(); }); }
    b.appendChild(av);
    var tx = el("span", "cell-text");
    tx.appendChild(el("b", "", title));
    if (sub) tx.appendChild(el("small", "", sub));
    if (meta) tx.appendChild(el("span", "cell-meta" + (meta.warn ? " warn" : ""), meta.text));
    b.appendChild(tx);
    if (value) b.appendChild(el("span", "cell-value", value));
    if (onClick) b.appendChild(SB.icon("chevron", "cell-chev"));
    return b;
  }
  function tileIcon(name, tile) {
    var ic = el("span", "cell-ic " + tile);
    ic.appendChild(SB.icon(name));
    return ic;
  }
  function section(box, title, footer, cls) {
    var wrap = el("div", "form-section");
    if (title) wrap.appendChild(el("div", "form-header", title));
    var list = el("div", "group-list" + (cls ? " " + cls : ""));
    wrap.appendChild(list);
    if (footer) wrap.appendChild(el("div", "form-footer", footer));
    box.appendChild(wrap);
    return list;
  }

  function peopleTab() {
    var box = screen();
    head(box, t("pPeople"), addButton(t("oAddTeacher"), function () { SBAdmin.teacherSheet(null); }));
    var wait = el("div", "loading");
    wait.appendChild(SB.spinner("big"));
    box.appendChild(wait);
    SBAdmin.get(function (A) {
      if (tab !== "teachers") return;
      wait.remove();
      // руководство
      var lead = section(box, t("pLead"), t("pLeadFoot"));
      var myId = SB.initData && (/(?:^|&)user=([^&]*)/.exec(SB.initData() || "") || [])[1];
      try { myId = myId ? JSON.parse(decodeURIComponent(myId)).id : null; } catch (e) { myId = null; }
      lead.appendChild(personRow(tileIcon("shield", "tile-indigo"), t("pOwner"),
                                 A.owner ? (myId ? t("pOwnerId", { id: myId }) : t("pYou")) : t("pOwnerSub"), ""));
      var mgName = A.mg[0] ? A.mg[1] + (A.owner ? "" : " · " + t("pYou").toLowerCase()) : t("pNone");
      lead.appendChild(personRow(tileIcon("user", "tile-purple"), t("pManager"), mgName,
                                 A.owner && !A.mg[0] ? t("pAssign") : "", A.owner ? function () { SBAdmin.managerSheet(); } : null));
      // учителя: роль, группы, отчёты недели
      var teachers = A.t.slice().sort(function (a, b) { return (b[5] - a[5]) || a[2].localeCompare(b[2], "ru"); });
      var list = section(box, t("pTeachers") + " · " + A.t.filter(function (x) { return x[5]; }).length, t("pTeachFoot"));
      teachers.forEach(function (x) {
        var idx = -1;
        D.t.forEach(function (tc, i) { if (tc[0] === x[0]) idx = i; });
        var n = 0, done = 0;
        D.g.forEach(function (g) { if (idx >= 0 && g[G.tIdx] === idx) { n += g[G.n]; done += g[G.done]; } });
        var role = x[4] === "support" ? t("pSupport") : t("pTeacher");
        var parts = [role];
        if (!x[5]) parts.push(t("pOff"));
        else if (x[4] === "support") parts.push(t("pAll"));
        else parts.push(x[6] + " " + SB.plural(x[6], [t("pG1"), t("pG2"), t("pG5")]));
        var meta = x[5] && n ? { text: t("pFilled", { d: done, n: n }), warn: done < n } : null;
        list.appendChild(personRow(SB.avatar(x[2], x[0]), x[2], parts.join(" · "), "",
                                   function () { SBAdmin.teacherSheet(x[0]); }, !x[5], meta));
      });
      var add = el("button", "cell add-cell");
      add.type = "button";
      add.appendChild(tileIcon("plus", "tile-blue"));
      add.appendChild(el("span", "cell-text", t("pAddTeacher")));
      add.addEventListener("click", function () { SB.haptic("select"); SBAdmin.teacherSheet(null); });
      list.appendChild(add);
      // ученики
      var stu = section(box, t("pStudents"), t("pStuFoot"));
      stu.appendChild(personRow(tileIcon("cap", "tile-green"), t("pInvites"), "", D.k ? String(D.k[0]) : "",
                                function () { go("students"); }));
      // кто что может
      var roles = section(box, t("pRoles"), null, "roles-list");
      [["shield", "tile-indigo", "pOwner", "pROwner"], ["user", "tile-purple", "pManager", "pRManager"],
       ["book", "tile-orange", "pTeacher", "pRTeacher"], ["lifebuoy", "tile-teal", "pSupport", "pRSupport"],
       ["cap", "tile-green", "pStudent", "pRStudent"]].forEach(function (r) {
        roles.appendChild(personRow(tileIcon(r[0], r[1] + " small"), t(r[2]), t(r[3])));
      });
      stagger(box);
    });
  }

  // ---------------------------------------------------------------- группы

  function groupsTab() {
    var box = screen();
    head(box, teacherFilter !== null ? t("oTeacherGroups", { n: teacherName(teacherFilter) }) : t("oGroups"),
         addButton(t("oAddGroup"), function () { SBAdmin.groupSheet(null); }));
    var seg = el("div", "filters");
    [["all", t("fAll")], ["behind", t("fBehind")], ["exams", t("fExams")], ["hints", t("fHints")]].forEach(function (f) {
      var b = el("button", "fchip" + (gFilter === f[0] ? " on" : ""), f[1]);
      b.type = "button";
      b.addEventListener("click", function () { gFilter = f[0]; SB.haptic("select"); groupsTab(); });
      seg.appendChild(b);
    });
    if (teacherFilter !== null) {
      var all = el("button", "fchip", "× " + t("oAllGroups"));
      all.type = "button";
      all.addEventListener("click", function () { teacherFilter = null; groupsTab(); });
      seg.appendChild(all);
    }
    box.appendChild(seg);
    var rows = D.g.filter(function (g) {
      if (teacherFilter !== null && g[G.tIdx] !== teacherFilter) return false;
      if (gFilter === "behind") return g[G.done] < g[G.n];
      if (gFilter === "exams") { var d = daysTo(g[G.exd]); return d !== null && d >= 0 && d <= 21; }
      if (gFilter === "hints") return g[G.hints] > 0;
      return true;
    }).sort(function (a, b) { return pctOf(a[G.done], a[G.n]) - pctOf(b[G.done], b[G.n]); });
    var list = el("div");
    if (!rows.length) list.appendChild(el("div", "empty-state", t("oNobody")));
    rows.forEach(function (g) { list.appendChild(groupCard(g)); });
    box.appendChild(list);
    stagger(list);
    if (full()) SBAdmin.get(function (A) {
      if (tab !== "groups" || openGid || !(A.ga || []).length) return;
      var arch = el("div", "group-list arch-link");
      arch.appendChild(personRow(tileIcon("archive", "tile-gray"), t("gArchived", { n: A.ga.length }), "", "",
                                 function () { archiveSheet(A); }));
      box.appendChild(arch);
    });
  }

  // ---------------------------------------------------------------- экран группы (руководитель)

  var openGid = null, groupCache = {};

  function openGroup(gid) {
    openGid = gid;
    SB.transition("push", function () { groupScreen(gid); });
  }
  function closeGroup() {
    openGid = null;
    SB.transition("pop", function () { go("groups", true); });
  }
  function ddmm(iso) { if (!iso) return ""; var p = iso.split("-"); return p[2] + "." + p[1] + "." + p[0]; }
  var WDN = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"];
  function daysLine(w) { return (w || "").split(",").filter(Boolean).map(function (d) { return WDN[+d - 1]; }).join(", "); }

  function loadGroup(gid, done) {
    if (groupCache[gid]) return done(groupCache[gid]);
    if (demo) {
      var g = D.g.filter(function (x) { return x[G.id] === gid; })[0] || D.g[0];
      var names = ["Азиз Каримов", "Мадина Юсупова", "Жасур Ахмедов", "Камила Рахимова", "Отабек Саидов", "Севара Олимова", "Тимур Назаров"];
      var hist = ["--456667", "-5566778", "44433322", "66677788", "--3-4455", "77788899", "5556-566"];
      groupCache[gid] = { id: g[G.id], name: g[G.name], sc: g[G.sc], sj: g[G.sj], stage: g[G.stage], tid: 1,
        tn: teacherName(g[G.tIdx]), days: "1,3,5", time: "15:00", start: "2026-09-01", wkn: g[G.wkn], wkt: g[G.wkt],
        exd: g[G.exd], n: names.length, done: 5, lvl: g[G.lvl],
        st: names.map(function (n, i) { return [100 + i, n, i % 3 ? 1 : 0, i === 4 ? 0 : 1, i < 5 ? 1 : 0, hist[i], g[G.stage], i === 2 ? 1 : 0]; }),
        hn: [["Жасур А.", "Уровень падает три недели подряд"]] };
      return done(groupCache[gid]);
    }
    SB.apiView("group", { g: gid }).then(function (d) { groupCache[gid] = d; done(d); })
      .catch(function () { openGid = null; SB.fail(t("apiOffline"), function () { go("groups"); }); });
  }

  function groupScreen(gid) {
    var box = screen();
    tab = "groups";
    SB.setBack(closeGroup);
    var bar = el("div", "hubbar");
    var back = el("button", "");
    back.type = "button";
    back.appendChild(document.createTextNode(t("gBack")));
    back.addEventListener("click", closeGroup);
    bar.appendChild(back);
    box.appendChild(bar);
    var wait = el("div", "loading");
    wait.appendChild(SB.spinner("big"));
    box.appendChild(wait);
    loadGroup(gid, function (g) {
      if (openGid !== gid) return;
      wait.remove();
      SBAdmin.get(function (A) { drawGroup(box, g, A); });
    });
  }

  function drawGroup(box, g, A) {
    head(box, g.name, addButton(t("gSettings"), function () { SBAdmin.groupSheet(g.id); }));
    var nav = box.querySelector(".nav-add");
    if (nav) { nav.innerHTML = ""; nav.appendChild(SB.icon("sliders")); }
    box.appendChild(el("p", "gd-sub", g.sj + (g.stage ? " · " + g.stage : "")));
    // сводка: отчёты недели, неделя этапа, экзамен
    var hero = el("div", "card gd-hero");
    var ringBox = el("div", "gd-ring");
    ringBox.appendChild(SB.ring(g.n ? 100 * g.done / g.n : 0, 76, 9, "ok"));
    var num = el("div", "gd-ring-num");
    num.appendChild(el("b", "", String(g.done)));
    num.appendChild(el("small", "", "/ " + g.n));
    ringBox.appendChild(num);
    hero.appendChild(ringBox);
    var facts = el("div", "gd-facts");
    var fact = function (label, value, warn) {
      var f = el("div", "gd-fact" + (warn ? " warn" : ""));
      f.appendChild(el("small", "", label));
      f.appendChild(el("b", "", value));
      facts.appendChild(f);
    };
    fact(t("gWeek"), g.done >= g.n ? t("gAllDone") : t("gLeft", { n: g.n - g.done }), g.done < g.n);
    if (g.wkn) fact(t("gStage"), g.wkt ? g.wkn + " из " + g.wkt : String(g.wkn));
    var d = daysTo(g.exd);
    if (d !== null && d >= 0) fact(t("gExam"), d === 0 ? t("oToday") : t("oInDays", { n: d }), d <= 7);
    hero.appendChild(facts);
    box.appendChild(hero);

    // учитель
    var tl = section(box, t("gTeacher"));
    tl.appendChild(personRow(g.tid ? SB.avatar(g.tn, g.tid) : tileIcon("user", "tile-gray"), g.tid ? g.tn : t("gNoTeacher"),
                             "", t("gChange"), function () { teacherPicker(g, A); }, !g.tid));
    // расписание
    var sl = section(box, t("gSchedule"));
    [[t("gDays"), daysLine(g.days) || "—"], [t("gTime"), g.time || "—"], [t("gStart"), ddmm(g.start) || "—"]].forEach(function (r) {
      sl.appendChild(personRow(el("span", "gd-nolead"), r[0], "", r[1], function () { SBAdmin.groupSheet(g.id); }));
    });
    // ученики — кто как
    var stl = section(box, t("gStudents", { n: g.n }), g.st.length ? t("gStudentFoot") : null, "gd-students");
    if (!g.st.length) stl.appendChild(el("div", "cell gd-empty", t("gNoStudents")));
    g.st.slice().sort(function (a, b) { return a[4] - b[4] || a[1].localeCompare(b[1], "ru"); }).forEach(function (s) {
      var b = el("button", "cell person gd-st");
      b.type = "button";
      b.appendChild(SB.avatar(s[1], s[0]));
      var tx = el("span", "cell-text");
      tx.appendChild(el("b", "", s[1]));
      var meta = el("span", "gd-meta");
      meta.appendChild(el("span", "gd-tag " + (s[4] ? "ok" : "todo"), s[4] ? t("gReport") : t("gNoReport")));
      if (s[2]) meta.appendChild(el("span", "gd-tag", t("gCab")));
      if (!s[3]) meta.appendChild(el("span", "gd-tag warn", t("gNoConsent")));
      if (s[7]) meta.appendChild(el("span", "gd-tag warn", t("gHintsN", { n: s[7] })));
      tx.appendChild(meta);
      b.appendChild(tx);
      b.appendChild(SB.sparkline(s[5] || "", 60, 26));
      b.appendChild(SB.icon("chevron", "cell-chev"));
      b.addEventListener("click", function () { SB.haptic("select"); studentActions(g, s, A); });
      stl.appendChild(b);
    });
    var add = el("button", "cell add-cell");
    add.type = "button";
    add.appendChild(tileIcon("plus", "tile-blue"));
    add.appendChild(el("span", "cell-text", t("gAddStudent")));
    add.addEventListener("click", function () { SB.haptic("select"); addStudentSheet(g); });
    stl.appendChild(add);
    // подсказки учителю
    if (g.hn && g.hn.length) {
      var hl = section(box, t("gHintsTitle"));
      g.hn.forEach(function (h) { hl.appendChild(personRow(tileIcon("alert", "tile-orange small"), h[0], h[1])); });
    }
    // архив
    var al = section(box, t("gActions"), t("gArchiveFoot"));
    var arch = el("button", "cell danger-cell");
    arch.type = "button";
    arch.appendChild(el("span", "cell-text", t("gArchive")));
    arch.addEventListener("click", function () {
      SB.confirm(t("aArchiveAsk", { n: g.name }), function (ok) {
        if (!ok) return;
        if (demo) return SB.toast(t("oDemo"), true);
        openGid = null; groupCache = {};
        SB.send({ v: 1, u: SB.uuid(), t: "adm", op: "group_archive", id: g.id });
      });
    });
    al.appendChild(arch);
    stagger(box);
  }

  function sendOps(list) {
    if (demo) { SB.toast(t("oDemo"), true); return; }
    groupCache = {};
    SB.send({ v: 1, u: SB.uuid(), t: "os", ops: list });
  }

  function teacherPicker(g, A) {
    SB.sheet(t("gPickTeacher"), function (body) {
      var list = el("div", "group-list");
      var opts = [[0, t("gNoTeacher")]].concat(A.t.filter(function (x) { return x[5]; }).map(function (x) { return [x[0], x[2]]; }));
      opts.forEach(function (o) {
        var b = el("button", "cell pick-cell" + (o[0] === g.tid ? " on" : ""));
        b.type = "button";
        b.appendChild(o[0] ? SB.avatar(o[1], o[0]) : tileIcon("user", "tile-gray"));
        b.appendChild(el("span", "cell-text", o[1]));
        if (o[0] === g.tid) b.appendChild(SB.icon("check", "pick-check"));
        b.addEventListener("click", function () {
          if (o[0] === g.tid) return SB.closeSheets();
          if (demo) return SB.toast(t("oDemo"), true);
          var row = A.g.filter(function (x) { return x[0] === g.id; })[0];
          if (!row) return;
          var data = { v: 1, u: SB.uuid(), t: "adm", op: "group_edit", id: g.id, name: row[1], weekdays: row[6],
                       lesson_time: row[7], start_date: row[5], teacher_id: o[0] };
          if (row[4]) data.stage_id = row[4];
          groupCache = {};
          SB.send(data);
        });
        list.appendChild(b);
      });
      body.appendChild(list);
    });
  }

  function studentActions(g, s, A) {
    SB.sheet(s[1], function (body) {
      var info = el("div", "group-list");
      info.appendChild(personRow(tileIcon("report", s[4] ? "tile-green" : "tile-orange"), s[4] ? t("gReport") : t("gNoReport"), s[6] || ""));
      body.appendChild(info);
      body.appendChild(el("div", "gd-gap"));
      var acts = el("div", "group-list");
      var others = A.g.filter(function (x) { return x[0] !== g.id && x[2] === g.sc; })
        .concat(A.g.filter(function (x) { return x[0] !== g.id && x[2] !== g.sc; }));
      if (others.length) {
        var mv = el("label", "cell gd-select");
        mv.appendChild(tileIcon("route", "tile-blue"));
        mv.appendChild(el("span", "cell-text", t("gMove")));
        var sel = el("select", "gd-sel");
        sel.appendChild(new Option(t("gMoveTo"), ""));
        others.forEach(function (x) { sel.appendChild(new Option(x[1], String(x[0]))); });
        sel.addEventListener("change", function () { if (sel.value) sendOps([["move", s[0], g.id, +sel.value]]); });
        mv.appendChild(sel);
        acts.appendChild(mv);
      }
      if (!s[2]) acts.appendChild(personRow(tileIcon("send", "tile-teal"), t("gInvite"), "", "", function () { sendOps([["invite", s[0]]]); }));
      var rm = el("button", "cell danger-cell");
      rm.type = "button";
      rm.appendChild(el("span", "cell-text", t("gUnenroll")));
      rm.addEventListener("click", function () {
        SB.confirm(t("gUnenrollAsk", { n: s[1], g: g.name }), function (ok) { if (ok) sendOps([["unenroll", s[0], g.id]]); });
      });
      acts.appendChild(rm);
      body.appendChild(acts);
    });
  }

  function addStudentSheet(g) {
    SB.sheet(t("gAddStudent"), function (body) {
      var mode = "new";
      var seg = el("div", "seg2 glass-seg gd-seg");
      var ind = el("span", "seg-ind");
      seg.appendChild(ind);
      var pane = el("div");
      var bNew = el("button", "seg-btn on", t("gNew")), bOld = el("button", "seg-btn", t("gFromCenter"));
      [bNew, bOld].forEach(function (b, i) {
        b.type = "button";
        b.addEventListener("click", function () {
          mode = i ? "old" : "new";
          bNew.classList.toggle("on", !i); bOld.classList.toggle("on", !!i);
          ind.style.transform = "translateX(" + (i * 100) + "%)";
          SB.haptic("select"); draw();
        });
        seg.appendChild(b);
      });
      ind.style.width = "calc((100% - 6px) / 2)";
      body.appendChild(seg);
      body.appendChild(pane);
      var draw = function () {
        pane.innerHTML = "";
        if (mode === "new") {
          var fg = el("div", "form-group");
          var row = el("label", "form-row");
          row.appendChild(el("span", "form-label", t("gFullName")));
          var name = el("input", "form-input");
          name.type = "text"; name.maxLength = 60; name.placeholder = "Азиз Каримов";
          row.appendChild(name);
          fg.appendChild(row);
          var lrow = el("label", "form-row");
          lrow.appendChild(el("span", "form-label", t("gLang")));
          var lang = el("select", "form-input form-select");
          lang.appendChild(new Option("Русский", "ru")); lang.appendChild(new Option("Oʻzbekcha", "uz"));
          lrow.appendChild(lang);
          fg.appendChild(lrow);
          var sw = SBAdmin.switchRow(t("gConsent"), true);
          fg.appendChild(sw);
          pane.appendChild(fg);
          var go2 = el("button", "btn", t("gAdd"));
          go2.type = "button";
          go2.addEventListener("click", function () {
            var v = name.value.trim().replace(/\s+/g, " ");
            if (v.length < 3 || v.length > 60 || /\d/.test(v) || v.indexOf(" ") < 0) return SB.toast(t("gNameBad"), true);
            sendOps([["add", v, lang.value, sw.value ? 1 : 0, g.id]]);
          });
          pane.appendChild(go2);
          setTimeout(function () { try { name.focus(); } catch (e) { /* ничего */ } }, 350);
          return;
        }
        var search = el("input", "search-field");
        search.type = "search"; search.placeholder = t("gSearch");
        pane.appendChild(search);
        var list = el("div", "group-list gd-pick");
        pane.appendChild(list);
        var fill = function (all) {
          var mine = {};
          g.st.forEach(function (s) { mine[s[0]] = 1; });
          var q = search.value.trim().toLowerCase();
          list.innerHTML = "";
          var free = all.filter(function (s) { return !mine[s[0]] && (!q || s[1].toLowerCase().indexOf(q) >= 0); });
          if (!free.length) list.appendChild(el("div", "cell gd-empty", t("gNobodyFree")));
          free.slice(0, 80).forEach(function (s) {
            var groups = (s[5] || []).length;
            list.appendChild(personRow(SB.avatar(s[1], s[0]), s[1], groups ? t("uGroupsN", { n: groups }) : t("uNoGroups"), "",
                                       function () { sendOps([["enroll", s[0], g.id]]); }));
          });
        };
        var withData = function (data) { fill((data && data.s) || []); search.addEventListener("input", function () { fill(data.s || []); }); };
        if (studentsData) withData(studentsData);
        else if (demo) withData(SBStudents.demo());
        else SB.apiView("students").then(function (data) { studentsData = data; withData(data); });
      };
      draw();
    });
  }

  function archiveSheet(A) {
    SB.sheet(t("gArchived", { n: A.ga.length }), function (body) {
      var list = el("div", "group-list");
      A.ga.forEach(function (x) {
        var r = personRow(tileIcon("archive", "tile-gray"), x[1], x[2] + (x[3] ? " · " + x[3] : ""), "");
        var b = el("button", "small-btn", t("gRestore"));
        b.type = "button";
        b.addEventListener("click", function () {
          SB.confirm(t("gRestoreAsk", { n: x[1] }), function (ok) {
            if (!ok) return;
            if (demo) return SB.toast(t("oDemo"), true);
            SB.send({ v: 1, u: SB.uuid(), t: "adm", op: "group_restore", id: x[0] });
          });
        });
        r.appendChild(b);
        list.appendChild(r);
      });
      body.appendChild(list);
    });
  }

  function groupCard(g) {
    var c = el("div", "gcard");
    if (full()) {
      c.classList.add("tappable");
      c.addEventListener("click", function () { SB.haptic("select"); openGroup(g[G.id]); });
    }
    var top = el("div", "gtop");
    var name = el("div", "grow");
    name.appendChild(el("b", "", g[G.name]));
    name.appendChild(el("span", "sub", g[G.sj] + (g[G.stage] ? " · " + g[G.stage] : "") + " · " + teacherName(g[G.tIdx])));
    top.appendChild(name);
    var lv = lvlPct(g[G.lvl]), pv = lvlPct(g[G.prev]);
    var lvBox = el("span", "glevel");
    lvBox.appendChild(el("b", "", lv === null ? "—" : lv + "%"));
    if (lv !== null && pv !== null && lv !== pv) lvBox.appendChild(el("small", lv > pv ? "up" : "down", (lv > pv ? "▲" : "▼") + Math.abs(lv - pv)));
    lvBox.appendChild(el("small", "cap", t("oLevel")));
    top.appendChild(lvBox);
    c.appendChild(top);
    var bar = el("div", "progress");
    var fill = el("span");
    bar.appendChild(fill);
    c.appendChild(bar);
    setTimeout(function () { fill.style.width = pctOf(g[G.done], g[G.n]) + "%"; }, 80);
    var meta = el("div", "meta");
    meta.appendChild(it("span", "mini-chip " + (g[G.done] === g[G.n] ? "ok" : "todo"), "report", t("oFilled", { d: g[G.done], n: g[G.n] })));
    if (g[G.wkn]) meta.appendChild(el("span", "mini-chip", g[G.wkt] ? t("oWeekOf", { n: g[G.wkn], t: g[G.wkt] }) : t("oWeekN", { n: g[G.wkn] })));
    var d = daysTo(g[G.exd]);
    if (d !== null && d >= 0) meta.appendChild(it("span", "mini-chip " + (d <= 7 ? "warn" : ""), "cap", d === 0 ? t("oToday") : t("oInDays", { n: d })));
    if (g[G.hints]) meta.appendChild(it("span", "mini-chip warn", "alert", String(g[G.hints])));
    if (g[G.stars]) meta.appendChild(el("span", "mini-chip star", t("oStars", { n: g[G.stars] })));
    if (g[G.skills] >= 0) meta.appendChild(it("span", "mini-chip", "radar", t("oSkills", { v: (g[G.skills] / 10).toFixed(1) })));
    c.appendChild(meta);
    return c;
  }

  // ---------------------------------------------------------------- станции

  function stationsTab() {
    var box = screen();
    head(box, t("oStations"));
    stationsInto(box);
    stagger(box);
  }
  function stationsInto(box) {
    if (full()) box.appendChild(el("h2", "", t("oStations")));
    if (!D.dist || !D.dist.length) { box.appendChild(el("div", "empty-state", t("oNoMap"))); return; }
    D.dist.forEach(function (subj) {
      var c = el("div", "card");
      var total = subj[1].reduce(function (a, s) { return a + s[1]; }, 0);
      c.appendChild(el("h3", "ctitle", subj[0] + " · " + total + " " + t("oStudents")));
      var max = Math.max.apply(null, subj[1].map(function (s) { return s[1]; }).concat([1]));
      var lastSection = null;
      subj[1].forEach(function (s, i) {
        if (s[2] !== lastSection) { c.appendChild(el("div", "dist-section", s[2])); lastSection = s[2]; }
        var row = el("div", "qbar" + (s[1] ? "" : " zero"));
        row.appendChild(el("span", "qname", s[0]));
        var tr = el("span", "qtrack");
        var f = el("i");
        tr.appendChild(f);
        row.appendChild(tr);
        row.appendChild(el("small", "qval", String(s[1])));
        c.appendChild(row);
        setTimeout(function () { f.style.width = (100 * s[1] / max) + "%"; }, 80 + i * 40);
      });
      box.appendChild(c);
    });
  }

  SB.load(DEMO, function (d, isDemo, again) {
    // «Ученики центра» — отдельная кнопка в чате, тот же адрес приложения (данные f = "ostu")
    if (d.f === "ostu") return SBStudents.start(d, isDemo);
    if (isDemo && /[?&]view=students\b/.test(location.search)) return SBStudents.start(null, true);
    D = d;
    D.g = D.g || []; D.t = D.t || []; D.hist = D.hist || []; D.grades = D.grades || [0, 0, 0, 0];
    D.risk = D.risk || []; D.good = D.good || [];
    demo = isDemo;
    SB.demoMode = isDemo;
    if (again) {                        // после сохранения — свежие данные на том же экране
      studentsData = null;
      groupCache = {};
      SBAdmin.reset();
      return go(tab, true);
    }
    if (!SB.api()) SB.splash(D.center || t("oTitle"));
    var startTab = (/[?&]tab=(\w+)/.exec(location.search) || [])[1];
    if (startTab === "people" || startTab === "roles") startTab = "teachers";     // кнопка «Настроить роли»
    go(["home", "teachers", "groups", "stations", "students", "more"].indexOf(startTab) >= 0 ? startTab : "home");
  }, { view: "panel" });
})();
