/*
 * «Ученики центра» — раздел руководителя (владелец и менеджер). Открывается кнопкой
 * «🎓 Ученики центра» под полем ввода; данные приходят в ссылке (f = "ostu").
 *
 * Все ученики центра в одном списке: поиск, фильтры, группа, станция, согласие, кабинет.
 * Изменения копятся на телефоне и уходят боту одной отправкой (sendData, тип "os", до 40 изменений):
 * add, edit, enroll, unenroll, move, stage, archive, invite, unlink. Бот проверяет каждое.
 */
(function () {
  "use strict";
  var el = SB.el, t = SB.t;

  SB.addTexts({
    ru: {
      uTitle: "Ученики центра", uTotal: "{n} учеников", uPart: "Часть {i} из {n}: {a}–{b}", uSearch: "Поиск по имени",
      uAll: "Все", uNoGroup: "Без группы", uNotLinked: "Без кабинета", uNoConsent: "Без согласия", uChanged: "Изменённые",
      uAllGroups: "Все группы", uAdd: "Добавить ученика", uNobody: "Никого не найдено.",
      uLinked: "кабинет", uConsentNo: "нет согласия", uNoGroups: "без группы", uArchived: "в архив",
      uSave: "Сохранить изменения ({n})", uSaved: "Отправлено боту",
      uName: "Имя и фамилия", uLang: "Язык карточки родителям", uConsent: "Родитель согласен на карточки",
      uGroups: "Группы", uEnroll: "Записать в группу", uChoose: "Выберите группу", uRemove: "Убрать", uMoveTo: "Перевести в…",
      uStation: "Станция: {s}", uCabinet: "Кабинет ученика", uCabYes: "подключён к боту", uCabNo: "не подключён",
      uInvite: "Прислать приглашение", uInvited: "приглашение будет в чате", uUnlink: "Отключить кабинет",
      uArchive: "В архив", uArchiveAsk: "Отправить {n} в архив? Ученик уйдёт из всех групп, кабинет отключится. История сохранится.",
      uDone: "Готово", uCancelChanges: "Отменить изменения ученика", uNewGroup: "Группа",
      uNameBad: "Нужно имя и фамилия: от 3 до 60 знаков, без цифр.", uTooMany: "Сразу можно сохранить до 40 изменений — сохраните эти.",
      uArchivedNote: "В архиве учеников: {n} (в меню бота → Ученики)", uAppOff: "Кабинет ученика выключен в настройках.",
      uDemo: "Демо: все имена выдуманы, сохранение не работает", uPending: "Не сохранено изменений: {n}",
      uNew: "новый", uGroupsN: "групп: {n}", uKeep: "Изменения хранятся на этом телефоне, пока вы их не сохраните."
    },
    uz: {}
  });

  var D, demo = false, app = document.getElementById("app");
  var ops = {};          // ключ -> изменение (["edit", ...] и т. п.)
  var order = [];        // порядок ключей
  var filter = "all", gFilter = 0, query = "";

  var DEMO = {
    v: 3, f: "ostu", lang: "ru", today: SB.localDate(), center: "Учебный центр", app: 1, ar: 6, total: 9,
    sj: [["en", "Английский", 1], ["math", "Математика", 1], ["ru", "Русский", 0], ["ko", "Корейский", 0]],
    stg: { en: [[6, "Курс A1", "Основной курс"], [7, "Курс A2", "Основной курс"], [8, "Курс B1", "Основной курс"]],
           math: [[24, "4 класс", "1–4 класс"], [25, "5 класс", "5–8 класс"]] },
    gr: [[1, "10-А", "en", "Дилноза А.", 6, 4], [2, "11-Б", "en", "Бахтиёр Р.", 8, 2], [5, "М-5", "math", "Гульнора С.", 25, 3],
         [7, "Рус-1", "ru", "Сардор К.", 0, 1]],
    s: [[11, "Азиз Каримов", "uz", 1, 1, [1, 5], [6, 25]], [12, "Мадина Юсупова", "ru", 1, 1, [1], [6]],
        [13, "Жасур Ахмедов", "uz", 0, 0, [1], [6]], [14, "Камила Рахимова", "ru", 1, 0, [1, 7], [6]],
        [15, "Отабек Саидов", "uz", 1, 0, [2], [8]], [16, "Севара Олимова", "ru", 1, 1, [2, 5], [8, 25]],
        [17, "Тимур Назаров", "ru", 1, 0, [5], [25]], [18, "Лола Турсунова", "uz", 0, 0, [], []],
        [19, "Бехруз Умаров", "ru", 1, 0, [], []]]
  };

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
  function group(id) { return D.gr.filter(function (g) { return g[0] === id; })[0]; }
  function stage(id) {
    var out = null;
    Object.keys(D.stg).forEach(function (sc) { D.stg[sc].forEach(function (s) { if (s[0] === id) out = [sc, s]; }); });
    return out;
  }
  function cleanName(v) {
    var s = (v || "").replace(/\s+/g, " ").trim();
    return s.length >= 3 && s.length <= 60 && !/\d/.test(s) ? s : null;
  }
  function count() { return order.length; }
  function draftKey() { return "ostu:" + (D.part ? D.part[0] : 1); }
  function persist() { SB.draftSet(draftKey(), { ops: ops, order: order, adds: adds }); }
  function put(key, op) {
    if (!(key in ops)) order.push(key);
    ops[key] = op;
    persist();
    saveButton();
  }
  function drop(key) {
    if (!(key in ops)) return;
    delete ops[key];
    order.splice(order.indexOf(key), 1);
    persist();
    saveButton();
  }
  function changed(sid) { return order.some(function (k) { return k.split(":")[1] === String(sid); }); }
  var adds = [];          // новые ученики, которых ещё нет в базе (показываются в списке)

  // ---------------------------------------------------------------- список

  function render() {
    app.innerHTML = "";
    var box = el("div", "screen u-screen");
    app.appendChild(box);
    var head = el("div", "tabhead");
    var tr = el("div", "title-row");
    tr.appendChild(SB.logo());
    tr.appendChild(el("h1", "", t("uTitle")));
    head.appendChild(tr);
    head.appendChild(el("span", "group-chip", t("uTotal", { n: D.total || D.s.length })));
    box.appendChild(head);
    if (demo) box.appendChild(el("p", "hint", t("uDemo")));
    if (D.part) box.appendChild(el("p", "hint", t("uPart", { i: D.part[0], n: D.part[1], a: D.part[2], b: D.part[3] })));

    var search = el("input", "u-search");
    search.type = "search";
    search.placeholder = t("uSearch");
    search.value = query;
    box.appendChild(search);

    var chips = el("div", "filters");
    [["all", t("uAll")], ["nogroup", t("uNoGroup")], ["nolink", t("uNotLinked")], ["noconsent", t("uNoConsent")],
     ["changed", t("uChanged")]].forEach(function (f) {
      var b = btn("fchip" + (filter === f[0] ? " on" : ""), f[1], function () { filter = f[0]; SB.haptic("select"); draw(); mark(); });
      b.dataset.f = f[0];
      chips.appendChild(b);
    });
    box.appendChild(chips);
    var gsel = el("select", "u-select");
    gsel.appendChild(new Option(t("uAllGroups"), "0"));
    D.gr.forEach(function (g) { gsel.appendChild(new Option(g[1] + " — " + g[3], String(g[0]))); });
    gsel.value = String(gFilter);
    gsel.addEventListener("change", function () { gFilter = +gsel.value; draw(); });
    box.appendChild(gsel);

    box.appendChild(btn("btn ghost u-add", t("uAdd"), addSheet, "plus"));
    var list = el("div", "u-list");
    box.appendChild(list);
    if (D.ar) box.appendChild(el("p", "hint", t("uArchivedNote", { n: D.ar })));
    if (!D.app) box.appendChild(el("p", "hint", t("uAppOff")));
    box.appendChild(el("p", "hint", t("uKeep")));

    function mark() {
      Array.prototype.forEach.call(chips.children, function (b) { b.classList.toggle("on", b.dataset.f === filter); });
    }
    function draw() {
      list.innerHTML = "";
      var q = query.toLowerCase();
      var rows = D.s.filter(function (s) {
        if (q && s[1].toLowerCase().indexOf(q) < 0) return false;
        if (gFilter && s[5].indexOf(gFilter) < 0) return false;
        if (filter === "nogroup") return !s[5].length;
        if (filter === "nolink") return !s[4];
        if (filter === "noconsent") return !s[3];
        if (filter === "changed") return changed(s[0]);
        return true;
      });
      adds.forEach(function (a, i) { if (!q || a[1].toLowerCase().indexOf(q) >= 0) list.appendChild(addRow(a, i)); });
      if (!rows.length && !adds.length) list.appendChild(el("div", "empty-state", t("uNobody")));
      rows.slice(0, 300).forEach(function (s) { list.appendChild(row(s)); });
    }
    search.addEventListener("input", function () { query = search.value.trim(); draw(); });
    draw();
    render.redraw = draw;
  }

  function row(s) {
    var b = el("button", "u-row" + (changed(s[0]) ? " changed" : "") + (s.archived ? " archived" : ""));
    b.type = "button";
    b.appendChild(SB.avatar(s[1], s[0]));
    var mid = el("span", "grow");
    mid.appendChild(el("b", "", s[1]));
    var meta = el("span", "meta");
    if (s.archived) meta.appendChild(el("span", "mini-chip warn", t("uArchived")));
    if (!s[5].length) meta.appendChild(el("span", "mini-chip todo", t("uNoGroups")));
    s[5].forEach(function (gid) { var g = group(gid); if (g) meta.appendChild(el("span", "mini-chip", g[1])); });
    s[6].forEach(function (sid) { var st = stage(sid); if (st) meta.appendChild(it("span", "mini-chip", "map", st[1][1])); });
    if (!s[3]) meta.appendChild(it("span", "mini-chip warn", "alert", t("uConsentNo")));
    if (s[4]) meta.appendChild(it("span", "mini-chip ok", "check", t("uLinked")));
    mid.appendChild(meta);
    b.appendChild(mid);
    b.appendChild(SB.icon("chevron"));
    b.addEventListener("click", function () { studentSheet(s); });
    return b;
  }

  function addRow(a, i) {
    var r = el("div", "u-row changed");
    r.appendChild(SB.avatar(a[1], 0));
    var mid = el("span", "grow");
    mid.appendChild(el("b", "", a[1]));
    var meta = el("span", "meta");
    meta.appendChild(el("span", "mini-chip ok", t("uNew")));
    var g = group(a[4]);
    meta.appendChild(el("span", "mini-chip" + (g ? "" : " todo"), g ? g[1] : t("uNoGroups")));
    mid.appendChild(meta);
    r.appendChild(mid);
    r.appendChild(btn("icon-btn quiet", "", function () { adds.splice(i, 1); drop("add:n" + a[5]); render.redraw(); }, "close"));
    return r;
  }

  // ---------------------------------------------------------------- карточка ученика

  function studentSheet(s) {
    SB.sheet(s[1], function (body, close) {
      var cur = { name: s[1], lang: s[2], consent: s[3] };
      body.appendChild(el("label", "field-label", t("uName")));
      var name = el("input", "");
      name.type = "text"; name.maxLength = 60; name.value = s[1];
      body.appendChild(name);
      body.appendChild(el("label", "field-label", t("uLang")));
      body.appendChild(langSeg(cur.lang, function (v) { cur.lang = v; }));
      body.appendChild(toggleRow(t("uConsent"), !!cur.consent, function (v) { cur.consent = v ? 1 : 0; }));

      // группы
      body.appendChild(el("label", "field-label", t("uGroups")));
      var gl = el("div", "u-groups");
      var drawGroups = function () {
        gl.innerHTML = "";
        s[5].forEach(function (gid) {
          var g = group(gid);
          if (!g) return;
          var r = el("div", "u-grow");
          r.appendChild(el("span", "grow", g[1] + " — " + g[3]));
          var mv = el("select", "u-select small");
          mv.appendChild(new Option(t("uMoveTo"), ""));
          D.gr.forEach(function (x) { if (x[0] !== gid && s[5].indexOf(x[0]) < 0) mv.appendChild(new Option(x[1], String(x[0]))); });
          mv.addEventListener("change", function () {
            var to = +mv.value;
            if (!to) return;
            put("move:" + s[0] + ":" + gid, ["move", s[0], gid, to]);
            s[5] = s[5].map(function (x) { return x === gid ? to : x; });
            SB.haptic("success"); drawGroups();
          });
          r.appendChild(mv);
          r.appendChild(btn("small-btn", t("uRemove"), function () {
            put("unenroll:" + s[0] + ":" + gid, ["unenroll", s[0], gid]);
            s[5] = s[5].filter(function (x) { return x !== gid; });
            SB.haptic("warning"); drawGroups();
          }));
          gl.appendChild(r);
        });
        var add = el("select", "u-select");
        add.appendChild(new Option(t("uEnroll"), ""));
        D.gr.forEach(function (x) { if (s[5].indexOf(x[0]) < 0) add.appendChild(new Option(x[1] + " — " + x[3], String(x[0]))); });
        add.addEventListener("change", function () {
          var gid = +add.value;
          if (!gid) return;
          put("enroll:" + s[0] + ":" + gid, ["enroll", s[0], gid]);
          s[5] = s[5].concat([gid]);
          SB.haptic("success"); drawGroups();
        });
        gl.appendChild(add);
      };
      drawGroups();
      body.appendChild(gl);

      // станции по предметам с картой
      Object.keys(D.stg).forEach(function (sc) {
        var subj = D.sj.filter(function (x) { return x[0] === sc; })[0];
        var curStage = s[6].filter(function (id) { var st = stage(id); return st && st[0] === sc; })[0];
        var inSubject = s[5].some(function (gid) { var g = group(gid); return g && g[2] === sc; });
        if (!curStage && !inSubject) return;
        body.appendChild(el("label", "field-label", (subj ? subj[1] : sc) + " — " + t("uStation", { s: "" }).replace(/:\s*$/, "")));
        var sel = el("select", "u-select");
        if (!curStage) sel.appendChild(new Option("—", ""));
        D.stg[sc].forEach(function (st) { sel.appendChild(new Option(st[1] + (st[2] ? " (" + st[2] + ")" : ""), String(st[0]))); });
        sel.value = curStage ? String(curStage) : "";
        sel.addEventListener("change", function () {
          var id = +sel.value;
          if (!id) return;
          put("stage:" + s[0] + ":" + sc, ["stage", s[0], id]);
          s[6] = s[6].filter(function (x) { var st = stage(x); return !st || st[0] !== sc; }).concat([id]);
          SB.haptic("success");
        });
        body.appendChild(sel);
      });

      // кабинет
      body.appendChild(el("label", "field-label", t("uCabinet")));
      var cab = el("div", "cab-line");
      cab.appendChild(SB.icon(s[4] ? "checkCircle" : "user"));
      cab.appendChild(el("span", "grow", s[4] ? t("uCabYes") : t("uCabNo")));
      body.appendChild(cab);
      var acts = el("div", "admin-acts");
      if (D.app) {
        var inv = btn("small-btn", ("invite:" + s[0]) in ops ? t("uInvited") : t("uInvite"), function () {
          put("invite:" + s[0], ["invite", s[0]]);
          inv.textContent = t("uInvited"); SB.haptic("success");
        }, "send");
        acts.appendChild(inv);
      }
      if (s[4]) acts.appendChild(btn("small-btn", t("uUnlink"), function () {
        put("unlink:" + s[0], ["unlink", s[0]]); s[4] = 0; SB.haptic("warning"); close(); render.redraw();
      }));
      acts.appendChild(btn("small-btn danger", t("uArchive"), function () {
        SB.confirm(t("uArchiveAsk", { n: s[1] }), function (ok) {
          if (!ok) return;
          put("archive:" + s[0], ["archive", s[0]]);
          s.archived = true; s[5] = []; SB.haptic("warning"); close(); render.redraw();
        });
      }));
      body.appendChild(acts);
      if (changed(s[0])) body.appendChild(btn("link", t("uCancelChanges"), function () {
        order.filter(function (k) { return k.split(":")[1] === String(s[0]); }).forEach(drop);
        SB.toast(t("uCancelChanges")); close(); location.reload();
      }));

      body.appendChild(btn("btn", t("uDone"), function () {
        var n = name.value.replace(/\s+/g, " ").trim();
        if (n !== s[1] || cur.lang !== s[2] || cur.consent !== s[3]) {
          var clean = cleanName(n);
          if (!clean) { SB.toast(t("uNameBad"), true); return; }
          put("edit:" + s[0], ["edit", s[0], clean, cur.lang, cur.consent]);
          s[1] = clean; s[2] = cur.lang; s[3] = cur.consent;
        }
        close();
        render.redraw();
      }, "check"));
    });
  }

  var addSeq = 0;
  function addSheet() {
    SB.sheet(t("uAdd"), function (body, close) {
      var st = { lang: "ru", consent: 1, gid: gFilter || 0 };
      body.appendChild(el("label", "field-label", t("uName")));
      var name = el("input", "");
      name.type = "text"; name.maxLength = 60;
      body.appendChild(name);
      body.appendChild(el("label", "field-label", t("uLang")));
      body.appendChild(langSeg(st.lang, function (v) { st.lang = v; }));
      body.appendChild(toggleRow(t("uConsent"), true, function (v) { st.consent = v ? 1 : 0; }));
      body.appendChild(el("label", "field-label", t("uNewGroup")));
      var sel = el("select", "u-select");
      sel.appendChild(new Option(t("uNoGroups"), "0"));
      D.gr.forEach(function (g) { sel.appendChild(new Option(g[1] + " — " + g[3], String(g[0]))); });
      sel.value = String(st.gid);
      sel.addEventListener("change", function () { st.gid = +sel.value; });
      body.appendChild(sel);
      body.appendChild(btn("btn", t("uAdd"), function () {
        var n = cleanName(name.value);
        if (!n) { SB.toast(t("uNameBad"), true); return; }
        var id = ++addSeq + "" + Date.now() % 100000;
        put("add:n" + id, ["add", n, st.lang, st.consent, st.gid]);
        adds.push([0, n, st.lang, st.consent, st.gid, id]);
        SB.haptic("success"); close(); render.redraw();
      }, "plus"));
      setTimeout(function () { try { name.focus(); } catch (e) { /* ничего */ } }, 300);
    });
  }

  function langSeg(initial, onChange) {
    var seg = el("div", "seg");
    [["ru", "Русский"], ["uz", "Oʻzbekcha"]].forEach(function (x) {
      var b = btn(initial === x[0] ? "on" : "", x[1], function () {
        Array.prototype.forEach.call(seg.children, function (y) { y.classList.remove("on"); });
        b.classList.add("on"); onChange(x[0]); SB.haptic("select");
      });
      seg.appendChild(b);
    });
    return seg;
  }
  function toggleRow(text, on, onChange) {
    var b = el("button", "toggle-row" + (on ? " on" : ""));
    b.type = "button";
    b.appendChild(el("span", "grow", text));
    b.appendChild(el("span", "switch"));
    b.addEventListener("click", function () { on = !on; b.classList.toggle("on", on); onChange(on); SB.haptic("select"); });
    return b;
  }

  // ---------------------------------------------------------------- сохранение

  function saveButton() {
    SB.setSave(t("uSave", { n: count() }), save, count() > 0);
  }
  function save() {
    if (!count()) return;
    if (count() > 40) { SB.toast(t("uTooMany"), true); return; }
    if (demo) { SB.toast(t("uDemo"), true); return; }
    var list = order.map(function (k) { return ops[k]; });
    SB.haptic("success");
    if (SB.send({ v: 1, u: SB.uuid(), t: "os", ops: list })) {
      ops = {}; order = []; adds = []; persist();
    }
  }

  window.SBStudents = {
    demo: function () { return DEMO; },
    // вкладка «Ученики» в приложении руководителя (данные с бота или демо)
    mount: function (data, isDemo) {
      D = data || DEMO;
      demo = isDemo;
      D.s = D.s || []; D.gr = D.gr || []; D.stg = D.stg || {}; D.sj = D.sj || [];
      if (data) { ops = {}; order = []; adds = []; restore(); }
      render();
      saveButton();
    },
    start: function (data, isDemo) {
      D = data || DEMO;
      demo = isDemo;
      D.s = D.s || []; D.gr = D.gr || []; D.stg = D.stg || {}; D.sj = D.sj || [];
      document.title = t("uTitle");
      document.body.classList.remove("with-tabs");
      var bar = document.getElementById("tabbar");
      if (bar) bar.classList.add("hidden");
      restore();
      SB.splash(D.center || t("uTitle"), t("uTitle"));
      render();
      saveButton();
      SB.setBack(null);
    }
  };

  function restore() {
      var saved = SB.draftGet(draftKey());
      if (saved && saved.order && saved.order.length) {
        ops = saved.ops || {}; order = saved.order; adds = saved.adds || [];
        // показать уже сделанные изменения в списке
        order.forEach(function (k) {
          var op = ops[k], s = D.s.filter(function (x) { return x[0] === op[1]; })[0];
          if (!s) return;
          if (op[0] === "edit") { s[1] = op[2]; s[2] = op[3]; s[3] = op[4]; }
          if (op[0] === "enroll" && s[5].indexOf(op[2]) < 0) s[5].push(op[2]);
          if (op[0] === "unenroll") s[5] = s[5].filter(function (x) { return x !== op[2]; });
          if (op[0] === "move") s[5] = s[5].map(function (x) { return x === op[2] ? op[3] : x; });
          if (op[0] === "archive") { s.archived = true; s[5] = []; }
          if (op[0] === "unlink") s[4] = 0;
        });
      }
  }
})();
