/*
 * Практика по математике: задания создаются заново при каждом запуске урока (без готовых банков).
 * Классы 1–11 (станции g1…g11). В каждом классе четыре урока: вычисления, умножение и деление,
 * тема класса, смешанный. Задание — выбор ответа (ch) или ввод числа (gap, ответ — строка).
 */
(function () {
  "use strict";

  var TITLES = {
    ru: ["Сложение и вычитание", "Умножение и деление", "Тема класса", "Смешанный урок"],
    uz: ["Qoʻshish va ayirish", "Koʻpaytirish va boʻlish", "Sinf mavzusi", "Aralash dars"]
  };
  var TOPIC = {
    ru: { 1: "Сравнение чисел", 2: "Сравнение чисел", 3: "Порядок действий", 4: "Порядок действий",
          5: "Дроби и десятичные", 6: "Проценты и отрицательные", 7: "Линейные уравнения", 8: "Квадраты и корни",
          9: "Квадратные уравнения", 10: "Степени", 11: "Логарифмы" },
    uz: { 1: "Sonlarni taqqoslash", 2: "Sonlarni taqqoslash", 3: "Amallar tartibi", 4: "Amallar tartibi",
          5: "Kasrlar va oʻnli kasrlar", 6: "Foizlar va manfiy sonlar", 7: "Chiziqli tenglamalar", 8: "Kvadrat va ildiz",
          9: "Kvadrat tenglamalar", 10: "Darajalar", 11: "Logarifmlar" }
  };

  var W = { ru: { of: "от", root: "Больший корень?" }, uz: { of: "dan", root: "Kattaroq ildiz?" } };
  var words = W.ru;

  function rnd(a, b) { return a + Math.floor(Math.random() * (b - a + 1)); }
  function pick(list) { return list[rnd(0, list.length - 1)]; }

  // четыре варианта рядом с ответом, без повторов
  function choice(q, answer, spread) {
    var opts = [answer], guard = 0;
    while (opts.length < 4 && guard++ < 60) {
      var d = rnd(1, spread || 5) * (Math.random() < 0.5 ? -1 : 1);
      var v = typeof answer === "number" ? answer + d : answer;
      if (opts.indexOf(v) < 0 && (typeof v !== "number" || v >= -999)) opts.push(v);
    }
    opts = opts.map(String);
    return { k: "ch", q: q, o: opts, a: 0 };
  }
  function input(q, answer) { return { k: "gap", q: q, a: [String(answer)], num: 1 }; }
  function either(q, answer, spread) { return Math.random() < 0.5 ? choice(q, answer, spread) : input(q, answer); }

  function addSub(g) {
    var max = [0, 10, 100, 1000, 10000, 100000][Math.min(g, 5)] || 100000;
    var a = rnd(Math.floor(max / 10), max), b = rnd(1, Math.floor(max / 2));
    if (Math.random() < 0.5) return either(a + " + " + b + " = ?", a + b, g < 3 ? 3 : 10);
    if (b > a) { var x = a; a = b; b = x; }
    return either(a + " − " + b + " = ?", a - b, g < 3 ? 3 : 10);
  }
  function mulDiv(g) {
    if (g <= 2) { var n = rnd(1, 10); return either(n + " + " + n + " = ?", 2 * n, 2); }
    var top = g <= 4 ? 10 : 20, a = rnd(2, top), b = rnd(2, 10);
    if (Math.random() < 0.5) return either(a + " × " + b + " = ?", a * b, 6);
    return either(a * b + " : " + b + " = ?", a, 3);
  }
  function topic(g) {
    if (g <= 2) {
      var a = rnd(1, 99), b = rnd(1, 99);
      if (a === b) b++;
      return { k: "ch", q: a + " ? " + b, o: [a > b ? ">" : "<", a > b ? "<" : ">", "="], a: 0 };
    }
    if (g <= 4) {
      var x = rnd(2, 9), y = rnd(2, 9), z = rnd(1, 20);
      return either(z + " + " + x + " × " + y + " = ?", z + x * y, 8);
    }
    if (g === 5) {
      if (Math.random() < 0.5) {
        var d = pick([2, 4, 5, 10]), n1 = rnd(1, d - 1), n2 = rnd(1, d - 1);
        var sum = n1 + n2;
        return { k: "ch", q: n1 + "/" + d + " + " + n2 + "/" + d + " = ?",
                 o: [sum + "/" + d, sum + "/" + 2 * d, (n1 * n2) + "/" + d], a: 0 };
      }
      var p = rnd(11, 99) / 10, q = rnd(11, 99) / 10;
      return input(p.toFixed(1) + " + " + q.toFixed(1) + " = ?", (Math.round((p + q) * 10) / 10).toFixed(1));
    }
    if (g === 6) {
      if (Math.random() < 0.5) {
        var pc = pick([10, 20, 25, 50, 75]), base = pick([40, 80, 120, 200, 400]);
        return either(words.of === "dan" ? base + " dan " + pc + "% = ?" : pc + "% от " + base + " = ?", base * pc / 100, 10);
      }
      var m = rnd(-20, -1), k = rnd(1, 20);
      return either("(" + m + ") + " + k + " = ?", m + k, 4);
    }
    if (g === 7) {
      var xv = rnd(-9, 12), aa = rnd(2, 9), bb = rnd(-20, 20);
      return either(aa + "x" + term(bb, "") + " = " + (aa * xv + bb) + ".  x = ?", xv, 3);
    }
    if (g === 8) {
      var r = rnd(2, 20);
      return Math.random() < 0.5 ? either("√" + r * r + " = ?", r, 3) : either(r + "² = ?", r * r, 9);
    }
    if (g === 9) {
      var r1 = rnd(-9, 9), r2 = rnd(-9, 9);
      if (r1 === r2) r2 = r1 + 1;
      var B = -(r1 + r2), C = r1 * r2, big = Math.max(r1, r2);
      var eq = "x²" + term(B, "x") + term(C, "") + " = 0";
      return either(eq + ". " + words.root, big, 3);
    }
    if (g === 10) {
      var base2 = pick([2, 3, 5, 10]), e = rnd(2, base2 === 2 ? 8 : 4);
      return either(base2 + "^" + e + " = ?", Math.pow(base2, e), 6);
    }
    var lb = pick([2, 3, 10]), le = rnd(1, lb === 2 ? 8 : 4);
    return either("log" + subscript(lb) + " " + Math.pow(lb, le) + " = ?", le, 2);
  }
  // « + 3x», « − x», «» (ноль не пишем, единицу у x — тоже)
  function term(c, v) {
    if (!c) return "";
    var abs = Math.abs(c);
    return (c < 0 ? " − " : " + ") + (abs === 1 && v ? "" : abs) + v;
  }
  function subscript(n) {
    var map = { "0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄", "5": "₅", "6": "₆", "7": "₇", "8": "₈", "9": "₉" };
    return String(n).split("").map(function (c) { return map[c]; }).join("");
  }

  var MAKERS = [addSub, mulDiv, topic];

  window.SBMath = {
    grade: function (code) { var m = /^g(\d{1,2})$/.exec(code || ""); return m ? Math.min(11, Math.max(1, +m[1])) : 0; },
    sets: function (g, lang) {
      var tt = TITLES[lang] || TITLES.ru;
      return [[1, tt[0], 8], [2, tt[1], 8], [3, (TOPIC[lang] || TOPIC.ru)[g] || tt[2], 8], [4, tt[3], 10]];
    },
    make: function (g, n, lang) {
      words = W[lang] || W.ru;
      var items = [], count = n === 4 ? 10 : 8;
      for (var i = 0; i < count; i++) {
        var maker = n === 4 ? MAKERS[i % 3] : MAKERS[n - 1];
        items.push(maker(g));
      }
      return items;
    }
  };
})();
