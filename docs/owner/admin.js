/*
 * Настройки центра в приложении руководителя (вместо кнопок в чате): учителя, группы,
 * настройки, вопросы недели, готовые фразы, цели, баллы экзаменов, менеджер, Excel.
 * Каждое изменение уходит боту ({t: "adm", op: ...}), бот проверяет его и отвечает;
 * приложение не закрывается и сразу показывает свежие данные.
 */
(function () {
  "use strict";
  var el = SB.el, t = SB.t;

  SB.addTexts({ ru: {
    aNewGroup: "Новая группа", aNewTeacher: "Новый учитель", aGroup: "Группа", aTeacher: "Учитель",
    aName: "Название", aSubject: "Предмет", aStage: "Станция", aStart: "Начало", aDays: "Дни", aTime: "Время",
    aNoTeacher: "Без учителя", aArchive: "Отправить группу в архив", aArchiveAsk: "Отправить группу {n} в архив? Ученики уйдут из группы, история сохранится.",
    aSave: "Сохранить", aCreate: "Создать", aTg: "Telegram ID", aTgHint: "Учитель узнаёт свой ID командой /myid в боте.",
    aFullName: "Имя и фамилия", aLang: "Язык", aSupport: "Саппорт-учитель", aSupportHint: "Видит все группы центра и может заполнять отчёты в любой.",
    aActive: "Доступ к боту", aGroupsN: "групп: {n}",
    aCenter: "Центр", aCenterName: "Название центра", aReports: "Отчёты", aQuestions: "Вопросы недели", aPhrases: "Готовые фразы",
    aGoals: "Цели на неделю", aScores: "Баллы экзаменов", aStudentsSec: "Ученики", aHints: "Подсказки учителю",
    aSchedule: "Расписание бота", aManager: "Менеджер центра", aManagerNone: "не назначен", aCommands: "Команды",
    aExcel: "Загрузка из Excel", aExcelTemplate: "Получить шаблон в чат", aExcelUpload: "Загрузить заполненный файл",
    aExcelApply: "Применить", aAbout: "О приложении", aVersion: "Версия", aBackup: "Последний бэкап", aBackupNever: "ещё не было",
    aOn: "вкл.", aOff: "выкл.", aAdd: "Добавить", aTextRu: "По-русски", aTextUz: "По-узбекски", aShown: "Показывать",
    aOptional: "Можно пропустить", aOptHint: "Варианты ответа — от худшего (0) к лучшему (3).", aOptions: "Варианты ответа",
    aStageRule: "Английский: с какой станции вопрос появляется и становится обязательным — задано автоматически.",
    aPass: "Проходной", aMax: "Максимум", aScoresHint: "Для станций с экзаменом. Бот сравнивает балл ученика с проходным.",
    aManagerHint: "Менеджер работает в приложении наравне с вами и получает те же уведомления.", aRemove: "Снять",
    aOwnerOnly: "Назначает менеджера только владелец.", aRemind: "Напомнить учителям", aSummary: "Сводка недели в чат",
    aExport: "Отчёты в Excel (в чат)", aBackupNow: "Бэкап сейчас", aSubjectsAll: "Все предметы", aDisabled: "выключен",
    aPickFile: "Выберите файл .xlsx", aReading: "Читаю файл…", aSwitch: "Сменить раздел",
    aAnnounce: "Разослать кнопку приложения", aRole: "Роль", aRoleTeacher: "Учитель", aRoleSupport: "Саппорт",
    aRoleHintT: "Видит только свои группы: отчёты, домашние задания, ученики.",
    aRoleHintS: "Видит все группы центра и может заполнять отчёты в любой.", aTheirGroups: "Группы учителя",
    aNoGroups: "Групп пока нет — назначьте учителя в карточке группы.",
    aAnnounceAsk: "Отправить всем учителям, ученикам с кабинетом и менеджеру сообщение с кнопкой «Зайти в мини-приложение»? Старые кнопки под строкой ввода у них исчезнут."
  }, uz: {} });

  var WD = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"];
  var A = null;          // данные настроек (с бота или демо)

  var DEMO = {
    owner: 1,
    t: [[1, 600001, "Дилноза Абдуллаева", "ru", "teacher", 1, 2], [2, 600002, "Бахтиёр Рахимов", "uz", "teacher", 1, 2],
        [3, 600003, "Гульнора Саидова", "ru", "teacher", 1, 2], [5, 600005, "Саида Каримова", "ru", "support", 1, 0],
        [6, 600006, "Отабек Юлдашев", "uz", "teacher", 0, 0]],
    g: [[1, "10-А", "en", 1, 6, "2026-09-01", "1,3,5", "15:00", 14, "2026-11-01"], [2, "Kids-2", "en", 1, 4, "2026-09-01", "2,4", "16:00", 11, "2026-09-01"],
        [3, "11-Б", "en", 2, 8, "2026-09-15", "1,3,5", "17:00", 12, "2026-11-15"], [5, "М-5", "math", 3, 25, "2026-09-01", "2,4,6", "14:00", 13, "2026-09-01"]],
    sj: [["en", "Английский", 1], ["math", "Математика", 1], ["ru", "Русский", 0], ["ko", "Корейский", 0], ["ar", "Арабский", 0]],
    st: { en: [[1, "Starter", "Для детей", null, null, 0], [4, "Roundup 3", "Для детей", null, null, 0], [6, "Курс A1", "Основной курс", 60, 100, 1],
               [7, "Курс A2", "Основной курс", 60, 100, 1], [8, "Курс B1", "Основной курс", null, null, 1]],
          math: [[24, "4 класс", "1–4 класс", null, null, 0], [25, "5 класс", "5–8 класс", null, null, 0]] },
    set: [["center_name", "Название центра (на карточке)", "text", "Учебный центр"], ["reminder_day", "День напоминания учителям", "weekday", "6"],
          ["reminder_time", "Время напоминания (не позже 21:00)", "time21", "18:00"], ["backup_time", "Время ежедневного бэкапа", "time", "21:30"],
          ["summary_time", "Время сводки владельцу (в день напоминаний)", "time", "20:00"],
          ["rate_limit_per_min", "Сколько сообщений в минуту от одного человека принимать", "int:10:200", "30"],
          ["url_safe_length", "Длина ссылки формы, после которой форма делится на части", "int:800:8000", "1800"],
          ["hint_absent_streak", "Подсказка: пропусков подряд", "int:1:10", "2"], ["hint_homework_weeks", "Подсказка: недель подряд слабой домашки", "int:1:8", "2"],
          ["attendance_on", "Посещаемость в боте", "bool", "0"], ["students_app_on", "Кабинет ученика (подключение по приглашениям)", "bool", "1"],
          ["xp_daily_cap", "Очков практики ученику в день, не больше", "int:20:1000", "150"]],
    q: [[1, "homework", "*", "Домашнее задание", "Uy vazifasi", ["не сделано", "частично", "с ошибками", "хорошо"], ["bajarilmagan", "qisman", "xatolar bilan", "yaxshi"], 1, 0, null, null],
        [3, "words", "en,ar,ru,ko", "Новые слова", "Yangi soʻzlar", ["не выучены", "часть", "большинство", "все"], ["yodlanmagan", "qismi", "koʻpi", "hammasi"], 1, 0, null, null],
        [5, "speaking", "en,ar,ru,ko", "Говорение", "Gapirish", ["молчит", "слова", "фразы", "свободно"], ["jim", "soʻzlar", "iboralar", "erkin"], 1, 1, 20, 90],
        [2, "classwork", "*", "Работа на уроке", "Darsdagi ish", ["пассивен", "по вопросу", "активен", "помогает"], ["passiv", "soʻralganda", "faol", "yordam beradi"], 0, 0, null, null]],
    ph: [[1, "Молодец!", "Barakalla!", 1], [2, "Старается на уроке.", "Darsda harakat qiladi.", 1]],
    gl: [[1, "*", "Делать домашнее задание вовремя", "Uy vazifasini oʻz vaqtida bajarish", 1], [2, "en", "Учить по 10 новых слов в день", "Kuniga 10 ta yangi soʻz yodlash", 1]],
    mg: [0, ""], bk: [1, 1, "2026-12-21T21:30:02"]
  };

  // ---------------------------------------------------------------- общие части

  function send(op, extra) {
    if (SB.demoMode) { SB.toast(t("oDemo"), true); return; }
    var body = { v: 1, u: SB.uuid(), t: "adm", op: op };
    Object.keys(extra || {}).forEach(function (k) { body[k] = extra[k]; });
    SB.send(body);
  }
  function teacherName(id) { var x = A.t.filter(function (r) { return r[0] === id; })[0]; return x ? x[2] : t("aNoTeacher"); }
  function subjectName(code) { var x = A.sj.filter(function (r) { return r[0] === code; })[0]; return x ? x[1] : code; }
  function stageOf(id) {
    var out = null;
    Object.keys(A.st).forEach(function (sc) { A.st[sc].forEach(function (s) { if (s[0] === id) out = s; }); });
    return out;
  }
  function daysText(w) { return (w || "").split(",").filter(Boolean).map(function (d) { return WD[+d - 1]; }).join(", "); }
  function dmy(iso) { if (!iso) return ""; var p = iso.split("-"); return p[2] + "." + p[1] + "." + p[0]; }

  // Группа полей iOS: строки «подпись — значение»
  function formGroup(title, footer) {
    var wrap = el("div", "form-section");
    if (title) wrap.appendChild(el("div", "form-header", title));
    var g = el("div", "form-group");
    wrap.appendChild(g);
    if (footer) wrap.appendChild(el("div", "form-footer", footer));
    wrap.group = g;
    return wrap;
  }
  function inputRow(label, value, opts) {
    opts = opts || {};
    var row = el("label", "form-row");
    row.appendChild(el("span", "form-label", label));
    var input = el("input", "form-input");
    input.type = opts.type || "text";
    input.value = value === null || value === undefined ? "" : value;
    if (opts.placeholder) input.placeholder = opts.placeholder;
    if (opts.max) input.maxLength = opts.max;
    if (opts.inputmode) input.setAttribute("inputmode", opts.inputmode);
    row.appendChild(input);
    row.input = input;
    return row;
  }
  function selectRow(label, options, value) {
    var row = el("label", "form-row");
    row.appendChild(el("span", "form-label", label));
    var sel = el("select", "form-select");
    options.forEach(function (o) { sel.appendChild(new Option(o[1], String(o[0]))); });
    sel.value = String(value);
    row.appendChild(sel);
    row.input = sel;
    return row;
  }
  function switchRow(label, on, onChange) {
    var row = el("button", "form-row switch-row" + (on ? " on" : ""));
    row.type = "button";
    row.appendChild(el("span", "form-label grow", label));
    row.appendChild(el("span", "switch"));
    row.value = !!on;
    row.addEventListener("click", function () {
      row.value = !row.value;
      row.classList.toggle("on", row.value);
      SB.haptic("select");
      if (onChange) onChange(row.value);
    });
    return row;
  }
  function linkRow(iconName, tile, label, value, onClick) {
    var row = el("button", "form-row link-row");
    row.type = "button";
    if (iconName) {
      var ic = el("span", "cell-ic small " + tile);
      ic.appendChild(SB.icon(iconName));
      row.appendChild(ic);
    }
    row.appendChild(el("span", "form-label grow", label));
    if (value !== undefined && value !== null && value !== "") row.appendChild(el("span", "form-value", value));
    row.appendChild(SB.icon("chevron", "cell-chev"));
    row.addEventListener("click", function () { SB.haptic("select"); onClick(); });
    return row;
  }
  function daysPicker(value) {
    var chosen = (value || "").split(",").filter(Boolean);
    var box = el("div", "days-picker");
    WD.forEach(function (name, i) {
      var b = el("button", chosen.indexOf(String(i + 1)) >= 0 ? "on" : "", name);
      b.type = "button";
      b.addEventListener("click", function () {
        var k = String(i + 1), at = chosen.indexOf(k);
        if (at >= 0) chosen.splice(at, 1); else chosen.push(k);
        b.classList.toggle("on", at < 0);
        SB.haptic("select");
      });
      box.appendChild(b);
    });
    box.value = function () { return chosen.map(Number).sort().join(","); };
    return box;
  }
  // Сегменты iOS (выбор одного из двух-трёх): бегунок переезжает к выбранному
  function segRow(options, value, onChange) {
    var wrap = el("div", "form-row seg-row");
    var seg = el("div", "seg2 glass-seg");
    var ind = el("span", "seg-ind");
    seg.appendChild(ind);
    var buttons = [];
    var place = function () {
      var i = 0;
      options.forEach(function (o, k) { if (o[0] === wrap.value) i = k; });
      ind.style.width = "calc((100% - 4px) / " + options.length + ")";
      ind.style.transform = "translateX(" + (i * 100) + "%)";
      buttons.forEach(function (b, k) { b.classList.toggle("on", k === i); });
    };
    options.forEach(function (o) {
      var b = el("button", "seg-btn", o[1]);
      b.type = "button";
      b.addEventListener("click", function () {
        if (wrap.value === o[0]) return;
        wrap.value = o[0]; SB.haptic("select"); place();
        if (onChange) onChange(o[0]);
      });
      buttons.push(b);
      seg.appendChild(b);
    });
    wrap.appendChild(seg);
    wrap.value = value;
    place();
    return wrap;
  }
  function primary(text, onClick) {
    var b = el("button", "btn", text);
    b.type = "button";
    b.addEventListener("click", onClick);
    return b;
  }
  function destructive(text, onClick) {
    var b = el("button", "btn destructive", text);
    b.type = "button";
    b.addEventListener("click", onClick);
    return b;
  }

  // ---------------------------------------------------------------- группа

  function groupSheet(gid) {
    var g = gid ? A.g.filter(function (x) { return x[0] === gid; })[0] : null;
    SB.sheet(g ? t("aGroup") + " " + g[1] : t("aNewGroup"), function (body) {
      var main = formGroup();
      var name = inputRow(t("aName"), g ? g[1] : "", { max: 30, placeholder: "10-А" });
      main.group.appendChild(name);
      var subj = selectRow(t("aSubject"), A.sj.map(function (s) { return [s[0], s[1]]; }), g ? g[2] : A.sj[0][0]);
      if (g) subj.input.disabled = true;
      main.group.appendChild(subj);
      var teacher = selectRow(t("aTeacher"), [[0, t("aNoTeacher")]].concat(A.t.filter(function (x) { return x[5]; })
        .map(function (x) { return [x[0], x[2]]; })), g ? g[3] : 0);
      main.group.appendChild(teacher);
      var stageRow = el("div", "");
      main.group.appendChild(stageRow);
      var stage = null;
      var drawStages = function () {
        stageRow.innerHTML = "";
        var list = A.st[subj.input.value] || [];
        var has = A.sj.filter(function (s) { return s[0] === subj.input.value; })[0];
        if (!has || !has[2] || !list.length) { stage = null; return; }
        stage = selectRow(t("aStage"), list.map(function (s) { return [s[0], s[1] + (s[2] ? " · " + s[2] : "")]; }),
                          g ? g[4] : list[0][0]);
        stageRow.appendChild(stage);
      };
      subj.input.addEventListener("change", drawStages);
      drawStages();
      body.appendChild(main);
      var when = formGroup(t("aDays"));
      var days = daysPicker(g ? g[6] : "1,3,5");
      when.group.appendChild(days);
      var time = inputRow(t("aTime"), g ? g[7] : "15:00", { type: "time" });
      when.group.appendChild(time);
      var start = inputRow(t("aStart"), g ? g[5] : SB.localDate(), { type: "date" });
      when.group.appendChild(start);
      body.appendChild(when);
      body.appendChild(primary(g ? t("aSave") : t("aCreate"), function () {
        var data = { name: name.input.value, weekdays: days.value(), lesson_time: time.input.value,
                     start_date: start.input.value, teacher_id: +teacher.input.value };
        if (stage) data.stage_id = +stage.input.value;
        if (g) { data.id = g[0]; send("group_edit", data); }
        else { data.subject = subj.input.value; send("group_add", data); }
      }));
      if (g) body.appendChild(destructive(t("aArchive"), function () {
        SB.confirm(t("aArchiveAsk", { n: g[1] }), function (ok) { if (ok) send("group_archive", { id: g[0] }); });
      }));
    });
  }

  // ---------------------------------------------------------------- учитель

  function teacherSheet(tid) {
    var x = tid ? A.t.filter(function (r) { return r[0] === tid; })[0] : null;
    SB.sheet(x ? x[2] : t("aNewTeacher"), function (body) {
      var main = formGroup(null, x ? null : t("aTgHint"));
      var tg = inputRow(t("aTg"), x ? x[1] : "", { inputmode: "numeric", placeholder: "123456789" });
      if (x) tg.input.disabled = true;
      main.group.appendChild(tg);
      var name = inputRow(t("aFullName"), x ? x[2] : "", { max: 60 });
      main.group.appendChild(name);
      var lang = selectRow(t("aLang"), [["ru", "Русский"], ["uz", "Oʻzbekcha"]], x ? x[3] : "ru");
      main.group.appendChild(lang);
      body.appendChild(main);
      var start = x && x[4] === "support" ? "support" : "teacher";
      var roles = formGroup(t("aRole"), start === "support" ? t("aRoleHintS") : t("aRoleHintT"));
      var foot = roles.lastChild;
      var role = segRow([["teacher", t("aRoleTeacher")], ["support", t("aRoleSupport")]], start, function (v) {
        foot.textContent = v === "support" ? t("aRoleHintS") : t("aRoleHintT");
      });
      roles.group.appendChild(role);
      var active = null;
      if (x) { active = switchRow(t("aActive"), !!x[5]); roles.group.appendChild(active); }
      body.appendChild(roles);
      if (x) {
        var mine = A.g.filter(function (g) { return g[3] === x[0]; });
        var grp = formGroup(t("aTheirGroups"), mine.length ? null : t("aNoGroups"));
        mine.forEach(function (g) {
          grp.group.appendChild(linkRow(null, "", g[1], subjectName(g[2]) + (daysText(g[6]) ? " · " + daysText(g[6]) : ""),
                                        function () { groupSheet(g[0]); }));
        });
        body.appendChild(grp);
      }
      body.appendChild(primary(x ? t("aSave") : t("aCreate"), function () {
        if (x) {
          send("teacher_edit", { id: x[0], name: name.input.value, lang: lang.input.value,
                                 role: role.value, active: active.value ? 1 : 0 });
        } else {
          var id = parseInt(tg.input.value.replace(/\D/g, ""), 10);
          send("teacher_add", { tg: isNaN(id) ? 0 : id, name: name.input.value, lang: lang.input.value, role: role.value });
        }
      }));
    });
  }

  // ---------------------------------------------------------------- «Ещё»: настройки

  function settingValue(s) {
    var kind = s[2], v = s[3];
    if (kind === "bool") return v === "1" ? t("aOn") : t("aOff");
    if (kind === "weekday") return WD[(+v || 1) - 1];
    return v;
  }
  function settingSheet(s) {
    if (s[2] === "bool") return send("setting", { key: s[0], value: s[3] === "1" ? "0" : "1" });
    SB.sheet(s[1], function (body) {
      var grp = formGroup();
      var control;
      if (s[2] === "weekday") {
        control = selectRow(t("aDays"), WD.map(function (n, i) { return [i + 1, n]; }), s[3] || 1);
      } else if (s[2].indexOf("time") === 0) {
        control = inputRow(t("aTime"), s[3], { type: "time" });
      } else if (s[2].indexOf("int") === 0) {
        var lim = s[2].split(":");
        control = inputRow(lim[1] + "–" + lim[2], s[3], { inputmode: "numeric" });
      } else {
        control = inputRow(t("aName"), s[3], { max: 60 });
      }
      grp.group.appendChild(control);
      body.appendChild(grp);
      body.appendChild(primary(t("aSave"), function () { send("setting", { key: s[0], value: String(control.input.value) }); }));
    });
  }

  function questionSheet(q) {
    SB.sheet(q[3], function (body) {
      var flags = formGroup(null, q[9] !== null || q[10] !== null ? t("aStageRule") : null);
      var shown = switchRow(t("aShown"), !!q[7]);
      flags.group.appendChild(shown);
      var opt = switchRow(t("aOptional"), !!q[8]);
      if (q[10] === null) flags.group.appendChild(opt);
      body.appendChild(flags);
      var texts = formGroup(t("aQuestions"));
      var ru = inputRow(t("aTextRu"), q[3], { max: 60 });
      var uz = inputRow(t("aTextUz"), q[4], { max: 60 });
      texts.group.appendChild(ru);
      texts.group.appendChild(uz);
      body.appendChild(texts);
      var opts = formGroup(t("aOptions") + " · RU", t("aOptHint"));
      var ruOpts = q[5].map(function (o, i) { var r = inputRow(String(i), o, { max: 50 }); opts.group.appendChild(r); return r; });
      body.appendChild(opts);
      var optsUz = formGroup(t("aOptions") + " · UZ");
      var uzOpts = q[6].map(function (o, i) { var r = inputRow(String(i), o, { max: 50 }); optsUz.group.appendChild(r); return r; });
      body.appendChild(optsUz);
      body.appendChild(primary(t("aSave"), function () {
        var data = { id: q[0], active: shown.value ? 1 : 0, text_ru: ru.input.value, text_uz: uz.input.value,
                     opts_ru: ruOpts.map(function (r) { return r.input.value; }), opts_uz: uzOpts.map(function (r) { return r.input.value; }) };
        if (q[10] === null) data.optional = opt.value ? 1 : 0;
        send("question", data);
      }));
    });
  }

  function textListSheet(title, rows, opAdd, opEdit, withSubject) {
    SB.sheet(title, function (body) {
      var list = formGroup();
      rows.forEach(function (r) {
        var ru = withSubject ? r[2] : r[1], active = withSubject ? r[4] : r[3];
        list.group.appendChild(switchRow(ru, !!active, function (on) { send(opEdit, { id: r[0], active: on ? 1 : 0 }); }));
      });
      body.appendChild(list);
      var add = formGroup(t("aAdd"));
      var ru = inputRow(t("aTextRu"), "", { max: 80 });
      var uz = inputRow(t("aTextUz"), "", { max: 80 });
      add.group.appendChild(ru);
      add.group.appendChild(uz);
      var subj = null;
      if (withSubject) {
        subj = selectRow(t("aSubject"), [["*", t("aSubjectsAll")]].concat(A.sj.map(function (s) { return [s[0], s[1]]; })), "*");
        add.group.appendChild(subj);
      }
      body.appendChild(add);
      body.appendChild(primary(t("aAdd"), function () {
        var data = { text_ru: ru.input.value, text_uz: uz.input.value };
        if (subj) data.subjects = subj.input.value;
        send(opAdd, data);
      }));
    });
  }

  function scoresSheet() {
    SB.sheet(t("aScores"), function (body) {
      Object.keys(A.st).forEach(function (sc) {
        var stages = A.st[sc].filter(function (s) { return s[5]; });
        if (!stages.length) return;
        var grp = formGroup(subjectName(sc), null);
        stages.forEach(function (s) {
          grp.group.appendChild(linkRow(null, "", s[1], s[3] !== null && s[3] !== undefined ? s[3] + " / " + s[4] : "—", function () {
            SB.sheet(s[1], function (b2) {
              var g2 = formGroup(null, t("aScoresHint"));
              var ps = inputRow(t("aPass"), s[3], { inputmode: "decimal" });
              var mx = inputRow(t("aMax"), s[4] || 100, { inputmode: "decimal" });
              g2.group.appendChild(ps);
              g2.group.appendChild(mx);
              b2.appendChild(g2);
              b2.appendChild(primary(t("aSave"), function () {
                send("scores", { id: s[0], pass: parseFloat(ps.input.value), max: parseFloat(mx.input.value) });
              }));
            });
          }));
        });
        body.appendChild(grp);
      });
    });
  }

  function managerSheet() {
    SB.sheet(t("aManager"), function (body) {
      if (!A.owner) { body.appendChild(el("p", "hint", t("aOwnerOnly"))); return; }
      var grp = formGroup(null, t("aManagerHint"));
      var tg = inputRow(t("aTg"), A.mg[0] || "", { inputmode: "numeric" });
      var name = inputRow(t("aFullName"), A.mg[1] || "", { max: 60 });
      grp.group.appendChild(tg);
      grp.group.appendChild(name);
      body.appendChild(grp);
      body.appendChild(primary(t("aSave"), function () {
        var id = parseInt(tg.input.value.replace(/\D/g, ""), 10);
        send("manager", { tg: isNaN(id) ? -1 : id, name: name.input.value });
      }));
      if (A.mg[0]) body.appendChild(destructive(t("aRemove"), function () { send("manager", { tg: 0 }); }));
    });
  }

  function excelSheet() {
    SB.sheet(t("aExcel"), function (body) {
      var grp = formGroup();
      grp.group.appendChild(linkRow("download", "tile-green", t("aExcelTemplate"), "", function () { send("excel_template"); }));
      var file = el("input", "hidden");
      file.type = "file";
      file.accept = ".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
      grp.group.appendChild(linkRow("file", "tile-blue", t("aExcelUpload"), "", function () { file.click(); }));
      body.appendChild(grp);
      body.appendChild(file);
      var out = el("div", "excel-out");
      body.appendChild(out);
      file.addEventListener("change", function () {
        var f = file.files && file.files[0];
        if (!f) return;
        if (SB.demoMode) { SB.toast(t("oDemo"), true); return; }
        out.innerHTML = "";
        out.appendChild(SB.spinner());
        out.appendChild(el("span", "hint", " " + t("aReading")));
        var reader = new FileReader();
        reader.onload = function () {
          var b64 = String(reader.result).split(",")[1] || "";
          SB.apiCall("POST", "/api/excel", { file: b64 }).then(function (res) {
            out.innerHTML = "";
            out.appendChild(el("pre", "excel-preview", res.text || ""));
            if (res.ok && res.can_apply) out.appendChild(primary(t("aExcelApply"), function () {
              SB.hud(true);
              SB.apiCall("POST", "/api/excel", { apply: 1 }).then(function (r2) {
                SB.hud(false);
                SB.notice(!!r2.ok, r2.ok ? t("apiSaved") : t("apiRejected"), r2.text);
                if (r2.ok) SB.refresh();
              });
            }));
          }).catch(function () { out.innerHTML = ""; out.appendChild(el("p", "hint", t("apiOffline"))); });
        };
        reader.readAsDataURL(f);
      });
    });
  }

  function commandRow(iconName, tile, label, kind, ask) {
    return linkRow(iconName, tile, label, "", function () {
      var run = function () {
        if (SB.demoMode) { SB.toast(t("oDemo"), true); return; }
        SB.send({ v: 1, u: SB.uuid(), t: kind });
      };
      if (ask) SB.confirm(ask, function (ok) { if (ok) run(); }); else run();
    });
  }

  function moreTab(box) {
    var head = el("div", "large-title");
    head.appendChild(el("h1", "", t("oMore")));
    box.appendChild(head);
    var set = {};
    A.set.forEach(function (s) { set[s[0]] = s; });
    var row = function (key, iconName, tile) {
      var s = set[key];
      return s ? linkRow(iconName, tile, s[1].replace(/ \(.*\)$/, ""), settingValue(s), function () { settingSheet(s); }) : null;
    };
    var add = function (grp, r) { if (r) grp.group.appendChild(r); };

    var center = formGroup(t("aCenter"));
    add(center, row("center_name", "building", "tile-blue"));
    center.group.appendChild(linkRow("user", "tile-indigo", t("aManager"), A.mg[0] ? A.mg[1] : t("aManagerNone"), managerSheet));
    box.appendChild(center);

    var rep = formGroup(t("aReports"));
    rep.group.appendChild(linkRow("report", "tile-orange", t("aQuestions"), String(A.q.filter(function (q) { return q[7]; }).length),
      function () {
        SB.sheet(t("aQuestions"), function (body) {
          var grp = formGroup();
          A.q.forEach(function (q) {
            grp.group.appendChild(linkRow(null, "", q[3], q[7] ? (q[8] && q[10] === null ? t("aOptional").toLowerCase() : "") : t("aDisabled"),
                                          function () { questionSheet(q); }));
          });
          body.appendChild(grp);
        });
      }));
    rep.group.appendChild(linkRow("pen", "tile-teal", t("aPhrases"), String(A.ph.filter(function (x) { return x[3]; }).length),
      function () { textListSheet(t("aPhrases"), A.ph, "phrase_add", "phrase_edit", false); }));
    rep.group.appendChild(linkRow("target", "tile-purple", t("aGoals"), String(A.gl.filter(function (x) { return x[4]; }).length),
      function () { textListSheet(t("aGoals"), A.gl, "goal_add", "goal_edit", true); }));
    rep.group.appendChild(linkRow("cap", "tile-pink", t("aScores"), "", scoresSheet));
    add(rep, row("attendance_on", "checkbox", "tile-green"));
    box.appendChild(rep);

    var stu = formGroup(t("aStudentsSec"));
    add(stu, row("students_app_on", "cap", "tile-green"));
    add(stu, row("xp_daily_cap", "award", "tile-yellow"));
    box.appendChild(stu);

    var sch = formGroup(t("aSchedule"));
    add(sch, row("reminder_day", "calendar", "tile-red"));
    add(sch, row("reminder_time", "bell", "tile-red"));
    add(sch, row("summary_time", "file", "tile-blue"));
    add(sch, row("backup_time", "database", "tile-gray"));
    box.appendChild(sch);

    var hints = formGroup(t("aHints"));
    A.set.forEach(function (s) { if (s[0].indexOf("hint_") === 0) hints.group.appendChild(linkRow(null, "", s[1].replace("Подсказка: ", "").replace("Похвала: ", ""), settingValue(s), function () { settingSheet(s); })); });
    if (hints.group.children.length) box.appendChild(hints);

    var cmd = formGroup(t("aCommands"));
    cmd.group.appendChild(commandRow("bell", "tile-orange", t("aRemind"), "o_remind", t("oRemindAsk")));
    cmd.group.appendChild(commandRow("file", "tile-blue", t("aSummary"), "o_summary"));
    cmd.group.appendChild(commandRow("download", "tile-green", t("aExport"), "o_export"));
    cmd.group.appendChild(commandRow("database", "tile-gray", t("aBackupNow"), "o_backup"));
    cmd.group.appendChild(linkRow("layers", "tile-teal", t("aExcel"), "", excelSheet));
    cmd.group.appendChild(linkRow("send", "tile-indigo", t("aAnnounce"), "", function () {
      SB.confirm(t("aAnnounceAsk"), function (ok) { if (ok) send("announce"); });
    }));
    box.appendChild(cmd);

    var about = formGroup(t("aAbout"));
    about.group.appendChild(infoRow(t("aVersion"), A.ver || ""));
    about.group.appendChild(infoRow(t("aBackup"), A.bk[2] ? A.bk[2].replace("T", " ").slice(0, 16) : t("aBackupNever")));
    if (SB.multiRole()) about.group.appendChild(linkRow("repeat", "tile-gray", t("aSwitch"), "", function () {
      location.replace("../?api=" + encodeURIComponent(SB.api()) + "&pick=1");
    }));
    box.appendChild(about);
    box.appendChild(el("p", "hint center footer", t("oDataAt2")));
  }
  function infoRow(label, value) {
    var r = el("div", "form-row");
    r.appendChild(el("span", "form-label grow", label));
    r.appendChild(el("span", "form-value", value));
    return r;
  }

  window.SBAdmin = {
    demo: DEMO,
    get: function (done) {
      if (A) return done(A);
      if (SB.demoMode && /[?&]manager\b/.test(location.search)) { A = JSON.parse(JSON.stringify(DEMO)); A.owner = 0; A.mg = [700001, "Сабина Менеджерова"]; return done(A); }
      if (SB.demoMode || !SB.api()) { A = DEMO; return done(A); }
      SB.apiView("admin").then(function (data) { A = data; done(A); })
        .catch(function () { SB.notice(false, t("apiOffline"), ""); });
    },
    reset: function () { A = null; },
    groupSheet: function (id) { window.SBAdmin.get(function () { groupSheet(id); }); },
    teacherSheet: function (id) { window.SBAdmin.get(function () { teacherSheet(id); }); },
    teacherIdByTg: function (tg) { var x = A && A.t.filter(function (r) { return r[1] === tg; })[0]; return x ? x[0] : null; },
    moreTab: function (box) { window.SBAdmin.get(function () { moreTab(box); }); },
    switchRow: switchRow,
    managerSheet: function () { window.SBAdmin.get(function () { managerSheet(); }); },
    teachers: function () { return A ? A.t : []; },
    groupName: function (id) { var g = A && A.g.filter(function (x) { return x[0] === id; })[0]; return g ? g[1] : ""; },
    labels: { days: daysText, date: dmy, teacher: function (id) { return A ? teacherName(id) : ""; }, stage: function (id) { var s = A && stageOf(id); return s ? s[1] : ""; } }
  };
})();
