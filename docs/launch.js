/*
 * Запуск приложения кнопкой «Приложение» в чате бота (адрес бота — в параметре ?api=).
 * Узнаёт у бота, кто открыл (подпись Telegram проверяет бот), и открывает нужный раздел:
 * руководителю — «Центр», учителю — «Журнал», ученику — «Кабинет». Если ролей несколько —
 * предлагает выбрать. Без параметра api это обычная страница с демо.
 */
(function () {
  "use strict";
  if (!SB.api()) return;                       // демо-страница
  var el = SB.el, t = SB.t;
  var PAGES = { admin: "owner/", teacher: "app/", student: "student/" };
  SB.addTexts({
    ru: { lPick: "Что открыть?", lAdmin: "Центр", lAdminSub: "панель, ученики, группы, учителя, настройки",
          lTeacher: "Журнал учителя", lTeacherSub: "мои группы, отчёты, домашние задания",
          lStudent: "Кабинет ученика", lStudentSub: "задания, практика, прогресс", lHello: "Здравствуйте, {n}" },
    uz: { lPick: "Nimani ochamiz?", lAdmin: "Markaz", lAdminSub: "panel, oʻquvchilar, guruhlar, oʻqituvchilar, sozlamalar",
          lTeacher: "Oʻqituvchi jurnali", lTeacherSub: "guruhlarim, hisobotlar, uy vazifalari",
          lStudent: "Oʻquvchi kabineti", lStudentSub: "vazifalar, mashq, natijalar", lHello: "Assalomu alaykum, {n}" }
  });
  var main = document.querySelector("main");
  main.innerHTML = "";
  main.className = "launch";
  var wait = el("div", "loading");
  wait.appendChild(SB.spinner("big"));
  main.appendChild(wait);
  var tg = window.Telegram && Telegram.WebApp;
  if (tg) { try { tg.ready(); tg.expand(); } catch (e) { /* ничего */ } }
  document.documentElement.setAttribute("data-theme", tg && tg.colorScheme === "dark" ? "dark" : "light");

  var want = (/[?&]open=(\w+)/.exec(location.search) || [])[1];     // «roles» — кнопка «Настроить роли» в чате
  var open = function (role) {
    try { localStorage.setItem("sb:role", role); } catch (e) { /* ничего */ }
    location.replace(PAGES[role] + "?api=" + encodeURIComponent(SB.api()) +
                     (role === "admin" && want === "roles" ? "&tab=people" : ""));
  };

  SB.apiCall("GET", "/api/me").then(function (me) {
    if (me.lang) SB.setLang(me.lang);
    if (!me.ok) {
      main.innerHTML = "";
      var box = el("div", "fail-state");
      box.appendChild(SB.icon("user", "ic-lg"));
      box.appendChild(el("p", "", me.text || t("apiReopen")));
      main.appendChild(box);
      return;
    }
    var roles = me.roles || [];
    try { sessionStorage.setItem("sb:roles", JSON.stringify(roles)); } catch (e) { /* ничего */ }
    var pick = /[?&]pick=1\b/.test(location.search);
    var last = null;
    try { last = localStorage.getItem("sb:role"); } catch (e) { /* ничего */ }
    if (roles.length === 1) return open(roles[0]);
    if (want === "roles" && roles.indexOf("admin") >= 0) return open("admin");
    if (!pick && last && roles.indexOf(last) >= 0) return open(last);
    main.innerHTML = "";
    var head = el("div", "large-title");
    head.appendChild(el("h1", "", t("lPick")));
    if (me.name) head.appendChild(el("p", "sub", t("lHello", { n: me.name })));
    main.appendChild(head);
    var list = el("div", "group-list");
    [["admin", "building", "lAdmin", "lAdminSub", "tile-blue"], ["teacher", "book", "lTeacher", "lTeacherSub", "tile-orange"],
     ["student", "cap", "lStudent", "lStudentSub", "tile-green"]].forEach(function (x) {
      if (roles.indexOf(x[0]) < 0) return;
      var b = el("button", "cell");
      b.type = "button";
      var ic = el("span", "cell-ic " + x[4]);
      ic.appendChild(SB.icon(x[1]));
      b.appendChild(ic);
      var tx = el("span", "cell-text");
      tx.appendChild(el("b", "", t(x[2])));
      tx.appendChild(el("small", "", t(x[3])));
      b.appendChild(tx);
      b.appendChild(SB.icon("chevron", "cell-chev"));
      b.addEventListener("click", function () { SB.haptic("select"); open(x[0]); });
      list.appendChild(b);
    });
    main.appendChild(list);
  }).catch(function () {
    SB.fail(t("apiOffline"), function () { location.reload(); });
  });
})();
