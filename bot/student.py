"""Кабинет ученика (docs/student/): что ученик видит в своём приложении и что оттуда приходит.

Ученик подключается к боту по одноразовому приглашению от учителя или руководителя.
Под полем ввода у него одна кнопка-приложение «Кабинет»: группы, станция на карте, последний
отчёт учителя, навыки, домашние задания, практика (тесты) и личный ранг E → S.

Очки (XP) считает бот, а не страница:
  • урок практики — 2 очка за верный ответ, +5 за урок без ошибок (не больше xp_daily_cap в день);
  • домашнее задание отмечено «сделал» — 10;
  • недельный отчёт учителя — до 15 (по среднему уровню), звезда недели — 30.
Ранг личный: в кабинете нет общей таблицы и сравнения с другими учениками.
"""

import json
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

from bot import homework, hub, profiles, repo, reports, schedule
from bot.payload import SEND_DATA_LIMIT, byte_size, encode_param
from bot.texts import t

STUDENT_LIMIT = 6000
RANKS = [("E", 0), ("D", 200), ("C", 600), ("B", 1400), ("A", 3000), ("S", 6000)]
HW_XP, STAR_XP, REPORT_XP = 10, 30, 5
SET_RE = re.compile(r"^([a-z]{2,4})/([a-z0-9-]{1,12})/(\d{1,2})$")
RESULTS_MAX = 12
HW_MARKS_MAX = 30
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def lang_of(student) -> str:
    return "uz" if student["card_lang"] == "uz" else "ru"


# ================================================================ очки и ранг

def rank(xp: int) -> tuple[int, int, int]:
    """(номер ранга 0–5, очки начала ранга, очки следующего ранга или 0 для S)."""
    idx = 0
    for i, (_, floor) in enumerate(RANKS):
        if xp >= floor:
            idx = i
    nxt = RANKS[idx + 1][1] if idx + 1 < len(RANKS) else 0
    return idx, RANKS[idx][1], nxt


def rank_name(xp: int) -> str:
    return RANKS[rank(xp)[0]][0]


def xp_today(con, student_id: int, today: date) -> int:
    return con.execute("SELECT coalesce(sum(xp), 0) FROM practice WHERE student_id = ? AND day = ?",
                       (student_id, today.isoformat())).fetchone()[0]


def xp_total(con, student_id: int) -> dict:
    """Очки по источникам: {"pr": практика, "hw": домашка, "rp": отчёты учителя, "sr": звёзды, "all": всего}."""
    pr = con.execute("SELECT coalesce(sum(xp), 0) FROM practice WHERE student_id = ?", (student_id,)).fetchone()[0]
    hw = con.execute("SELECT count(*) FROM homework_done WHERE student_id = ?", (student_id,)).fetchone()[0] * HW_XP
    rp = sr = 0
    for r in con.execute("SELECT r.star, avg(a.value) AS lv FROM weekly_reports r "
                         "LEFT JOIN weekly_answers a ON a.report_id = r.id WHERE r.student_id = ? GROUP BY r.id",
                         (student_id,)):
        rp += round((r["lv"] or 0) * REPORT_XP)
        sr += STAR_XP if r["star"] else 0
    return {"pr": pr, "hw": hw, "rp": rp, "sr": sr, "all": pr + hw + rp + sr}


def streak(con, student_id: int, today: date) -> int:
    """Сколько дней подряд ученик занимался практикой (сегодня или вчера — последний день серии)."""
    days = {date.fromisoformat(r[0]) for r in con.execute(
        "SELECT DISTINCT day FROM practice WHERE student_id = ? AND day >= ?",
        (student_id, (today - timedelta(days=400)).isoformat()))}
    day = today if today in days else today - timedelta(days=1)
    n = 0
    while day in days:
        n += 1
        day -= timedelta(days=1)
    return n


def best_results(con, student_id: int, limit: int = 80) -> dict[str, list[int]]:
    """Лучший результат по каждому набору практики: {"en/a1/3": [верно, всего, раз пройден]}."""
    out = {}
    for r in con.execute("SELECT set_code, max(correct * 100 / total) AS pct, count(*) AS k, "
                         "max(day) AS last FROM practice WHERE student_id = ? GROUP BY set_code "
                         "ORDER BY last DESC LIMIT ?", (student_id, limit)):
        out[r["set_code"]] = [r["pct"], r["k"]]
    return out


def week_activity(con, student_id: int, today: date) -> str:
    """Семь знаков за последние 7 дней (от старого к сегодняшнему): 1 — была практика."""
    days = {r[0] for r in con.execute("SELECT DISTINCT day FROM practice WHERE student_id = ? AND day >= ?",
                                       (student_id, (today - timedelta(days=6)).isoformat()))}
    return "".join("1" if (today - timedelta(days=i)).isoformat() in days else "0" for i in range(6, -1, -1))


# ================================================================ данные кабинета

def _last_report(con, g, student_id: int, today: date, lang: str) -> list | None:
    """[неделя, [[вопрос, ответ 0–3, текст ответа]], комментарий, звезда, цель] — последний отчёт за 8 недель."""
    suffix = "uz" if lang == "uz" else "ru"
    current = reports.week_start(today)
    weeks = [current - timedelta(weeks=i) for i in range(8)]
    saved = reports.reports_for_weeks(con, g["id"], weeks).get(student_id, {})
    if not saved:
        return None
    week = max(saved)
    item = saved[week]
    qs = {q["id"]: q for q in reports.questions_for(con, g["subject"])}
    answers = [[q[f"text_{suffix}"], item["answers"][qid], q[f"opt{item['answers'][qid]}_{suffix}"]]
               for qid, q in qs.items() if qid in item["answers"]]
    goal = reports.goal(con, item.get("goal") or 0)
    return [week, answers, item["comment"] or "", 1 if item.get("star") else 0,
            goal[f"text_{suffix}"] if goal else ""]


def _group(con, g, student, today: date, lang: str) -> dict:
    suffix = "uz" if lang == "uz" else "ru"
    sid = student["id"]
    cur = repo.current_stage(con, sid, g["subject"]) if g["has_map"] else None
    crit = profiles.criteria_for(con, g["subject"])
    ratings = profiles.latest_ratings(con, [sid], g["subject"]).get(sid, [])
    topics = profiles.topics_of(con, [sid], g["subject"]).get(sid, {"learned": [], "unclear": []})
    header = schedule.group_header(g, lang, today).split(" · ", 1)
    return {
        "id": g["id"], "n": g["name"], "sj": g[f"subject_{suffix}"], "sc": g["subject"],
        "tn": repo.short_name(g["teacher_name"]) if g["teacher_name"] else "",
        "hdr": header[1] if len(header) > 1 else "",
        "days": g["weekdays"], "tm": g["lesson_time"],
        **hub.timing(g, today),
        "cs": [cur["stage_id"], cur["code"]] if cur else [g["stage_id"] or 0, g["stage_code"] or ""],
        "stg": hub.stations(con, g["subject"], lang) if g["has_map"] else [],
        "hist": hub.history(con, g["id"], [student], today)[sid],
        "rep": _last_report(con, g, sid, today, lang),
        "cr": [[c[f"name_{suffix}"], ratings[0]["v"].get(c["id"], 0) if ratings else 0,
                ratings[1]["v"].get(c["id"], 0) if len(ratings) > 1 else 0] for c in crit],
        "cro": ratings[0]["on"] if ratings else "",
        "tp": [topics["learned"][:10], topics["unclear"][:10], [len(topics["learned"]), len(topics["unclear"])]],
        "topic": g["current_topic"] or "",
    }


def payload(con, student, today: date) -> dict:
    lang = lang_of(student)
    groups = repo.active_student_groups(con, student["id"])
    xp = xp_total(con, student["id"])
    idx, floor, nxt = rank(xp["all"])
    hw = homework.for_student(con, student["id"], [g["id"] for g in groups])
    first = student["full_name"].split()[0] if student["full_name"].split() else student["full_name"]
    return {
        "v": 3, "f": "stu", "lang": lang, "today": today.isoformat(), "cn": repo.get_setting(con, "center_name"),
        "me": [student["id"], first, repo.short_name(student["full_name"])],
        "xp": [xp["all"], xp["pr"], xp["hw"], xp["rp"], xp["sr"]],
        "rk": [idx, floor, nxt],
        "td": [xp_today(con, student["id"], today), repo.get_int(con, "xp_daily_cap", 150)],
        "sk": streak(con, student["id"], today),
        "wa": week_activity(con, student["id"], today),
        "pr": best_results(con, student["id"]),
        "g": [_group(con, g, student, today, lang) for g in groups],
        # домашние задания: [номер, группа, текст, срок, набор практики, сделано 0/1, дата выдачи]
        "hw": [[h["id"], h["group_id"], h["text"], h["due_date"] or "", h["quiz"] or "",
                1 if h["done_at"] else 0, (h["created_at"] or "")[:10]] for h in hw[:20]],
    }


def _trim_steps():
    def no_about(d):
        for g in d["g"]:
            for s in g["stg"]:
                s[3] = ""

    def few_topics(d):
        for g in d["g"]:
            g["tp"][0], g["tp"][1] = g["tp"][0][:3], g["tp"][1][:3]

    def few_results(d):
        d["pr"] = dict(list(d["pr"].items())[:20])

    def short_hw(d):
        d["hw"] = [h[:2] + [h[2][:120]] + h[3:] for h in d["hw"][:10]]

    return [no_about, few_topics, few_results, short_hw]


def url(con, conf, student, today: date | None = None) -> str | None:
    data = payload(con, student, today or schedule.today())
    link = f"{conf.forms_url}student/#d={encode_param(data)}"
    for step in _trim_steps():
        if len(link) <= STUDENT_LIMIT:
            return link
        step(data)
        link = f"{conf.forms_url}student/#d={encode_param(data)}"
    return link if len(link) <= STUDENT_LIMIT else None


def keyboard(con, conf, student, today: date | None = None) -> ReplyKeyboardMarkup:
    lang = lang_of(student)
    link = url(con, conf, student, today)
    rows = [[KeyboardButton(text=t("btn_enter_app", lang), style="primary", web_app=WebAppInfo(url=link))]] if link else []
    rows.append([KeyboardButton(text=t("btn_refresh", lang))])
    return ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True, keyboard=rows,
                               input_field_placeholder=t("student_placeholder", lang))


# ================================================================ данные из кабинета

class StudentFormError(Exception):
    pass


@dataclass
class Saved:
    text: str
    ok: bool = True
    lines: list[str] = field(default_factory=list)


def _ints(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _parse(raw: str) -> dict:
    if byte_size(raw) > SEND_DATA_LIMIT:
        raise StudentFormError
    try:
        data = json.loads(raw)
    except ValueError:
        raise StudentFormError from None
    if (not isinstance(data, dict) or data.get("v") != 1 or data.get("t") != "stu"
            or not isinstance(data.get("u"), str) or not UUID_RE.match(data["u"])):
        raise StudentFormError
    return data


def _results(data, subjects: set[str]) -> list[tuple[str, str, int, int]]:
    items = data.get("r", [])
    if not isinstance(items, list) or len(items) > RESULTS_MAX:
        raise StudentFormError
    out = []
    for item in items:
        if (not isinstance(item, list) or len(item) != 3 or not isinstance(item[0], str)
                or not _ints(item[1]) or not _ints(item[2]) or not 3 <= item[1] <= 40 or not 0 <= item[2] <= item[1]):
            raise StudentFormError
        m = SET_RE.match(item[0])
        if not m or m.group(1) not in subjects:
            raise StudentFormError
        out.append((item[0], m.group(1), item[1], item[2]))
    return out


def _marks(con, data, group_ids: set[int]) -> list[tuple[int, bool]]:
    items = data.get("h", [])
    if not isinstance(items, list) or len(items) > HW_MARKS_MAX:
        raise StudentFormError
    out, seen = [], set()
    for item in items:
        if (not isinstance(item, list) or len(item) != 2 or not _ints(item[0]) or item[1] not in (0, 1)
                or isinstance(item[1], bool) or item[0] in seen):
            raise StudentFormError
        seen.add(item[0])
        hw = homework.get(con, item[0])
        if hw is None or not hw["active"] or hw["group_id"] not in group_ids:
            continue   # задание закрыли или ученика перевели — молча пропускаем
        out.append((item[0], item[1] == 1))
    return out


def lesson_xp(total: int, correct: int) -> int:
    return correct * 2 + (5 if correct == total and total >= 5 else 0)


def process(con, student, tg_id: int, raw: str, sent_at: datetime, now: datetime) -> Saved:
    from bot.db import tx

    lang = lang_of(student)
    today = now.astimezone(schedule.TZ).date()
    groups = repo.active_student_groups(con, student["id"])
    try:
        data = _parse(raw)
        if reports.submission_seen(con, data["u"]):
            return Saved(t("duplicate", lang), ok=False)
        results = _results(data, {g["subject"] for g in groups})
        marks = _marks(con, data, {g["id"] for g in groups})
        if not results and not marks and not data.get("h"):
            raise StudentFormError
    except StudentFormError:
        return Saved(t("student_rejected", lang), ok=False)
    cap = repo.get_int(con, "xp_daily_cap", 150)
    gained = 0
    with tx(con):
        left = max(0, cap - xp_today(con, student["id"], today))
        for code, subject, total, correct in results:
            xp = min(lesson_xp(total, correct), left)
            left -= xp
            gained += xp
            con.execute("INSERT INTO practice (student_id, subject, set_code, total, correct, xp, day) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?)", (student["id"], subject, code, total, correct, xp, today.isoformat()))
        done = sum(1 for hw_id, flag in marks if homework.set_done(con, student["id"], hw_id, flag) and flag)
        reports.record_submission(con, data["u"], tg_id, "stu", "saved")
    lines = []
    if results:
        lines.append(t("student_saved_practice", lang, n=len(results), xp=gained))
        if gained < sum(lesson_xp(n, ok) for _, _, n, ok in results):
            lines.append(t("student_cap", lang, cap=cap))
    if marks:
        lines.append(t("student_saved_hw", lang, n=done))
    total = xp_total(con, student["id"])["all"]
    lines.append(t("student_rank_line", lang, rank=rank_name(total), xp=total))
    return Saved("\n".join(lines), lines=lines)
