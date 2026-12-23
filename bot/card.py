"""Карточка-отчёт для родителя: PNG 1080×1350, одна на ученика за неделю.

Родитель должен понять главное за 10 секунд. Сверху вниз:
имя и группа (★ если «звезда недели») → путь по курсу: станции, где ученик сейчас, неделя до
экзамена, прогноз финиша → посещаемость за месяц (только если владелец её включил) и уровень за
6 недель → показатели недели: оценка учителя полосками, его ответ словами и стрелка «лучше / ниже,
чем обычно» → итог недели одной-двумя фразами → похвала, цель на неделю, комментарий учителя.
На карточке только данные одного ученика.

Оформление (версия 3.3, по просьбе владельца): тёплый оранжевый фон и белые «стеклянные»
панели в духе Apple, шрифт Inter (как системный шрифт iPhone, лицензия OFL). Рисуется в 2 раза
крупнее и уменьшается — края кругов и линий гладкие.
"""

import io
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from bot import logo, progress, repo, reports, rules, schedule

W, H = 1080, 1350
M = 40  # поля
S = 2   # рисуем в 2 раза крупнее и уменьшаем: гладкие края
FONTS = Path(__file__).resolve().parents[1] / "assets" / "fonts"

# Оранжевый фон и белые стеклянные панели. Текст — почти чёрный и серый (как в iOS), оранжевый —
# главный акцент. Зелёный — только «хорошо», красный — только «ниже обычного».
C = {
    "text": "#1d1d1f", "muted": "#6e6a67", "faint": "#a39d98", "glass": (255, 255, 255, 214),
    "glass_rim": (255, 255, 255, 250), "accent": "#f26b0f", "accent_dark": "#c4500a", "accent_soft": "#ffe4cc",
    "track": "#f6e3d3", "ok": "#1f9d55", "ok_soft": "#dcf3e4", "ok_dark": "#167a41",
    "warn": "#b86a00", "warn_soft": "#fff0d6", "down": "#d93f3f", "down_soft": "#fde3e1",
    "grey": "#ece6e1", "star": "#f5a60a", "blue": "#3a86e8", "shadow": (140, 52, 0),
    "white": "#ffffff",
}
BG_BLOBS = [   # (x, y, радиус) в долях карточки и цвет: мягкий тёплый фон, сверху насыщеннее
    (0.05, 0.02, 0.70, "#f0600a"), (0.95, 0.05, 0.55, "#ff9a2e"), (0.30, 0.30, 0.45, "#ff8a24"),
    (0.95, 0.55, 0.50, "#ffb35c"), (0.05, 0.75, 0.55, "#ff9b47"), (0.70, 1.00, 0.60, "#ffc78a"),
]

MONTHS = {
    "ru": ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь",
           "ноябрь", "декабрь"],
    "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr",
           "noyabr", "dekabr"],
}
MONTHS_SHORT = {
    "ru": ["янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"],
    "uz": ["yan", "fev", "mar", "apr", "may", "iyn", "iyl", "avg", "sen", "okt", "noy", "dek"],
}

# Тексты карточки. Узбекский — ЧЕРНОВИК, на проверку владельцу.
TX = {
    "ru": {
        "group": "Группа", "week": "Неделя {d}", "path": "Путь", "here": "сейчас здесь",
        "now": "Сейчас: {stage}", "week_of": "неделя {n} из {total}", "week_n": "неделя {n}",
        "wk_short": "нед. {n}/{total}", "wk_short_n": "нед. {n}", "passed": "пройдено",
        "topic": "Тема: {t}", "finish": "Прогноз финиша: {stage} — {when}", "fork": "дальше — CEFR или IELTS",
        "by_teacher": "Переход — по решению учителя", "next_exam": "Следующий экзамен: {d}",
        "exam_in": "экзамен {d} · через {n} дн.", "exam_today": "экзамен сегодня",
        "on_plan": "Идёт по плану", "risk": "Есть риск повтора",
        "course": "Курс", "attendance": "Посещаемость за месяц",
        "att_line": "{a} из {n} уроков", "late": "опозданий: {k}", "excused": "по уважительной: {k}",
        "no_lessons": "отметок пока нет",
        "metrics": "Неделя в показателях", "att_good": "Посещаемость отличная.", "att_ok": "Посещаемость хорошая.",
        "att_bad": "Посещаемость нужно улучшить.", "strong": "Сильная сторона — {x}.",
        "weak": "Над чем работать — {x}.", "even_top": "Отличные результаты по всем показателям.",
        "even": "Ровные результаты по всем показателям.",
        "praise": "Молодец! Результаты растут {n} недели подряд.", "comment": "Комментарий учителя",
        "star": "⭐ Звезда недели", "goal": "Цель на следующую неделю", "trend": "динамика",
        "path_title": "Путь по курсу", "week_title": "Как прошла неделя", "summary_title": "Итог недели",
        "trend_title": "Уровень за 6 недель", "better": "лучше обычного", "worse": "ниже обычного",
        "legend": "Полоски — оценка учителя от 0 до 3. «Обычно» — среднее за прошлый месяц.",
        "no_trend": "мало отчётов, чтобы показать", "att_of": "из {n} уроков", "star_short": "Звезда недели",
        "lessons_dots": "последние уроки", "subject": "Предмет", "footer": "Отчёт учителя за неделю {d}",
    },
    "uz": {
        "group": "Guruh", "week": "{d} haftasi", "path": "Yoʻl", "here": "hozir shu yerda",
        "now": "Hozir: {stage}", "week_of": "{total} haftadan {n}-hafta", "week_n": "{n}-hafta",
        "wk_short": "{n}/{total}-hafta", "wk_short_n": "{n}-hafta", "passed": "oʻtildi",
        "topic": "Mavzu: {t}", "finish": "Yakun prognozi: {stage} — {when}", "fork": "keyin — CEFR yoki IELTS",
        "by_teacher": "Oʻtish — oʻqituvchi qarori bilan", "next_exam": "Keyingi imtihon: {d}",
        "exam_in": "imtihon {d} · {n} kundan keyin", "exam_today": "imtihon bugun",
        "on_plan": "Reja boʻyicha", "risk": "Qayta oʻqish xavfi bor",
        "course": "Kurs", "attendance": "Oylik davomat",
        "att_line": "{n} darsdan {a} tasi", "late": "kechikish: {k}", "excused": "sababli: {k}",
        "no_lessons": "hali belgilar yoʻq",
        "metrics": "Hafta koʻrsatkichlari", "att_good": "Davomat aʼlo.", "att_ok": "Davomat yaxshi.",
        "att_bad": "Davomatni yaxshilash kerak.", "strong": "Kuchli tomoni — {x}.",
        "weak": "Ustida ishlash kerak — {x}.", "even_top": "Barcha koʻrsatkichlar aʼlo.",
        "even": "Barcha koʻrsatkichlar bir xil.",
        "praise": "Barakalla! Natijalar {n} hafta ketma-ket oʻsmoqda.", "comment": "Oʻqituvchi izohi",
        "star": "⭐ Hafta yulduzi", "goal": "Keyingi hafta maqsadi", "trend": "oʻsish",
        "path_title": "Kurs boʻyicha yoʻl", "week_title": "Hafta qanday oʻtdi", "summary_title": "Hafta xulosasi",
        "trend_title": "6 haftalik daraja", "better": "odatdagidan yaxshi", "worse": "odatdagidan past",
        "legend": "Chiziqlar — oʻqituvchi bahosi 0 dan 3 gacha. «Odatda» — oʻtgan oydagi oʻrtacha.",
        "no_trend": "koʻrsatish uchun hisobotlar kam", "att_of": "{n} darsdan", "star_short": "Hafta yulduzi",
        "lessons_dots": "oxirgi darslar", "subject": "Fan", "footer": "Oʻqituvchining {d} haftalik hisoboti",
    },
}


# ================================================================ данные карточки

@dataclass
class Metric:
    label: str
    value: int
    answer: str
    arrow: int | None = None   # +1 рост, -1 спад, 0 без изменений, None — не с чем сравнить


@dataclass
class CardData:
    lang: str
    name: str
    group: str
    center: str
    week_text: str
    subject: str
    stage_name: str | None
    week_line: str
    topic: str
    view: progress.MapView | None
    finish_line: str
    next_exam_line: str
    status: str | None          # on_plan / risk / None
    about: str = ""             # что проходят на текущей станции
    exam_days: int | None = None
    goal: str = ""              # цель на следующую неделю (на языке карточки)
    trend: list = field(default_factory=list)   # уровень за последние недели, 0–100 или None
    star: bool = False
    show_attendance: bool = False
    att_attended: int = 0
    att_total: int = 0
    att_late: int = 0
    att_excused: int = 0
    att_marks: list[str] = field(default_factory=list)
    metrics: list[Metric] = field(default_factory=list)
    summary: str = ""
    praise: str = ""
    comment: str = ""


def _month_year(d: date, lang: str) -> str:
    return f"{MONTHS[lang][d.month - 1]} {d.year}"


def _month_short(d: date, lang: str) -> str:
    return f"{MONTHS_SHORT[lang][d.month - 1]} {d.year}"


def _when(node, lang: str) -> str:
    if node.finish_max and node.finish_max != node.finish:
        if node.finish.year == node.finish_max.year:
            return f"{MONTHS[lang][node.finish.month - 1]}–{_month_year(node.finish_max, lang)}"
        return f"{_month_year(node.finish, lang)} – {_month_year(node.finish_max, lang)}"
    return _month_year(node.finish, lang)


def week_text(week: date, lang: str) -> str:
    end = week + timedelta(days=5)
    month = schedule.MONTHS_GEN[lang][end.month - 1]
    if lang == "uz":
        return f"{week.day}–{end.day}-{month}" if week.month == end.month else \
            f"{week.day}-{schedule.MONTHS_GEN[lang][week.month - 1]} – {end.day}-{month}"
    if week.month == end.month:
        return f"{week.day}–{end.day} {month}"
    return f"{week.day} {schedule.MONTHS_GEN[lang][week.month - 1]} – {end.day} {month}"


def collect(con, student_id: int, group_id: int, week: date, on: date | None = None) -> CardData | None:
    """Всё для карточки. None — за эту неделю нет отчёта."""
    on = on or schedule.today()
    s = repo.student(con, student_id)
    g = repo.group(con, group_id)
    lang = s["card_lang"]
    tx = TX[lang]
    suffix = "uz" if lang == "uz" else "ru"
    report = reports.reports_for_weeks(con, group_id, [week]).get(student_id, {}).get(week.isoformat())
    if report is None:
        return None

    view = progress.build(con, student_id, g, on)
    stage_name, week_line, finish_line, exam_line, status, about, exam_days = None, "", "", "", None, "", None
    if view and view.current:
        stage_name = getattr(view.current, f"name_{suffix}")
        stage_row = repo.stage(con, view.current.stage_id)
        about = stage_row[f"about_{suffix}"] if stage_row else ""
        week_line = tx["week_of"].format(n=view.week, total=view.weeks_total) if view.weeks_total \
            else tx["week_n"].format(n=view.week)
        final = progress.finish_of_route(view)
        if final and final.finish:
            finish_line = tx["finish"].format(stage=getattr(final, f"name_{suffix}"), when=_when(final, lang))
            if not view.path_known:
                finish_line += f", {tx['fork']}"
        elif view.current.by_teacher:
            finish_line = tx["by_teacher"]
        if view.next_exam:
            exam_line = tx["next_exam"].format(d=schedule.human_date(view.next_exam, lang))
            exam_days = (view.next_exam - on).days
            status = "risk" if rules.exam_risk(con, student_id, g, week, view.next_exam, on) else "on_plan"
    else:
        start = date.fromisoformat(g["start_date"])
        week_line = tx["week_n"].format(n=max(1, schedule.stage_week(start, on, False)))

    data = CardData(
        lang=lang, name=s["full_name"], group=g["name"], center=repo.get_setting(con, "center_name"),
        week_text=week_text(week, lang), subject=g[f"subject_{suffix}"], stage_name=stage_name,
        week_line=week_line, topic=g["current_topic"], view=view, finish_line=finish_line,
        next_exam_line=exam_line, status=status, comment=report["comment"], about=about,
        exam_days=exam_days, star=bool(report.get("star")), show_attendance=repo.attendance_on(con))

    # посещаемость за месяц (30 дней до конца недели) — только если владелец её включил
    if data.show_attendance:
        end = min(week + timedelta(days=6), on)
        rows = con.execute("SELECT status FROM attendance WHERE student_id = ? AND group_id = ? "
                           "AND lesson_date BETWEEN ? AND ? ORDER BY lesson_date",
                           (student_id, group_id, (end - timedelta(days=29)).isoformat(), end.isoformat())).fetchall()
        data.att_marks = [r["status"] for r in rows]
        data.att_total = len(rows)
        data.att_attended = sum(1 for r in rows if r["status"] in ("present", "late"))
        data.att_late = sum(1 for r in rows if r["status"] == "late")
        data.att_excused = sum(1 for r in rows if r["status"] == "excused")

    # показатели недели и стрелки относительно среднего за 4 предыдущие недели
    # (вопрос, который учитель на этой неделе не оценивал, на карточку не попадает)
    questions = reports.questions_for(con, g["subject"])
    history = reports.reports_for_weeks(con, group_id, [week - timedelta(weeks=i) for i in range(1, 5)])
    past = history.get(student_id, {})
    for q in questions:
        if q["id"] not in report["answers"]:
            continue
        value = report["answers"][q["id"]]
        old = [w["answers"][q["id"]] for w in past.values() if q["id"] in w["answers"]]
        arrow = None
        if old:
            diff = value - sum(old) / len(old)
            arrow = 1 if diff >= 0.5 else -1 if diff <= -0.5 else 0
        data.metrics.append(Metric(q[f"text_{suffix}"], value, q[f"opt{value}_{suffix}"], arrow))

    goal_row = reports.goal(con, report.get("goal") or 0)
    if goal_row:
        data.goal = goal_row[f"text_{suffix}"]
    weeks = [week - timedelta(weeks=i) for i in range(TREND_WEEKS - 1, -1, -1)]
    levels = reports.week_levels(con, group_id, weeks).get(student_id, {})
    data.trend = [round(levels[w.isoformat()] / 3 * 100) if w.isoformat() in levels else None for w in weeks]

    data.summary = summary(data)
    if rules.growth_streak(con, student_id, group_id, week):
        data.praise = tx["praise"].format(n=repo.get_int(con, "hint_growth_weeks", 3))
    return data


TREND_WEEKS = 6


def summary(data: CardData) -> str:
    """Одна фраза: посещаемость (если включена) + самый сильный и самый слабый показатель."""
    tx = TX[data.lang]
    parts = []
    if data.show_attendance and data.att_total:
        rate = data.att_attended / data.att_total
        parts.append(tx["att_good"] if rate >= 0.95 else tx["att_ok"] if rate >= 0.8 else tx["att_bad"])
    if data.metrics:
        best = max(data.metrics, key=lambda m: m.value)
        worst = min(data.metrics, key=lambda m: m.value)
        if best.value == worst.value:
            parts.append(tx["even_top"] if best.value == 3 else tx["even"])
        else:
            parts.append(tx["strong"].format(x=best.label.lower()))
            parts.append(tx["weak"].format(x=worst.label.lower()))
    return " ".join(parts)


# ================================================================ рисование

FONT_FILES = {400: "Inter-Regular.ttf", 500: "Inter-Medium.ttf", 600: "Inter-SemiBold.ttf", 700: "Inter-Bold.ttf",
              800: "InterDisplay-Bold.ttf"}


@lru_cache(maxsize=64)
def font(weight: int, size: int) -> ImageFont.FreeTypeFont:
    """Шрифт в масштабе рисования (размер задаётся в пикселях готовой карточки)."""
    return ImageFont.truetype(str(FONTS / FONT_FILES[weight]), size * S)


class Pen:
    """ImageDraw, который принимает координаты готовой карточки и рисует в S раз крупнее.

    Полупрозрачные цвета (r, g, b, a) смешиваются с тем, что уже нарисовано (через слой по размеру фигуры).
    """

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img)

    @staticmethod
    def _p(xy):
        return [v * S for v in xy] if isinstance(xy[0], (int, float)) else [(x * S, y * S) for x, y in xy]

    @staticmethod
    def _soft(*colors) -> bool:
        return any(isinstance(c, tuple) and len(c) == 4 and c[3] < 255 for c in colors)

    def _blend(self, pts, pad, draw_fn) -> None:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = int(min(xs) - pad), int(min(ys) - pad)
        x1, y1 = int(max(xs) + pad + 1), int(max(ys) + pad + 1)
        layer = Image.new("RGBA", (max(1, x1 - x0), max(1, y1 - y0)), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(layer), x0, y0)
        _composite(self.img, layer, (x0, y0))

    @staticmethod
    def _pts(scaled):
        if isinstance(scaled[0], (int, float)):
            return [(scaled[i], scaled[i + 1]) for i in range(0, len(scaled), 2)]
        return scaled

    @staticmethod
    def _shift(scaled, x0, y0):
        if isinstance(scaled[0], (int, float)):
            return [v - (x0 if i % 2 == 0 else y0) for i, v in enumerate(scaled)]
        return [(x - x0, y - y0) for x, y in scaled]

    def textlength(self, text, font):
        return self.d.textlength(text, font=font) / S

    def text(self, xy, text, font, fill, anchor=None):
        self.d.text((xy[0] * S, xy[1] * S), text, font=font, fill=fill, anchor=anchor)

    def rect(self, box, r, fill=None, outline=None, width=1):
        sc = self._p(box)
        if self._soft(fill, outline):
            return self._blend(self._pts(sc), 2, lambda d, x0, y0: d.rounded_rectangle(
                self._shift(sc, x0, y0), radius=r * S, fill=fill, outline=outline, width=int(width * S)))
        self.d.rounded_rectangle(sc, radius=r * S, fill=fill, outline=outline, width=int(width * S))

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse(self._p(box), fill=fill, outline=outline, width=int(width * S))

    def line(self, xy, fill, width, joint=None):
        sc = self._p(xy)
        if self._soft(fill):
            return self._blend(self._pts(sc), width * S, lambda d, x0, y0: d.line(
                self._shift(sc, x0, y0), fill=fill, width=int(width * S), joint=joint))
        self.d.line(sc, fill=fill, width=int(width * S), joint=joint)

    def arc(self, box, start, end, fill, width):
        self.d.arc(self._p(box), start=start, end=end, fill=fill, width=int(width * S))

    def polygon(self, xy, fill):
        sc = self._p(xy)
        if self._soft(fill):
            return self._blend(self._pts(sc), 1, lambda d, x0, y0: d.polygon(self._shift(sc, x0, y0), fill=fill))
        self.d.polygon(sc, fill=fill)


def _wrap(pen, text: str, fnt, width: int, max_lines: int = 3) -> list[str]:
    words, lines, line = text.split(), [], ""
    for w in words:
        test = f"{line} {w}".strip()
        if pen.textlength(test, fnt) <= width:
            line = test
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines[-1] and pen.textlength(lines[-1] + "…", fnt) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip(" ,.;—") + "…"
    return lines


def _fit(pen, text: str, fnt, width: int) -> str:
    """Одна строка: если не помещается — обрезать с «…»."""
    if pen.textlength(text, fnt) <= width:
        return text
    while text and pen.textlength(text + "…", fnt) > width:
        text = text[:-1]
    return text.rstrip(" ,.;—") + "…"


@lru_cache(maxsize=1)
def _background() -> Image.Image:
    """Тёплый оранжевый фон: размытые пятна цвета (рисуются мелко и растягиваются — быстро)."""
    w, h = 72, 90
    small = Image.new("RGB", (w, h), "#ffa24a")
    d = ImageDraw.Draw(small)
    for fx, fy, fr, color in BG_BLOBS:
        r = fr * w
        d.ellipse((fx * w - r, fy * h - r, fx * w + r, fy * h + r), fill=color)
    small = small.filter(ImageFilter.GaussianBlur(9))
    return small.resize((W * S, H * S), Image.BICUBIC).convert("RGBA")


def _glass(img, box, r: int = 34, fill=None) -> None:
    """Стеклянная панель: мягкая тень, белая полупрозрачная заливка и светлая кромка."""
    x0, y0, x1, y1 = box
    w, h = int(x1 - x0), int(y1 - y0)
    # тень: рисуем мелко, размываем, растягиваем — дёшево
    k, pad = 4, 30
    sw, shh = (w + 2 * pad) // k, (h + 2 * pad) // k
    mask = Image.new("L", (sw, shh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((pad // k, (pad + 12) // k, (pad + w) // k, (pad + h + 12) // k),
                                           radius=r // k, fill=90)
    mask = mask.filter(ImageFilter.GaussianBlur(5)).resize((sw * k * S, shh * k * S), Image.BICUBIC)
    shadow = Image.new("RGBA", mask.size, C["shadow"] + (0,))
    shadow.putalpha(mask)
    _composite(img, shadow, (int((x0 - pad) * S), int((y0 - pad) * S)))
    layer = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, fill=fill or C["glass"])
    # блик сверху: чуть светлее первые 40% высоты
    hl = Image.new("RGBA", layer.size, (255, 255, 255, 0))
    hd = ImageDraw.Draw(hl)
    top = int(h * S * 0.4)
    for i in range(0, top, 4):
        a = int(36 * (1 - i / top))
        hd.rectangle((0, i, w * S, i + 4), fill=(255, 255, 255, a))
    m = Image.new("L", layer.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, fill=255)
    layer = Image.alpha_composite(layer, Image.composite(hl, Image.new("RGBA", layer.size, (0, 0, 0, 0)), m))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, outline=C["glass_rim"], width=2 * S)
    _composite(img, layer, (int(x0 * S), int(y0 * S)))


def _composite(img, layer, xy) -> None:
    """alpha_composite, который не падает, если слой выходит за край картинки."""
    x, y = xy
    left, top = max(0, -x), max(0, -y)
    right, bottom = min(layer.width, img.width - x), min(layer.height, img.height - y)
    if right <= left or bottom <= top:
        return
    img.alpha_composite(layer.crop((left, top, right, bottom)), (x + left, y + top))


def _chip(pen, x, y, text, fnt, fill, color, h=40, pad=16, icon=None) -> float:
    """Капсула с текстом; возвращает ширину."""
    tw = pen.textlength(text, fnt)
    iw = 26 if icon else 0
    w = tw + 2 * pad + iw
    pen.rect((x, y, x + w, y + h), h / 2, fill=fill)
    if icon == "star":
        _star(pen, x + pad + 10, y + h / 2, 11, color)
    pen.text((x + pad + iw, y + h / 2), text, fnt, color, anchor="lm")
    return w


def _check(pen, cx, cy, r, color="#ffffff") -> None:
    pen.line([(cx - r * 0.42, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.34), (cx + r * 0.46, cy - r * 0.32)],
             fill=color, width=max(3, r / 5), joint="curve")


def _star(pen, cx, cy, r, fill) -> None:
    import math
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.46
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pen.polygon(pts, fill)


def _arrow(pen, x, y, up: bool, color) -> None:
    """Стрелка 16×18 в квадрате (x, y)."""
    if up:
        pen.polygon([(x, y + 9), (x + 8, y), (x + 16, y + 9)], color)
        pen.rect((x + 5.5, y + 8, x + 10.5, y + 18), 1.5, fill=color)
    else:
        pen.polygon([(x, y + 9), (x + 8, y + 18), (x + 16, y + 9)], color)
        pen.rect((x + 5.5, y, x + 10.5, y + 10), 1.5, fill=color)


def _short(name: str) -> str:
    return name.replace("Курс ", "").replace(" kursi", "")


# ---------------------------------------------------------------- карта-змейка

PER_ROW = 5
MAX_ITEMS = 10
ROW_GAP = 150


def _route_items(data: CardData) -> list[dict]:
    """Станции для карты: [{label, state, sub, gap_before}], не больше 10 (окно вокруг «сейчас»)."""
    tx = TX[data.lang]
    suffix = "uz" if data.lang == "uz" else "ru"
    nodes = [n for n in data.view.nodes if n.state != "grey"]
    items = []
    for n in nodes:
        sub = ""
        if n.state == "done":
            sub = tx["passed"]
        elif n.state == "current":
            sub = tx["wk_short"].format(n=data.view.week, total=data.view.weeks_total) if data.view.weeks_total \
                else tx["wk_short_n"].format(n=data.view.week)
        elif n.finish:
            sub = _month_short(n.finish_max or n.finish, data.lang)
        items.append({"label": _short(getattr(n, f"name_{suffix}")), "state": n.state, "sub": sub, "gap": False})
    if any(n.state == "grey" for n in data.view.nodes):
        items.append({"label": "CEFR / IELTS", "state": "grey", "sub": "", "gap": False})
    if len(items) > MAX_ITEMS:
        cur = next((i for i, it in enumerate(items) if it["state"] == "current"), 0)
        start = max(0, min(cur - 2, len(items) - MAX_ITEMS))
        window = items[start:start + MAX_ITEMS]
        if start + MAX_ITEMS < len(items):
            window = window[:MAX_ITEMS - 1] + [dict(items[-1], gap=True)]
        items = window
    return items


def _route(pen, data: CardData, top: float, left: float, right: float) -> float:
    """Станции линией (до 2 рядов по 5, второй ряд — справа налево). Возвращает высоту."""
    items = _route_items(data)
    rows = 1 if len(items) <= PER_ROW else 2
    left, right = left + 54, right - 54
    n_cols = min(PER_ROW, len(items)) if rows == 1 else PER_ROW
    step = (right - left) / max(1, n_cols - 1) if n_cols > 1 else 0
    gap_y = 136
    pos = []
    for i in range(len(items)):
        row, col = divmod(i, PER_ROW)
        x = left + col * step if row == 0 else right - col * step
        if n_cols == 1:
            x = (left + right) / 2
        pos.append((x, top + 32 + row * gap_y))

    for i in range(len(items) - 1):                       # дорога
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        done = items[i + 1]["state"] in ("done", "current")
        color = C["accent"] if done else C["track"]
        if y1 == y2:
            if items[i + 1]["gap"]:
                xa, xb = sorted((x1, x2))
                xx = xa + 14
                while xx < xb - 14:
                    pen.line([(xx, y1), (min(xx + 12, xb - 14), y1)], fill=C["track"], width=8)
                    xx += 24
            else:
                pen.line([(x1, y1), (x2, y2)], fill=color, width=8)
        else:
            r = (y2 - y1) / 2
            pen.arc((x1 - r, y1, x1 + r, y2), -90, 90, fill=color, width=8)

    tx = TX[data.lang]
    for (x, y), it in zip(pos, items):
        state = it["state"]
        if state == "done":
            r = 19
            pen.ellipse((x - r, y - r, x + r, y + r), fill=C["accent"])
            _check(pen, x, y, r)
        elif state == "current":
            r = 27
            frac = min(1.0, data.view.week / data.view.weeks_total) if data.view.weeks_total else 0.0
            pen.ellipse((x - r - 11, y - r - 11, x + r + 11, y + r + 11), fill=C["accent_soft"])
            if frac:
                pen.arc((x - r - 8, y - r - 8, x + r + 8, y + r + 8), -90, -90 + 360 * frac, fill=C["accent"], width=6)
            pen.ellipse((x - r, y - r, x + r, y + r), fill=C["accent"])
            _star(pen, x, y, 14, C["white"])
        elif state == "grey":
            r = 16
            pen.ellipse((x - r, y - r, x + r, y + r), fill=C["grey"])
            pen.text((x, y), "?", font(700, 18), C["muted"], anchor="mm")
        else:
            r = 15
            pen.ellipse((x - r, y - r, x + r, y + r), fill=C["white"], outline=C["track"], width=5)
        big = state == "current"
        name_font = font(700 if big else 600, 22 if big else 19)
        label = _fit(pen, it["label"], name_font, int(step or 200) - 10)
        ly = y + (44 if big else 30)
        pen.text((x, ly), label, name_font, C["text"] if state in ("done", "current") else C["muted"], anchor="mt")
        sub = tx["here"] if big else it["sub"]
        if sub:
            pen.text((x, ly + (28 if big else 25)), sub, font(600 if big else 500, 16),
                     C["accent_dark"] if big else C["faint"], anchor="mt")
    return 32 + (rows - 1) * gap_y + 100


def _week_track(pen, data: CardData, y: float, left: float, right: float) -> float:
    """Недели внутри станции до экзамена: полоски и флажок. Возвращает высоту."""
    view = data.view
    if not view or not view.weeks_total:
        return 0
    tx = TX[data.lang]
    if data.exam_days is not None and view.next_exam:
        right_text = tx["exam_today"] if data.exam_days == 0 else \
            tx["exam_in"].format(d=schedule.human_date(view.next_exam, data.lang), n=data.exam_days)
    else:
        right_text = ""
    pen.text((left, y), tx["week_of"].format(n=view.week, total=view.weeks_total).capitalize(), font(600, 20), C["text"])
    if right_text:
        pen.text((right, y + 1), right_text, font(500, 18), C["accent_dark"], anchor="ra")
    by = y + 34
    n, gap = view.weeks_total, 6
    seg = (right - left - 34 - gap * (n - 1)) / n
    for i in range(n):
        x0 = left + i * (seg + gap)
        fill = C["accent"] if i + 1 <= view.week else C["track"]
        pen.rect((x0, by, x0 + seg, by + 10), 5, fill=fill)
    fx = right - 22
    pen.line([(fx, by - 8), (fx, by + 18)], fill=C["text"], width=3)               # флажок экзамена
    pen.polygon([(fx + 1.5, by - 8), (fx + 20, by - 2), (fx + 1.5, by + 4)], C["accent"])
    return 58


def _sentences(text: str) -> list[str]:
    out, cur = [], ""
    for word in text.split():
        cur = f"{cur} {word}".strip()
        if cur.endswith("."):
            out.append(cur)
            cur = ""
    return out + ([cur] if cur else [])


def _trend_chart(pen, data: CardData, box) -> bool:
    """Уровень по неделям: линия с заливкой. False — данных мало."""
    pts = [(i, v) for i, v in enumerate(data.trend) if v is not None]
    if len(pts) < 2:
        return False
    x0, y0, x1, y1 = box
    n = max(1, len(data.trend) - 1)
    xy = [(x0 + i * (x1 - x0) / n, y1 - v / 100 * (y1 - y0)) for i, v in pts]
    for k in range(4):                                       # сетка 0, 1, 2, 3
        yy = y1 - k * (y1 - y0) / 3
        pen.line([(x0, yy), (x1, yy)], fill=(0, 0, 0, 18), width=1)
    pen.polygon(xy + [(xy[-1][0], y1), (xy[0][0], y1)], (242, 107, 15, 46))
    pen.line(xy, fill=C["accent"], width=4, joint="curve")
    for k, (x, yy) in enumerate(xy):
        last = k == len(xy) - 1
        r = 6 if last else 3.5
        pen.ellipse((x - r, yy - r, x + r, yy + r), fill=C["white"] if last else C["accent"],
                    outline=C["accent"] if last else None, width=3)
    return True


def render(data: CardData) -> bytes:
    """Рисует карточку. Если не помещается (длинное имя, много показателей) — компактнее."""
    for level in range(3):           # 0 — обычный, 1 — компактный, 2 — плотный
        png, height = _render(data, level)
        if height <= H - 16:
            break
    render.last_height = height  # для автотестов: всё поместилось
    return png


def _render(data: CardData, level: int) -> tuple[bytes, int]:
    compact, tight = level >= 1, level >= 2
    img = _background().copy()
    pen = Pen(img)
    tx = TX[data.lang]
    inner = W - 2 * M
    gap = 10 if tight else 12 if compact else 14
    P = 28                                                    # отступ внутри панели
    L, R = M + P, W - M - P

    # ---- 1. шапка на оранжевом: знак центра, неделя, имя крупно, группа
    y = 30
    _glass(img, (M, y, M + 46, y + 46), r=13, fill=(255, 255, 255, 235))
    logo.draw(img, (M + 4) * S, (y + 4) * S, 38 * S, "light")
    pen.text((M + 60, y + 23), _fit(pen, data.center or "", font(600, 23), inner // 2 - 70), font(600, 23), C["white"],
             anchor="lm")
    pen.text((W - M, y + 23), tx["week"].format(d=data.week_text), font(500, 21), C["white"], anchor="rm")
    y += 60
    size = 54 if compact else 58
    while size > 42 and pen.textlength(data.name, font(800, size)) > inner:
        size -= 2
    for line in _wrap(pen, data.name, font(800, size), inner, 2):
        pen.text((M, y), line, font(800, size), C["white"])
        y += int(size * 1.12)
    y += 6
    cx = M
    cx += _chip(pen, cx, y, f"{tx['group']} {data.group}", font(600, 20), (255, 255, 255, 235), C["accent_dark"]) + 8
    cx += _chip(pen, cx, y, data.subject + (f" · {data.stage_name}" if data.stage_name else ""), font(600, 20),
                (255, 255, 255, 235), C["text"]) + 8
    if data.star:
        _chip(pen, cx, y, tx["star_short"], font(700, 20), C["text"], C["white"], icon="star")
    y += 40 + gap + 4

    # ---- 2. путь по курсу
    body = font(500, 20)
    if data.view and data.view.current:
        lines = []
        now = tx["now"].format(stage=data.stage_name) + (f" — {data.about}" if data.about else "")
        lines.append(now)
        if data.topic and not compact:
            lines.append(tx["topic"].format(t=data.topic))
        if data.finish_line and not (tight and data.view.weeks_total):
            lines.append(data.finish_line)
        if not data.view.weeks_total and data.next_exam_line:
            lines.append(data.next_exam_line)
        wrapped = [w for line in lines for w in _wrap(pen, line, body, inner - 2 * P, 1 if compact else 2)]
        items = _route_items(data)
        route_h = 32 + (136 if len(items) > PER_ROW else 0) + 100
        track_h = 58 if data.view.weeks_total else 0
        h = 20 + 34 + 10 + route_h + 4 + track_h + 30 * len(wrapped) + 14
        _glass(img, (M, y, W - M, y + h))
        pen.text((L, y + 20), tx["path_title"], font(700, 26), C["text"])
        if data.status:
            label = tx[data.status]
            fill, color = (C["ok_soft"], C["ok_dark"]) if data.status == "on_plan" else (C["warn_soft"], C["warn"])
            w = pen.textlength(label, font(600, 18)) + 28
            pen.rect((R - w, y + 18, R, y + 52), 17, fill=fill)
            pen.text((R - w / 2, y + 35), label, font(600, 18), color, anchor="mm")
        ty = y + 20 + 34 + 10
        ty += _route(pen, data, ty, L, R) + 4
        ty += _week_track(pen, data, ty, L, R)
        for line in wrapped:
            pen.text((L, ty), line, body, C["text"])
            ty += 30
        y += h + gap
    else:
        lines = [f"{tx['course']}: {data.subject} · {data.week_line}"]
        if data.topic:
            lines.append(tx["topic"].format(t=data.topic))
        wrapped = [w for line in lines for w in _wrap(pen, line, body, inner - 2 * P, 2)]
        h = 22 + 32 * len(wrapped) + 16
        _glass(img, (M, y, W - M, y + h))
        ty = y + 22
        for line in wrapped:
            pen.text((L, ty), line, body, C["text"])
            ty += 32
        y += h + gap

    # ---- 3. посещаемость за месяц и уровень за 6 недель (две стеклянные плитки)
    has_trend = sum(1 for v in data.trend if v is not None) >= 2
    if data.show_attendance or (has_trend and not tight):
        h = 118 if compact else 126
        both = data.show_attendance and has_trend and not tight
        mid = M + inner / 2
        if data.show_attendance:
            right_edge = mid - 7 if both else W - M
            _glass(img, (M, y, right_edge, y + h))
            pen.text((L, y + 18), tx["attendance"], font(600, 18), C["muted"])
            if data.att_total:
                big = str(data.att_attended)
                pen.text((L, y + 40), big, font(800, 40), C["text"])
                bw = pen.textlength(big, font(800, 40))
                pen.text((L + bw + 10, y + 62), tx["att_of"].format(n=data.att_total), font(500, 20), C["muted"], anchor="lm")
                extra = []
                if data.att_late:
                    extra.append(tx["late"].format(k=data.att_late))
                if data.att_excused:
                    extra.append(tx["excused"].format(k=data.att_excused))
                dot_colors = {"present": C["ok"], "late": C["star"], "absent": C["down"], "excused": C["blue"]}
                marks = data.att_marks[-14:]
                dy = y + h - 28
                for i, m_ in enumerate(marks):
                    dx = L + i * 22
                    pen.ellipse((dx, dy, dx + 14, dy + 14), fill=dot_colors[m_])
                if extra:
                    pen.text((right_edge - P, y + 18), ", ".join(extra), font(500, 17), C["muted"], anchor="ra")
            else:
                pen.text((L, y + 60), tx["no_lessons"], font(600, 22), C["muted"])
        if has_trend and not tight:
            left_edge = mid + 7 if both else M
            _glass(img, (left_edge, y, W - M, y + h))
            pen.text((left_edge + P, y + 18), tx["trend_title"], font(600, 18), C["muted"])
            _trend_chart(pen, data, (left_edge + P + 4, y + 50, W - M - P - 8, y + h - 20))
        y += h + gap

    # ---- 4. показатели недели: полоски 0–3, ответ учителя словами, стрелка «лучше / ниже обычного»
    two = len(data.metrics) > 4
    cols = 2 if two else 1
    rows = -(-len(data.metrics) // cols) if data.metrics else 0
    show_answer = not tight
    cell_h = (56 if not show_answer else 68 if compact else 72) if two else (50 if not show_answer else 64)
    legend = not compact
    summary_lines = _wrap(pen, data.summary, font(600, 21), inner - 2 * P, 1 if tight else 2) if data.summary else []
    praise = data.praise and not tight
    h = 20 + 32 + 10 + rows * cell_h + (26 if legend else 0) + (16 + 30 * len(summary_lines) if summary_lines else 0) \
        + (32 if praise else 0) + 14
    _glass(img, (M, y, W - M, y + h))
    pen.text((L, y + 20), tx["week_title"], font(700, 26), C["text"])
    col_gap = 36
    col_w = (inner - 2 * P - (col_gap if two else 0)) / cols
    top = y + 20 + 32 + 10
    for i, m in enumerate(data.metrics):
        col, row = (i // rows, i % rows) if two else (0, i)
        x0 = L + col * (col_w + col_gap)
        y0 = top + row * cell_h
        arrow_w = 0
        if m.arrow in (1, -1):
            word = tx["better"] if m.arrow == 1 else tx["worse"]
            color = C["ok_dark"] if m.arrow == 1 else C["down"]
            af = font(600, 15)
            arrow_w = pen.textlength(word, af) + 26
            ax = x0 + col_w - arrow_w
            _arrow(pen, ax, y0 + 2, m.arrow == 1, color)
            pen.text((ax + 22, y0 + 11), word, af, color, anchor="lm")
        pen.text((x0, y0), _fit(pen, m.label, font(600, 20), int(col_w - arrow_w - 8)), font(600, 20), C["text"])
        bar_y = y0 + 30
        seg_gap = 5
        seg_w = (col_w - 2 * seg_gap) / 3
        for k in range(3):
            bx = x0 + k * (seg_w + seg_gap)
            pen.rect((bx, bar_y, bx + seg_w, bar_y + 9), 4.5, fill=C["accent"] if k < m.value else C["track"])
        if show_answer and m.answer:
            pen.text((x0, bar_y + 15), _fit(pen, m.answer, font(400, 16), int(col_w)), font(400, 16), C["muted"])
    ty = top + rows * cell_h
    if legend:
        pen.text((L, ty), _fit(pen, tx["legend"], font(400, 15), inner - 2 * P), font(400, 15), C["faint"])
        ty += 26
    if summary_lines:
        ty += 8
        pen.line([(L, ty - 4), (R, ty - 4)], fill=(0, 0, 0, 22), width=1)
        ty += 8
        for line in summary_lines:
            pen.text((L, ty), line, font(600, 21), C["text"])
            ty += 30
    if praise:
        pen.ellipse((L, ty + 4, L + 20, ty + 24), fill=C["ok"])
        _check(pen, L + 10, ty + 14, 10)
        pen.text((L + 30, ty + 14), _fit(pen, data.praise, font(600, 19), inner - 2 * P - 30), font(600, 19),
                 C["ok_dark"], anchor="lm")
    y += h + gap

    # ---- 5. похвала, цель, комментарий учителя
    if data.goal or data.comment or (data.praise and tight):
        comment_lines = _wrap(pen, f"«{data.comment}»", font(400, 21), inner - 2 * P, 1 if tight else 2) \
            if data.comment else []
        h = 18
        if data.praise and tight:
            h += 40 + 12
        if data.goal:
            h += 56 + 10
        if comment_lines:
            h += 24 + 30 * len(comment_lines)
        h += 12
        _glass(img, (M, y, W - M, y + h))
        ty = y + 18
        if data.praise and tight:
            _chip(pen, L, ty, data.praise, font(600, 18), C["ok_soft"], C["ok_dark"], h=40, icon=None)
            ty += 40 + 12
        if data.goal:
            cxx, cyy = L + 22, ty + 28                     # мишень
            for r_, col in ((22, C["accent"]), (15, C["white"]), (9, C["accent"]), (3, C["white"])):
                pen.ellipse((cxx - r_, cyy - r_, cxx + r_, cyy + r_), fill=col)
            pen.text((L + 58, ty + 4), tx["goal"], font(500, 16), C["muted"])
            pen.text((L + 58, ty + 26), _fit(pen, data.goal, font(700, 22), inner - 2 * P - 60), font(700, 22), C["text"])
            ty += 56 + 10
        if comment_lines:
            pen.text((L, ty), tx["comment"], font(500, 16), C["muted"])
            ty += 24
            for line in comment_lines:
                pen.text((L, ty), line, font(400, 21), C["text"])
                ty += 30
        y += h

    if y < H - 70:                                          # подпись внизу, если осталось место
        pen.text((W / 2, H - 34), tx["footer"].format(d=data.week_text), font(500, 18), (255, 255, 255, 255), anchor="mm")
    out = img.resize((W, H), Image.LANCZOS).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=False, compress_level=6)
    return buf.getvalue(), y


KEEP_WEEKS = 8  # карточки старше 8 недель удаляются: их всегда можно нарисовать заново


def save(png: bytes, folder: Path, week: date, student_id: int, group_id: int) -> Path:
    target = folder / week.isoformat()
    target.mkdir(parents=True, exist_ok=True)
    path = target / f"{student_id}-{group_id}.png"
    path.write_bytes(png)
    oldest = (week - timedelta(weeks=KEEP_WEEKS)).isoformat()
    for old in folder.iterdir():
        if old.is_dir() and old.name < oldest:
            for f in old.glob("*.png"):
                f.unlink(missing_ok=True)
            old.rmdir()
    return path
