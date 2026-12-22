"""Версия 3: менеджер центра, кабинет ученика, домашние задания, ученики у учителя и руководителя.
Все данные выдуманные."""

import asyncio
import datetime as dt
import json
import uuid

import pytest
from aiogram.types import Update

from bot import forms, homework, manage, repo, schedule, student
from bot.payload import decode_param
from tests.conftest import ACTOR, OWNER, buttons, last_text, make_group, make_teacher

TEACHER_TG = 600001
MANAGER_TG = 700001
KID_TG = 800001
NOW = dt.datetime(2026, 11, 20, 10, 0, tzinfo=dt.timezone.utc)   # пятница, 15:00 в Ташкенте
TODAY = dt.date(2026, 11, 20)


class Conf:
    forms_url = "https://premiumaplic.github.io/Premiumbasis/"
    owner_id = OWNER


def run(coro):
    return asyncio.run(coro)


def form(chat, user, data):
    data = {"v": 1, "u": str(uuid.uuid4()), **data}
    chat.n += 1
    msg = chat._msg(user, web_app_data={"data": json.dumps(data, ensure_ascii=False), "button_text": "📱"})
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=chat.n + 5000, message=msg)))
    return chat.session.calls[start:]


def texts(calls):
    return [getattr(c, "text", None) or "" for c in calls]


def setup(con, n=3):
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, teacher_id=tid)
    sids = [repo.add_student(con, ACTOR, f"Ученик{i} Тестов", "ru" if i % 2 == 0 else "uz", True, gid, TODAY)
            for i in range(n)]
    return repo.teacher(con, tid), repo.group(con, gid), sids


def send(con, teacher, payload):
    payload.setdefault("u", str(uuid.uuid4()))
    payload.setdefault("v", 1)
    return forms.process(con, teacher, teacher["tg_id"], json.dumps(payload, ensure_ascii=False), NOW, NOW)


def link(con, sid, tg=KID_TG):
    code = repo.make_invite(con, ACTOR, sid)
    assert repo.link_student(con, code, tg)[0] == "ok"
    return repo.student(con, sid)


# ================================================================ менеджер

def test_manager_works_like_owner_but_cannot_appoint(chat, con):
    repo.set_manager(con, OWNER, MANAGER_TG, "Сабина Менеджерова")
    calls = run(chat.send(MANAGER_TG, "/start"))
    assert "Вы — менеджер центра" in " ".join(texts(calls))
    keyboard = [b.text for c in calls if getattr(c, "reply_markup", None) is not None
                and hasattr(c.reply_markup, "keyboard") for row in c.reply_markup.keyboard for b in row]
    assert "Зайти в мини-приложение" in keyboard and manage.BTN_STUDENTS in keyboard and not buttons(calls)
    menu = buttons(run(chat.send(MANAGER_TG, "/menu")))
    assert "👩‍🏫 Учителя" in menu and "🧑‍💼 Менеджер" not in menu
    # кнопка назначения менеджера у менеджера не срабатывает
    calls = run(chat.press(MANAGER_TG, "a:manager:0:0"))
    assert all("Менеджер центра:" not in t for t in texts(calls))
    # владелец видит кнопку и может снять менеджера
    assert "🧑‍💼 Менеджер" in buttons(run(chat.send(OWNER, "/menu")))
    assert "Менеджер центра: Сабина" in last_text(run(chat.press(OWNER, "a:manager:0:0")))
    run(chat.press(OWNER, "a:mgr_off:0:0"))
    assert repo.manager_id(con) is None
    assert "только у сотрудников" in last_text(run(chat.send(MANAGER_TG, "/start")))


def test_owner_appoints_manager_step_by_step(chat, con):
    make_teacher(con, TEACHER_TG)
    run(chat.press(OWNER, "a:mgr_set:0:0"))
    assert "только цифры" in last_text(run(chat.send(OWNER, "абв")))
    assert "уже учитель" in last_text(run(chat.send(OWNER, str(TEACHER_TG))))
    run(chat.send(OWNER, str(MANAGER_TG)))
    calls = run(chat.send(OWNER, "Сабина Менеджерова"))
    assert "менеджер — Сабина Менеджерова" in " ".join(texts(calls))
    assert repo.manager_id(con) == MANAGER_TG and repo.admin_ids(con, Conf) == [OWNER, MANAGER_TG]


def test_manager_gets_teacher_notifications(chat, con):
    teacher, g, sids = setup(con, 1)
    repo.set_manager(con, OWNER, MANAGER_TG, "Сабина")
    calls = form(chat, TEACHER_TG, {"t": "sm", "g": g["id"], "op": "add", "n": "Новенькая Ученица", "l": "ru", "c": 1})
    to = {getattr(c, "chat_id", None) for c in calls if "добавил ученика" in (getattr(c, "text", "") or "")}
    assert to == {OWNER, MANAGER_TG}


# ================================================================ ученики у учителя

def test_teacher_adds_edits_removes_and_invites(con):
    teacher, g, sids = setup(con, 2)
    res = send(con, teacher, {"t": "sm", "g": g["id"], "op": "add", "n": "  Лола   Новая ", "l": "uz", "c": 0, "inv": 1})
    assert "Лола Новая добавлен(а) в группу 10-А" in res.text and len(res.invites) == 1
    new = repo.students_by_name(con, "Лола Новая")[0]
    assert new["card_lang"] == "uz" and not new["consent"] and new["invite_code"] == res.invites[0][1]
    assert repo.current_stage(con, new["id"], "en")["code"] == "a1"
    assert "уже есть в группе" in send(con, teacher, {"t": "sm", "g": g["id"], "op": "add", "n": "Лола Новая",
                                                      "l": "ru", "c": 1}).text
    # ученик из другой группы центра: записывается, а не создаётся заново
    other = make_group(con, "М-1", subject="math", stage=None)
    math_kid = repo.add_student(con, ACTOR, "Жасур Математиков", "ru", True, other, TODAY)
    res = send(con, teacher, {"t": "sm", "g": g["id"], "op": "add", "n": "Жасур Математиков", "l": "ru", "c": 1})
    assert "уже есть в базе" in res.text and repo.is_enrolled(con, math_kid, g["id"])
    assert len(repo.students_by_name(con, "Жасур Математиков")) == 1
    # изменить имя, язык, согласие
    res = send(con, teacher, {"t": "sm", "g": g["id"], "op": "edit", "sid": sids[0], "n": "Азиз Переименов",
                              "l": "uz", "c": 0})
    assert "изменений: 3" in res.text and repo.student(con, sids[0])["full_name"] == "Азиз Переименов"
    for bad in ({"n": "1"}, {"n": "Ученик 007"}, {"l": "en"}, {"c": True}):
        assert "Форма не сохранена" in send(con, teacher, {"t": "sm", "g": g["id"], "op": "edit", "sid": sids[0],
                                                           **bad}).text
    # убрать из группы: история сохраняется, ученик не в архиве
    res = send(con, teacher, {"t": "sm", "g": g["id"], "op": "rm", "sid": sids[1]})
    assert "больше не в группе" in res.text and "архив" in res.notify_owner
    assert not repo.is_enrolled(con, sids[1], g["id"]) and repo.student(con, sids[1])["active"]
    # чужой ученик — отказ
    assert "ни один ученик" in send(con, teacher, {"t": "sm", "g": g["id"], "op": "inv", "sid": sids[1]}).text
    assert send(con, teacher, {"t": "sm", "g": g["id"], "op": "inv", "sid": sids[0]}).invites


def test_teacher_cannot_manage_foreign_group(con):
    teacher, g, sids = setup(con, 1)
    foreign = make_group(con, "11-Б")
    res = send(con, teacher, {"t": "sm", "g": foreign, "op": "add", "n": "Кто То", "l": "ru", "c": 1})
    assert "не назначена" in res.text


# ================================================================ домашние задания

def test_homework_add_notify_close(con):
    teacher, g, sids = setup(con, 2)
    link(con, sids[0])
    res = send(con, teacher, {"t": "hw", "g": g["id"], "op": "add", "x": "Unit 5, упр. 3–4  ", "due": "2026-11-23",
                              "qz": "en/a1/2"})
    assert "Сообщение получили учеников: 1" in res.text
    assert res.notify_students[0][0] == KID_TG and "Unit 5, упр. 3–4 Срок — 23.11." in res.notify_students[0][1]
    hw = homework.for_group(con, g["id"])[0]
    assert hw["quiz"] == "en/a1/2" and hw["done"] == 0
    cases = [({"x": ""}, "от 1 до 300"), ({"x": "ж" * 301}, "от 1 до 300"),
             ({"x": "a", "due": "2026-11-19"}, "от сегодняшнего"), ({"x": "a", "due": "2027-02-01"}, "от сегодняшнего"),
             ({"x": "a", "qz": "math/g5/1"}, "повреждены"), ({"x": "a", "qz": "en/../1"}, "повреждены")]
    for extra, reason in cases:
        assert reason in send(con, teacher, {"t": "hw", "g": g["id"], "op": "add", **extra}).text, extra
    for _ in range(homework.ACTIVE_MAX - 1):
        send(con, teacher, {"t": "hw", "g": g["id"], "op": "add", "x": "ещё"})
    assert "12 открытых" in send(con, teacher, {"t": "hw", "g": g["id"], "op": "add", "x": "лишнее"}).text
    assert "закрыто" in send(con, teacher, {"t": "hw", "g": g["id"], "op": "close", "id": hw["id"]}).text
    assert homework.active_count(con, g["id"]) == homework.ACTIVE_MAX - 1
    data = decode_param(__import__("bot.hub", fromlist=["x"]).url(con, Conf, g, "ru", TODAY).split("#d=")[1])
    assert len(data["hw"]) == homework.ACTIVE_MAX - 1 and data["st"][0][6] == 1 and data["sa"] == 1


# ================================================================ кабинет ученика

def test_student_links_by_invite_and_opens_cabinet(chat, con):
    teacher, g, sids = setup(con, 2)
    repo.set_setting(con, ACTOR, "bot_username", "school_test_bot", quiet=True)
    calls = form(chat, TEACHER_TG, {"t": "sm", "g": g["id"], "op": "inv", "sid": sids[0]})
    invite = next(t for t in texts(calls) if "Приглашение в кабинет" in t)
    code = invite.split("start=s_")[1].split()[0]
    assert "https://t.me/school_test_bot?start=s_" in invite
    # посторонний без кода — нет доступа; с неверным кодом — понятный отказ
    assert "ученик центра" in last_text(run(chat.send(KID_TG, "/start")))
    assert "не подошло" in last_text(run(chat.send(KID_TG, "/start s_wrongcode")))
    calls = run(chat.send(KID_TG, f"/start s_{code}"))
    assert "кабинет подключён к ученику Ученик0 Тестов" in " ".join(texts(calls))
    markup = calls[-1].reply_markup
    cab = [b for row in markup.keyboard for b in row if b.web_app]
    assert cab and cab[0].text == "Зайти в мини-приложение" and "/student/#d=" in cab[0].web_app.url
    data = decode_param(cab[0].web_app.url.split("#d=")[1])
    assert data["f"] == "stu" and data["me"][1] == "Ученик0" and data["g"][0]["n"] == "10-А"
    assert "Тестов" not in json.dumps(data["g"], ensure_ascii=False)
    # владельцу и учителю пришло уведомление; код одноразовый
    assert any("подключил кабинет" in t for t in texts(calls))
    assert repo.student(con, sids[0])["invite_code"] is None
    assert "не подошло" in last_text(run(chat.send(KID_TG + 1, f"/start s_{code}")))
    # повторный /start — снова кабинет; чужие кнопки не работают
    assert "Зайти в мини-приложение" in last_text(run(chat.send(KID_TG, "/start")))
    assert "Зайти в мини-приложение" in last_text(run(chat.send(KID_TG, "что-нибудь")))
    calls = run(chat.press(KID_TG, "a:groups:0:0"))
    assert all("Группы" not in t for t in texts(calls))


def test_one_telegram_one_student(con):
    teacher, g, sids = setup(con, 2)
    link(con, sids[0])
    code = repo.make_invite(con, ACTOR, sids[1])
    status, row = repo.link_student(con, code, KID_TG)
    assert status == "taken" and row["id"] == sids[0]
    repo.set_setting(con, ACTOR, "students_app_on", "0")
    assert repo.link_student(con, code, KID_TG + 5)[0] == "off"
    repo.set_setting(con, ACTOR, "students_app_on", "1")
    con.execute("UPDATE students SET invite_at = datetime('now', '-15 days') WHERE id = ?", (sids[1],))
    assert repo.link_student(con, code, KID_TG + 5)[0] == "bad"


def test_student_practice_and_homework_xp(con):
    teacher, g, sids = setup(con, 1)
    kid = link(con, sids[0])
    send(con, teacher, {"t": "hw", "g": g["id"], "op": "add", "x": "Слова Unit 3"})
    hw_id = homework.for_group(con, g["id"])[0]["id"]

    def submit(body, now=NOW):
        raw = json.dumps({"v": 1, "t": "stu", "u": str(uuid.uuid4()), **body})
        return student.process(con, kid, KID_TG, raw, now, now)

    res = submit({"r": [["en/a1/1", 10, 10], ["en/a1/2", 8, 5]], "h": [[hw_id, 1]]})
    assert res.ok and "уроков практики: 2, очков: +35" in res.text and "заданий: 1" in res.text
    xp = student.xp_total(con, kid["id"])
    assert (xp["pr"], xp["hw"]) == (35, 10)
    assert homework.for_group(con, g["id"])[0]["done"] == 1
    # дневной предел
    for _ in range(6):
        res = submit({"r": [["en/a1/3", 10, 10]]})
    assert student.xp_today(con, kid["id"], TODAY) == 150 and "Дневной предел" in res.text
    # серия дней и ранг
    con.execute("INSERT INTO practice (student_id, subject, set_code, total, correct, xp, day) "
                "VALUES (?, 'en', 'en/a1/1', 5, 5, 0, '2026-11-19')", (kid["id"],))
    assert student.streak(con, kid["id"], TODAY) == 2
    assert student.rank(0) == (0, 0, 200) and student.rank(650)[0] == 2 and student.rank(9999) == (5, 6000, 0)
    # неверные данные: чужой предмет, ответов больше, чем вопросов, лишние поля
    for body in ({"r": [["math/g5/1", 10, 5]]}, {"r": [["en/a1/1", 10, 11]]}, {"r": [["en/a1/1", 2, 1]]},
                 {"r": [["en/a1/x", 10, 1]]}, {"h": [[hw_id, True]]}, {"r": "x"}, {}):
        assert not submit(body).ok, body
    # задание из закрытой группы молча пропускается
    other = make_group(con, "11-Б")
    send(con, teacher, {"t": "hw", "g": g["id"], "op": "add", "x": "второе"})
    foreign = homework.add(con, ACTOR, other, "чужое", None, None)
    res = submit({"h": [[foreign, 1]]})
    assert res.ok and not homework.done_ids(con, foreign)


def test_student_payload_has_report_skills_and_fits(con):
    from bot import profiles, reports
    teacher, g, sids = setup(con, 1)
    kid = link(con, sids[0])
    qs = reports.questions_for_group(con, g)
    reports.save_weekly(con, 1, g["id"], dt.date(2026, 11, 16), kid["id"], {q["id"]: 2 for q in qs}, "Хорошо", True)
    crit = profiles.criteria_for(con, "en")
    profiles.save_ratings(con, 1, kid["id"], "en", g["id"], TODAY, {crit[0]["id"]: 7})
    for i in range(12):
        homework.add(con, ACTOR, g["id"], "Задание " + "ж" * 280, TODAY + dt.timedelta(days=3), "en/a1/1")
    link_ = student.url(con, Conf, kid, TODAY)
    assert link_ and len(link_) <= student.STUDENT_LIMIT
    data = decode_param(link_.split("#d=")[1])
    grp = data["g"][0]
    assert grp["rep"][0] == "2026-11-16" and grp["rep"][2] == "Хорошо" and grp["rep"][3] == 1
    assert grp["rep"][1][0][0] == "Домашнее задание" and grp["cr"][0][1] == 7
    assert grp["cs"][1] == "a1" and grp["stg"][0][1] == "Starter"
    assert data["xp"][0] == student.xp_total(con, kid["id"])["all"] > 0
    assert len(data["hw"]) >= 10


def test_archive_cuts_cabinet(chat, con):
    teacher, g, sids = setup(con, 1)
    link(con, sids[0])
    repo.archive_student(con, ACTOR, sids[0], TODAY)
    assert repo.student(con, sids[0])["tg_id"] is None
    assert "ученик центра" in last_text(run(chat.send(KID_TG, "/start")))


# ================================================================ ученики центра (руководитель)

def test_owner_students_ops(chat, con):
    teacher, g, sids = setup(con, 3)
    g2 = make_group(con, "11-Б", teacher_id=teacher["id"], stage="a2")
    b1 = repo.stage_by_code(con, "en", "b1")["id"]
    link(con, sids[2])
    ops = [["add", "Ирода Новикова", "uz", 1, g["id"]], ["add", "Без Группы", "ru", 0, 0],
           ["edit", sids[0], "Азиз Иной", "uz", 0], ["move", sids[1], g["id"], g2],
           ["stage", sids[1], b1], ["unlink", sids[2]], ["invite", sids[0]], ["archive", 99999]]
    calls = form(chat, OWNER, {"t": "os", "ops": ops})
    text = " ".join(texts(calls))
    assert "Сохранено изменений: 7" in text and "Пропущено" in text and "№99999" in text
    assert "Приглашение в кабинет ученика — Азиз Иной" in text
    assert repo.students_by_name(con, "Без Группы") and repo.is_enrolled(con, sids[1], g2)
    assert repo.current_stage(con, sids[1], "en")["code"] == "b1"
    assert repo.student(con, sids[2])["tg_id"] is None
    # повтор той же отправки и испорченные данные
    data = {"v": 1, "u": str(uuid.uuid4()), "t": "os", "ops": [["archive", sids[0]]]}
    raw = json.dumps(data)
    chat.n += 1
    run(chat.dp.feed_update(chat.bot, Update(update_id=9001, message=chat._msg(
        OWNER, web_app_data={"data": raw, "button_text": "x"}))))
    assert not repo.student(con, sids[0])["active"]
    calls = []
    for bad in ([["add", "X", "ru", 1, 0]], [["edit", sids[1], "Имя Норм", "en", 1]], [["fly", 1]],
                [["move", sids[1], g2, g2]], [["stage", sids[1], 99999]]):
        calls = form(chat, OWNER, {"t": "os", "ops": bad})
        assert "не сохранены" in last_text(calls), bad
    # учитель не может прислать изменения руководителя
    calls = form(chat, TEACHER_TG, {"t": "os", "ops": [["archive", sids[1]]]})
    assert repo.student(con, sids[1])["active"]


def test_students_section_payload_and_split(con):
    teacher, g, sids = setup(con, 2)
    links = manage.urls(con, Conf, TODAY)
    assert len(links) == 1
    data = decode_param(links[0].split("#d=")[1])
    assert data["f"] == "ostu" and data["s"][0][1] == "Ученик0 Тестов" and data["s"][0][5] == [g["id"]]
    assert data["gr"][0][1] == "10-А" and "en" in data["stg"]
    import random
    rnd = random.Random(7)
    syll = ["ба", "ди", "ло", "ну", "ра", "се", "ти", "жа", "шо", "му", "зи", "ка", "фе", "хо", "ю", "я"]

    def word():
        return "".join(rnd.choice(syll) for _ in range(rnd.randint(2, 4))).capitalize()
    for i in range(700):
        repo.add_student(con, ACTOR, f"{word()} {word()}ова", "ru", True, g["id"], TODAY)
    links = manage.urls(con, Conf, TODAY)
    assert len(links) >= 2 and all(len(x) <= manage.STUDENTS_LIMIT for x in links)
    parts = [decode_param(x.split("#d=")[1]) for x in links]
    assert sum(len(p["s"]) for p in parts) == 702 and parts[0]["part"][:2] == [1, len(links)]


def test_owner_keyboard_has_students_app(con):
    from bot import panel
    setup(con, 1)
    markup = panel.keyboard(con, Conf)
    names = [b.text for row in markup.keyboard for b in row]
    assert names == ["Зайти в мини-приложение", manage.BTN_STUDENTS]


@pytest.mark.parametrize("value", ["", "abc", "12"])
def test_manager_id_parsing(con, value):
    repo.set_setting(con, ACTOR, "manager_tg_id", value)
    assert repo.manager_id(con) == (12 if value == "12" else None)


# ================================================================ учебный контент и страницы

def test_practice_content_is_valid():
    """Каждый набор практики открывается в кабинете, а его код проходит проверку бота."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "docs" / "content" / "en"
    index = json.loads((root / "index.json").read_text(encoding="utf-8"))
    from bot import db
    con = db.connect(":memory:")
    db.migrate(con)
    codes = {r["code"] for r in con.execute("SELECT code FROM stages WHERE subject = 'en'")}
    assert set(index["stages"]) == codes          # у каждой станции английского есть уроки
    for code, sets in index["stages"].items():
        data = json.loads((root / f"{code}.json").read_text(encoding="utf-8"))
        assert [[s["n"], s["t"], len(s["items"])] for s in data["sets"]] == sets
        for s in data["sets"]:
            assert student.SET_RE.match(f"en/{code}/{s['n']}") and homework.QUIZ_RE.match(f"en/{code}/{s['n']}")
            assert 5 <= len(s["items"]) <= 12
            for item in s["items"]:
                assert item["k"] in ("ch", "gap", "ord", "mean", "pair"), item
                if item["k"] in ("ch", "mean"):
                    assert 0 <= item["a"] < len(item["o"]) and len(set(item["o"])) == len(item["o"]), item
                if item["k"] == "gap":
                    assert "___" in item["q"] and item["a"], item
                if item["k"] == "pair":
                    assert len(item["p"]) == 4, item


def test_student_page_files_exist():
    from pathlib import Path
    docs = Path(__file__).resolve().parents[1] / "docs"
    for name in ("student/index.html", "student/student.js", "student/mathgen.js", "owner/students.js"):
        assert (docs / name).exists(), name
