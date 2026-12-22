"""Сквозные сценарии в чате (Telegram заменён заглушкой). Все данные выдуманные."""

import asyncio

from bot import repo
from tests.conftest import OWNER, buttons, last_text, make_group, make_teacher

STRANGER = 999001
TEACHER_TG = 600001


def run(coro):
    return asyncio.run(coro)


def test_stranger_gets_no_access_and_id(chat):
    calls = run(chat.send(STRANGER, "/start"))
    text = last_text(calls)
    assert "только у сотрудников" in text and str(STRANGER) in text and "xizmat boti" in text
    assert "999001" in last_text(run(chat.send(STRANGER, "/myid")))
    # никакие кнопки владельца не срабатывают
    calls = run(chat.press(STRANGER, "a:groups:0:0"))
    assert all("Группы" not in (getattr(c, "text", "") or "") for c in calls)


def test_group_chat_is_ignored(chat):
    assert run(chat.send(OWNER, "/start", chat_type="group")) == []


def test_owner_menu_and_add_teacher(chat, con):
    # /start: одно сообщение и кнопка приложения, меню из кнопок в чате нет
    calls = run(chat.send(OWNER, "/start"))
    assert not buttons(calls) and "Здравствуйте" in last_text(calls)
    assert calls[-1].reply_markup.keyboard[0][0].text == "Зайти в мини-приложение"
    # запасное меню (если связь с ботом не запущена) — только по команде /menu
    calls = run(chat.send(OWNER, "/menu"))
    assert "Запасное меню" in last_text(calls) and "👩‍🏫 Учителя" in buttons(calls)
    run(chat.press(OWNER, "a:t_add:0:0"))
    assert "Нужны только цифры" in last_text(run(chat.send(OWNER, "двенадцать")))
    run(chat.send(OWNER, "600001"))
    calls = run(chat.send(OWNER, "Дилноза Каримова"))
    assert "Oʻzbekcha" in buttons(calls)
    calls = run(chat.press(OWNER, "a:t_add_lang:0:1"))
    assert "Учитель добавлен" in last_text(calls)
    t = repo.teacher_by_tg(con, 600001)
    assert t["name"] == "Дилноза Каримова" and t["lang"] == "uz"
    assert con.execute("SELECT count(*) FROM audit_log WHERE tg_id = ?", (OWNER,)).fetchone()[0] == 1


def test_owner_creates_group_step_by_step(chat, con):
    tid = make_teacher(con, TEACHER_TG)
    run(chat.press(OWNER, "a:g_add:0:0"))
    run(chat.send(OWNER, "10-А"))
    run(chat.press(OWNER, "a:g_add_subj:0:0"))                 # Английский
    run(chat.press(OWNER, f"a:g_add_teacher:0:{tid}"))
    a1 = repo.stage_by_code(con, "en", "a1")["id"]
    run(chat.press(OWNER, f"a:g_add_stage:0:{a1}"))
    run(chat.send(OWNER, "01.09.2026"))
    run(chat.press(OWNER, "a:g_add_day:0:1"))
    run(chat.press(OWNER, "a:g_add_day:0:3"))
    run(chat.press(OWNER, "a:g_add_day:0:0"))
    calls = run(chat.send(OWNER, "15:00"))
    assert "Пн, Ср" in last_text(calls)
    calls = run(chat.press(OWNER, "a:g_add_ok:0:0"))
    assert "Группа создана" in last_text(calls)
    g = repo.group_by_name(con, "10-А")
    assert g["teacher_id"] == tid and g["weekdays"] == "1,3" and g["lesson_time"] == "15:00"


def test_owner_adds_student_and_toggles_consent(chat, con):
    gid = make_group(con)
    run(chat.press(OWNER, f"a:s_add:{gid}:0"))
    assert "имя и фамилия" in last_text(run(chat.send(OWNER, "Азиз"))).lower()
    run(chat.send(OWNER, "Азиз Каримов"))
    run(chat.press(OWNER, "a:s_add_lang:0:1"))
    calls = run(chat.press(OWNER, "a:s_add_consent:0:0"))
    assert "Ученик добавлен" in last_text(calls) and "Курс A1" in last_text(calls)
    sid = repo.group_students(con, gid)[0]["id"]
    run(chat.press(OWNER, f"a:s_consent:{sid}:{gid}"))
    s = repo.student(con, sid)
    assert s["consent"] == 1 and s["card_lang"] == "uz"


def test_settings_validation(chat, con):
    run(chat.press(OWNER, "a:set:0:2"))    # время напоминания
    assert "не позже 21:00" in last_text(run(chat.send(OWNER, "22:30")))
    run(chat.send(OWNER, "19:00"))
    assert repo.get_setting(con, "reminder_time") == "19:00"


def test_teacher_sees_only_own_groups(chat, con):
    from bot.payload import decode_param
    tid = make_teacher(con, TEACHER_TG)
    other = make_teacher(con, 600002, "Другой Учитель")
    mine = make_group(con, "10-А", teacher_id=tid)
    foreign = make_group(con, "11-Б", teacher_id=other)
    calls = run(chat.send(TEACHER_TG, "/start"))
    reply = calls[-1]
    assert "журнал ваших групп" in reply.text and "кнопку с названием группы" in reply.text
    keyboard = [b for row in reply.reply_markup.keyboard for b in row]
    apps = [b for b in keyboard if b.web_app]
    assert [b.text for b in apps] == ["📱 10-А · Английский"]                 # только своя группа
    assert apps[0].web_app.url.startswith("https://example.github.io/Repo/app/#d=")
    data = decode_param(apps[0].web_app.url.split("#d=")[1])
    assert data["gid"] == mine and data["hdr"].startswith("Курс A1")
    assert "🔄 Обновить" in [b.text for b in keyboard]
    # старая кнопка выбора группы тоже ведёт в приложение, а чужую группу не открыть
    calls = run(chat.press(TEACHER_TG, f"t:group:{mine}"))
    assert "Группа 10-А · Курс A1" in last_text(calls)
    assert repo.teacher(con, tid)["current_group_id"] == mine
    calls = run(chat.press(TEACHER_TG, f"t:group:{foreign}"))
    assert any(type(c).__name__ == "AnswerCallbackQuery" and c.show_alert for c in calls)
    # учитель не может пользоваться меню владельца
    calls = run(chat.press(TEACHER_TG, "a:groups:0:0"))
    assert not any("Группы (" in (getattr(c, "text", "") or "") for c in calls)


def test_disabled_teacher_loses_access(chat, con):
    tid = make_teacher(con, TEACHER_TG)
    repo.set_teacher_active(con, OWNER, tid, False)
    assert "только у сотрудников" in last_text(run(chat.send(TEACHER_TG, "/start")))


def test_rate_limit_ignores_flood(chat, con):
    repo.set_setting(con, OWNER, "rate_limit_per_min", "10")
    answered = sum(1 for _ in range(15) if run(chat.send(STRANGER, "/start")))
    assert answered == 10


def test_teacher_sends_form_and_gets_fresh_keyboard(chat, con):
    import json
    import uuid
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, "10-А", teacher_id=tid)
    from bot import schedule
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, schedule.today())
    repo.set_setting(con, OWNER, "attendance_on", "1")
    data = json.dumps({"v": 1, "u": str(uuid.uuid4()), "t": "att", "g": gid,
                       "d": schedule.today().isoformat(), "m": [[sid, 1]]})
    chat.n += 1
    from aiogram.types import Update
    msg = chat._msg(TEACHER_TG, web_app_data={"data": data, "button_text": "✅ Посещаемость"})
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=chat.n, message=msg)))
    reply = chat.session.calls[start:][-1]
    assert reply.text.startswith("Сохранено: посещаемость 10-А") and "опозданий 1" in reply.text
    assert any(b.web_app for row in reply.reply_markup.keyboard for b in row)


def test_stranger_form_data_is_ignored(chat, con):
    from aiogram.types import Update
    make_group(con)
    msg = chat._msg(STRANGER, web_app_data={"data": '{"v":1}', "button_text": "x"})
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=99, message=msg)))
    assert "только у сотрудников" in chat.session.calls[start:][-1].text
    assert con.execute("SELECT count(*) FROM attendance").fetchone()[0] == 0


def test_cards_for_parents(chat, con):
    from bot import reports, schedule
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, "10-А", teacher_id=tid)
    today = schedule.today()
    a = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, today)
    repo.add_student(con, OWNER, "Мадина Юсупова", "uz", True, gid, today)
    c = repo.add_student(con, OWNER, "Жасур Ахмедов", "ru", False, gid, today)   # нет согласия
    week = reports.week_start(today)
    for sid in (a, c):
        reports.save_weekly(con, TEACHER_TG, gid, week, sid, {1: 3, 2: 2}, "")
    assert "Сначала выберите группу" in last_text(run(chat.send(TEACHER_TG, "📤 Карточки для родителей")))
    run(chat.press(TEACHER_TG, f"t:group:{gid}"))
    calls = run(chat.send(TEACHER_TG, "📤 Карточки для родителей"))
    photos = [x for x in calls if type(x).__name__ == "SendPhoto"]
    assert len(photos) == 1 and photos[0].caption.startswith("Азиз Каримов — неделя")
    final = last_text(calls)
    assert "карточек 1" in final
    assert "Мадина Юсупова — нет отчёта за неделю" in final
    assert "Жасур Ахмедов — нет отметки о согласии родителя" in final


def test_owner_backup_without_password(chat):
    calls = run(chat.send(OWNER, "/backup"))
    assert "не задан пароль бэкапа" in last_text(calls)


def test_owner_uploads_book_units_and_edits_phrases(chat, con):
    a1 = repo.stage_by_code(con, "en", "a1")["id"]
    run(chat.press(OWNER, f"a:topics_stage:{a1}:0"))
    calls = run(chat.send(OWNER, "1. Family\n2. My day\nFood and drinks"))
    assert "юнитов 3" in last_text(calls)
    assert [r["title"] for r in con.execute("SELECT title FROM topics ORDER BY unit_no")] == \
        ["Family", "My day", "Food and drinks"]
    run(chat.press(OWNER, "a:phrases:0:0"))
    assert "ровно один знак" in last_text(run(chat.send(OWNER, "Молодец без перевода")))
    run(chat.send(OWNER, "Молодец! | Barakalla!\nЧитай больше. | Koʻproq oʻqi."))
    from bot import reports
    assert [p["text_uz"] for p in reports.phrases(con)] == ["Barakalla!", "Koʻproq oʻqi."]


def test_owner_edits_question_options(chat, con):
    qid = con.execute("SELECT id FROM questions WHERE code = 'homework'").fetchone()[0]
    run(chat.press(OWNER, f"a:q_edit:{qid}:4"))
    assert "ровно 4 строки" in last_text(run(chat.send(OWNER, "bir\nikki")))
    run(chat.send(OWNER, "0 — qilinmagan\n1 — qisman\n2 — xatolar bilan\n3 — yaxshi"))
    q = con.execute("SELECT opt0_uz, opt3_uz FROM questions WHERE id = ?", (qid,)).fetchone()
    assert tuple(q) == ("qilinmagan", "yaxshi")


def test_teacher_hints_button_and_close(chat, con):
    import datetime as dt
    from bot import reports, schedule
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, "10-А", teacher_id=tid)
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, schedule.today())
    repo.set_setting(con, OWNER, "attendance_on", "1")
    for back in (2, 1):
        reports.save_attendance(con, 1, gid, schedule.today() - dt.timedelta(days=back), [(sid, "absent")])
    run(chat.press(TEACHER_TG, f"t:group:{gid}"))
    calls = run(chat.send(TEACHER_TG, "⚠️ Подсказки"))
    texts = [c.text for c in calls if getattr(c, "text", None)]
    assert "Подсказки по группе 10-А: 1" in texts[0] and "Свяжитесь с родителем" in texts[1]
    close_cb = next(b for b in buttons(calls).values())
    run(chat.press(TEACHER_TG, close_cb))
    assert "подсказок нет" in last_text(run(chat.send(TEACHER_TG, "⚠️ Подсказки")))


def test_forwarded_channel_post_shows_channel_id(chat):
    from aiogram.types import Update
    msg = chat._msg(OWNER, text="пост", forward_origin={
        "type": "channel", "date": 1795000000, "message_id": 5,
        "chat": {"id": -1001234567890, "type": "channel", "title": "Бэкапы"}})
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=500, message=msg)))
    assert "Канал «Бэкапы» выбран для бэкапов" in chat.session.calls[start:][-1].text


def _membership(chat, chat_obj, status, rights=None):
    from aiogram.types import Update
    new = {"status": status, "user": {"id": 42, "is_bot": True, "first_name": "Bot"}}
    if status == "administrator":
        new.update({"can_be_edited": False, "is_anonymous": False, "can_manage_chat": True,
                    "can_delete_messages": True, "can_manage_video_chats": False, "can_restrict_members": False,
                    "can_promote_members": False, "can_change_info": False, "can_invite_users": True,
                    "can_post_stories": False, "can_edit_stories": False, "can_delete_stories": False,
                    "can_send_welcome_messages": False,
                    **(rights or {})})
    upd = {"chat": chat_obj, "from": {"id": OWNER, "is_bot": False, "first_name": "Owner"}, "date": 1795000000,
           "old_chat_member": {"status": "left", "user": {"id": 42, "is_bot": True, "first_name": "Bot"}},
           "new_chat_member": new}
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=900, my_chat_member=upd)))
    return chat.session.calls[start:]


def test_bot_added_to_channel_tells_owner_the_id(chat):
    calls = _membership(chat, {"id": -1009876543210, "type": "channel", "title": "Бэкапы"}, "administrator",
                        {"can_post_messages": True})
    msg = [c for c in calls if type(c).__name__ == "SendMessage"][-1]
    assert msg.chat_id == OWNER and "записан в config.ini" in msg.text
    assert "нет права публиковать" not in msg.text
    from bot import config as cfg
    assert "backup_channel_id = -1009876543210" in (cfg.root_dir() / "config.ini").read_text(encoding="utf-8")
    calls = _membership(chat, {"id": -1009876543210, "type": "channel", "title": "Бэкапы"}, "administrator",
                        {"can_post_messages": False})
    last = [c for c in calls if type(c).__name__ == "SendMessage"][-1].text
    assert "уже выбран" in last and "нет права публиковать" in last


def test_bot_added_to_group_leaves_and_explains(chat):
    calls = _membership(chat, {"id": -100555, "type": "supergroup", "title": "Бэкапы"}, "member")
    names = [type(c).__name__ for c in calls]
    assert "LeaveChat" in names
    assert "нужен закрытый КАНАЛ" in [c for c in calls if type(c).__name__ == "SendMessage"][-1].text


def test_forward_from_group_is_explained(chat):
    from aiogram.types import Update
    msg = chat._msg(OWNER, text="пост", forward_origin={
        "type": "chat", "date": 1795000000, "sender_chat": {"id": -100555, "type": "supergroup", "title": "Г"}})
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=901, message=msg)))
    assert "нужен закрытый КАНАЛ" in chat.session.calls[start:][-1].text


def test_owner_status_command(chat, monkeypatch):
    from bot import sitecheck

    async def fake_check(url):
        return None
    monkeypatch.setattr(sitecheck, "check", fake_check)
    text = last_text(run(chat.send(OWNER, "/status")))
    assert "Версия бота" in text and "Канал бэкапов: не выбран" in text and "Пароль бэкапа: ⚠️ не задан" in text


def test_owner_log_command(chat, monkeypatch):
    from bot import sitecheck

    async def fake_check(url):
        return None
    monkeypatch.setattr(sitecheck, "check", fake_check)
    from bot import config as cfg
    logs = cfg.data_dir() / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / "bot.log").write_text("строка 1\nИзменение участия бота: чат -100 (channel)\n", encoding="utf-8")
    assert "Изменение участия бота" in last_text(run(chat.send(OWNER, "/log")))
    assert "Последний удачный бэкап: ещё не было" in last_text(run(chat.send(OWNER, "/status")))


def test_teacher_moves_group_and_student_with_back_buttons(chat, con):
    from bot import schedule
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, "Kids-1", teacher_id=tid, stage="roundup3")
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, schedule.today())
    stranger_group = make_group(con, "Чужая", teacher_id=make_teacher(con, 600555, "Другой"))
    stranger = repo.add_student(con, OWNER, "Чужой Ученик", "ru", True, stranger_group, schedule.today())
    run(chat.press(TEACHER_TG, f"t:group:{gid}"))
    calls = run(chat.send(TEACHER_TG, "🗺 Станции"))
    assert "Сейчас группа на станции: Roundup 3" in last_text(calls)
    assert "👥 Вся группа → другая станция" in buttons(calls)
    a1 = repo.stage_by_code(con, "en", "a1")["id"]
    calls = run(chat.press(TEACHER_TG, "ts:group:0:0"))
    assert "⬅️ Назад" in buttons(calls)
    calls = run(chat.press(TEACHER_TG, f"ts:confirm:0:{a1}"))
    assert "Перевести группу Kids-1 со станции Roundup 3 на Курс A1" in last_text(calls)
    assert set(buttons(calls)) == {"✅ Да, перевести", "⬅️ Назад"}
    calls = run(chat.press(TEACHER_TG, f"ts:apply:0:{a1}"))
    assert any("теперь на станции Курс A1" in (getattr(c, "text", "") or "") for c in calls)
    assert any(getattr(c, "chat_id", None) == OWNER for c in calls)            # владелец узнал
    assert repo.current_stage(con, sid, "en")["code"] == "a1"
    # чужого ученика перевести нельзя, даже подделав кнопку
    calls = run(chat.press(TEACHER_TG, f"ts:apply:{stranger}:{a1}"))
    assert any(type(c).__name__ == "AnswerCallbackQuery" and c.show_alert for c in calls)
    assert con.execute("SELECT count(*) FROM student_stage WHERE student_id = ?", (stranger,)).fetchone()[0] == 1
    # один ученик назад
    r3 = repo.stage_by_code(con, "en", "roundup3")["id"]
    run(chat.press(TEACHER_TG, f"ts:apply:{sid}:{r3}"))
    assert repo.current_stage(con, sid, "en")["code"] == "roundup3"


def test_group_wizard_back_buttons(chat, con):
    tid = make_teacher(con, TEACHER_TG)
    run(chat.press(OWNER, "a:g_add:0:0"))
    calls = run(chat.send(OWNER, "12-В"))
    assert "Шаг 2 из 7" in last_text(calls) and "⬅️ Назад" in buttons(calls)
    run(chat.press(OWNER, "a:g_add_subj:0:4"))                       # Математика (без карты)
    calls = run(chat.press(OWNER, "a:g_add_back:0:2"))               # назад к предмету
    assert "Шаг 2 из 7" in last_text(calls)
    run(chat.press(OWNER, "a:g_add_subj:0:0"))                       # Английский
    calls = run(chat.press(OWNER, f"a:g_add_teacher:0:{tid}"))
    assert "Шаг 4 из 7" in last_text(calls)
    calls = run(chat.press(OWNER, "a:g_add_back:0:3"))
    assert "Шаг 3 из 7" in last_text(calls)
    run(chat.press(OWNER, f"a:g_add_teacher:0:{tid}"))
    run(chat.press(OWNER, f"a:g_add_stage:0:{repo.stage_by_code(con, 'en', 'a1')['id']}"))
    run(chat.send(OWNER, "01.09.2026"))
    run(chat.press(OWNER, "a:g_add_day:0:2"))
    run(chat.press(OWNER, "a:g_add_day:0:0"))
    calls = run(chat.press(OWNER, "a:g_add_back:0:6"))               # назад к дням — выбор сохранён
    assert "✅ Вт" in buttons(calls)
    run(chat.press(OWNER, "a:g_add_day:0:0"))
    run(chat.send(OWNER, "16:00"))
    run(chat.press(OWNER, "a:g_add_ok:0:0"))
    assert repo.group_by_name(con, "12-В")["weekdays"] == "2"


def test_navigation_resets_unfinished_input(chat, con):
    run(chat.press(OWNER, "a:t_add:0:0"))
    calls = run(chat.press(OWNER, "a:groups:0:0"))                  # ушли на другой экран
    assert "Группы" in last_text(calls)
    run(chat.send(OWNER, "123456789"))                               # это уже не ID учителя
    assert repo.teacher_by_tg(con, 123456789) is None


def test_every_owner_prompt_has_back(chat, con):
    gid = make_group(con)
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, __import__("datetime").date(2026, 11, 2))
    qid = con.execute("SELECT id FROM questions LIMIT 1").fetchone()[0]
    a1 = repo.stage_by_code(con, "en", "a1")["id"]
    for data in ("a:t_add:0:0", f"a:g_edit:{gid}:1", "a:s_find:0:0", f"a:s_rename:{sid}:{gid}", "a:set:0:0",
                 f"a:score:{a1}:0", f"a:topics_stage:{a1}:0", f"a:q_edit:{qid}:1", "a:phrases:0:0",
                 f"a:s_add:{gid}:0", "a:g_add:0:0"):
        calls = run(chat.press(OWNER, data))
        assert "⬅️ Назад" in buttons(calls), data


def _form(chat, user, data):
    import json
    import uuid
    from aiogram.types import Update
    data = {"v": 1, "u": str(uuid.uuid4()), **data}
    chat.n += 1
    msg = chat._msg(user, web_app_data={"data": json.dumps(data, ensure_ascii=False), "button_text": "📱"})
    start = len(chat.session.calls)
    run(chat.dp.feed_update(chat.bot, Update(update_id=chat.n + 1000, message=msg)))
    return chat.session.calls[start:]


def test_app_actions_hints_move_cards(chat, con):
    import datetime as dt
    from bot import hints as hints_mod, reports, schedule
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, "Kids-1", teacher_id=tid, stage="roundup3")
    today = schedule.today()
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, today)
    repo.set_setting(con, OWNER, "attendance_on", "1")
    for back in (2, 1):
        reports.save_attendance(con, 1, gid, today - dt.timedelta(days=back), [(sid, "absent")])
    hints_mod.evaluate_group(con, gid, today)
    hint_id = hints_mod.open_hints(con, gid)[0]["id"]
    # закрыть подсказку из приложения
    calls = _form(chat, TEACHER_TG, {"t": "hints", "g": gid, "close": [hint_id]})
    assert "Закрыто подсказок: 1" in last_text(calls)
    # перевести группу сразу в A1 — владелец получает сообщение
    a1 = repo.stage_by_code(con, "en", "a1")["id"]
    calls = _form(chat, TEACHER_TG, {"t": "move", "g": gid, "sid": 0, "s": a1})
    assert any("теперь на станции Курс A1" in (getattr(c, "text", "") or "") for c in calls)
    assert any(getattr(c, "chat_id", None) == OWNER and "перевёл группу" in c.text for c in calls
               if type(c).__name__ == "SendMessage")
    assert repo.current_stage(con, sid, "en")["code"] == "a1"
    # чужая станция (другого предмета) или чужой ученик — отказ
    math_stage = 999
    assert "Форма не сохранена" in last_text(_form(chat, TEACHER_TG, {"t": "move", "g": gid, "sid": sid, "s": math_stage}))
    # карточки из приложения
    reports.save_weekly(con, TEACHER_TG, gid, reports.week_start(today), sid, {1: 3}, "")
    calls = _form(chat, TEACHER_TG, {"t": "cards", "g": gid})
    assert len([c for c in calls if type(c).__name__ == "SendPhoto"]) == 1


def test_owner_panel_keyboard_and_commands(chat, con):
    import json
    from bot import reports, schedule
    from bot.payload import decode_param
    tid = make_teacher(con, TEACHER_TG, "Дилноза Ахмедова")
    gid = make_group(con, "10-А", teacher_id=tid)
    today = schedule.today()
    a = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, today)
    repo.add_student(con, OWNER, "Мадина Юсупова", "uz", True, gid, today)
    reports.save_weekly(con, TEACHER_TG, gid, reports.week_start(today), a, {1: 3, 2: 2}, "", True)
    # /start владельца: кнопка панели под полем ввода и меню
    calls = run(chat.send(OWNER, "/start"))
    kb = next(c.reply_markup for c in calls if getattr(c, "reply_markup", None) is not None
              and hasattr(c.reply_markup, "keyboard"))
    panel_btn = next(b for row in kb.keyboard for b in row if b.web_app)
    data = decode_param(panel_btn.web_app.url.split("#d=")[1])
    dump = json.dumps(data, ensure_ascii=False)
    assert data["f"] == "owner" and data["g"][0][6:8] == [2, 1] and data["g"][0][14] == 1
    assert "Каримов" not in dump and "Ахмедова" not in dump and data["t"][0][1] == "Дилноза А."
    assert "Меню владельца" not in str(calls)
    assert "Запасное меню" in last_text(run(chat.send(OWNER, "☰ Меню владельца")))   # старая кнопка в чате
    # команда «напомнить»: учитель получает список, повтор той же команды не выполняется
    payload = {"t": "o_remind", "u": "11111111-1111-4111-8111-111111111111"}
    calls = _form(chat, OWNER, payload)
    assert any(getattr(c, "chat_id", None) == TEACHER_TG and "Мадина Ю." in c.text for c in calls
               if type(c).__name__ == "SendMessage")
    assert "Напоминание отправлено учителям: 1" in last_text(calls)
    assert "уже выполнена" in last_text(_form(chat, OWNER, payload))
    assert "Сводка за неделю" in last_text(_form(chat, OWNER, {"t": "o_summary"}))
    # учитель не может прислать команду панели
    assert "Форма не сохранена" in last_text(_form(chat, TEACHER_TG, {"t": "o_remind", "g": gid}))


def test_owner_who_teaches_gets_both(chat, con):
    from bot import schedule
    tid = repo.save_teacher(con, OWNER, OWNER, "Владелец Учит", "ru")[0]
    gid = make_group(con, "11-Б", teacher_id=tid)
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, schedule.today())
    calls = run(chat.send(OWNER, "🔄 Обновить"))
    kb = calls[-1].reply_markup
    texts = [b.text for row in kb.keyboard for b in row]
    assert "Зайти в мини-приложение" in texts and any(x.startswith("📱 11-Б") for x in texts)
    # форма учителя от владельца-учителя обрабатывается как форма учителя
    calls = _form(chat, OWNER, {"t": "tp", "g": gid, "text": "Present Simple"})
    assert "Сохранено: тема 11-Б" in last_text(calls)
    assert any(b.text == "Зайти в мини-приложение" for row in calls[-1].reply_markup.keyboard for b in row)
    assert sid


def test_attendance_toggle_in_settings(chat, con):
    from bot.handlers.admin import SETTINGS
    idx = list(SETTINGS).index("attendance_on")
    calls = run(chat.press(OWNER, f"a:set:0:{idx}"))
    assert repo.attendance_on(con) and any("включена" in (getattr(c, "text", "") or "") for c in calls)
    run(chat.press(OWNER, f"a:set:0:{idx}"))
    assert not repo.attendance_on(con)


def test_owner_question_toggles_and_station_texts(chat, con):
    q = con.execute("SELECT id FROM questions WHERE code = 'reading'").fetchone()["id"]
    run(chat.press(OWNER, f"a:q_optional:{q}:0"))
    assert con.execute("SELECT optional FROM questions WHERE id = ?", (q,)).fetchone()[0] == 0
    run(chat.press(OWNER, f"a:q_active:{q}:0"))
    assert con.execute("SELECT active FROM questions WHERE id = ?", (q,)).fetchone()[0] == 0
    st = repo.stage_by_code(con, "math", "g3")["id"]
    run(chat.press(OWNER, f"a:station_txt:{st}:0"))
    assert "две части" in last_text(run(chat.send(OWNER, "без разделителя")))
    run(chat.send(OWNER, "Таблица умножения | Karra jadvali"))
    assert repo.stage(con, st)["about_ru"] == "Таблица умножения"


def test_excel_export_for_teacher_and_owner(chat, con):
    import io
    from openpyxl import load_workbook
    from bot import reports, schedule
    tid = make_teacher(con, TEACHER_TG)
    gid = make_group(con, "10-А", teacher_id=tid)
    other = make_group(con, "11-Б", teacher_id=make_teacher(con, 600002, "Другой Учитель"))
    today = schedule.today()
    a = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, today)
    repo.add_student(con, OWNER, "Чужой Ученик", "ru", True, other, today)
    goal = reports.goals_for(con, "en")[0]["id"]
    reports.save_weekly(con, TEACHER_TG, gid, reports.week_start(today), a, {1: 3, 2: 1}, "Молодец", True, goal)
    calls = _form(chat, TEACHER_TG, {"t": "export", "g": gid})
    doc = next(c for c in calls if type(c).__name__ == "SendDocument")
    wb = load_workbook(io.BytesIO(doc.document.data))
    assert wb.sheetnames[0] == "Сводка" and len(wb.sheetnames) == 4 and wb.sheetnames[-1] == "Навыки и темы"
    rows = list(wb.worksheets[1].iter_rows(values_only=True))
    assert rows[1][:2] == ("10-А", "Азиз Каримов") and "3 · сделано хорошо" in rows[1]
    assert "Делать домашнее задание вовремя" in rows[1] and "Чужой Ученик" not in str(rows)
    # чужая группа — отказ
    assert "не назначена" in last_text(_form(chat, TEACHER_TG, {"t": "export", "g": other}))
    # владелец: весь центр
    calls = _form(chat, OWNER, {"t": "o_export"})
    doc = next(c for c in calls if type(c).__name__ == "SendDocument")
    summary = list(load_workbook(io.BytesIO(doc.document.data)).worksheets[0].iter_rows(values_only=True))
    assert {r[1] for r in summary[1:]} == {"10-А", "11-Б"}


def _reply_buttons(calls):
    for c in reversed(calls):
        markup = getattr(c, "reply_markup", None)
        if markup is not None and hasattr(markup, "keyboard"):
            return [b.text for row in markup.keyboard for b in row]
    return []


def test_owner_makes_support_teacher_who_works_in_any_group(chat, con):
    own = make_teacher(con, TEACHER_TG, "Дилноза Ахмедова")
    gid = make_group(con, "10-А", teacher_id=own)
    sup = make_teacher(con, 600005, "Саида Каримова")
    # обычный учитель без групп кнопки «Все группы» не видит
    calls = run(chat.send(600005, "/start"))
    assert "не закреплено ни одной группы" in last_text(calls) and "🛟 Все группы" not in _reply_buttons(calls)
    alerts = [c.text for c in run(chat.press(600005, f"t:sgroup:{gid}")) if type(c).__name__ == "AnswerCallbackQuery"]
    assert alerts == ["Эта группа вам не назначена."]
    assert repo.teacher(con, sup)["current_group_id"] is None
    # владелец меняет роль
    calls = run(chat.press(OWNER, f"a:teacher:{sup}:0"))
    assert "🛟 Сделать саппорт-учителем" in buttons(calls)
    calls = run(chat.press(OWNER, f"a:t_role:{sup}:0"))
    assert "саппорт-учитель" in last_text(calls) and "👩‍🏫 Сделать обычным учителем" in buttons(calls)
    # саппорт видит все группы и выбирает чужую
    calls = run(chat.send(600005, "/start"))
    assert "🛟 Все группы" in _reply_buttons(calls) and "10-А · Английский" in buttons(calls)
    calls = run(chat.press(600005, f"t:sgroup:{gid}"))
    assert "учитель: Дилноза Ахмедова" in last_text(calls)
    assert "📱 10-А · Английский" in _reply_buttons(calls)
    # и сохраняет оценку в этой группе
    sid = repo.add_student(con, OWNER, "Азиз Каримов", "ru", True, gid, __import__("datetime").date(2026, 11, 2))
    from bot import profiles
    cids = [c["id"] for c in profiles.criteria_for(con, "en")]
    calls = _form(chat, 600005, {"t": "pf", "g": gid, "c": cids, "r": [[sid, [8] * 6, ["Food"], [], []]]})
    assert "Сохранено: навыки и темы 10-А" in last_text(calls)
    # роль снята — чужая группа снова недоступна
    run(chat.press(OWNER, f"a:t_role:{sup}:0"))
    calls = _form(chat, 600005, {"t": "pf", "g": gid, "c": cids, "r": [[sid, [5] * 6, [], [], []]]})
    assert "не назначена" in last_text(calls)
    assert "🛟 Все группы" not in _reply_buttons(run(chat.send(600005, "/start")))


def test_bot_description_set_only_when_empty():
    from types import SimpleNamespace
    from bot import main as main_mod
    from bot.texts import BOT_DESCRIPTION, BOT_SHORT_DESCRIPTION

    class FakeBot:
        def __init__(self, current):
            self.current, self.set = current, []

        async def get_my_description(self, language_code=None):
            return SimpleNamespace(description=self.current)

        async def get_my_short_description(self, language_code=None):
            return SimpleNamespace(short_description=self.current)

        async def set_my_description(self, description, language_code=None):
            self.set.append(("d", language_code))

        async def set_my_short_description(self, short_description, language_code=None):
            self.set.append(("s", language_code))

    empty = FakeBot("")
    run(main_mod.set_description(empty))
    assert empty.set == [("d", None), ("s", None), ("d", "uz"), ("s", "uz")]
    own = FakeBot("Описание владельца")
    run(main_mod.set_description(own))
    assert own.set == []          # своё описание владельца не перезаписывается
    from bot.texts import OLD_DESCRIPTIONS
    stale = FakeBot(next(iter(OLD_DESCRIPTIONS)))
    run(main_mod.set_description(stale))
    assert len(stale.set) == 4    # текст прошлой версии заменяется
    assert all(len(x) <= 512 for x in BOT_DESCRIPTION.values())
    assert all(len(x) <= 120 for x in BOT_SHORT_DESCRIPTION.values())
