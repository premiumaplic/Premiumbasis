"""Приложение без закрытия (версия 3.1): подпись Telegram, экраны по ролям, действия через API.
Все данные выдуманные. Сервер поднимается в памяти (aiohttp TestServer), Telegram — заглушка."""

import asyncio
import base64
import datetime as dt
import json
import time
import uuid

from aiogram import Bot
from aiohttp.test_utils import TestClient, TestServer

from bot import homework, reports, repo, webapi
from bot import config as cfg
from tests.conftest import ACTOR, OWNER, FakeSession, make_group, make_teacher

TOKEN = "123456:" + "A" * 35
ORIGIN = "https://example.github.io"
TEACHER_TG, KID_TG, MANAGER_TG, STRANGER = 600001, 800001, 700001, 999001
TODAY = dt.date.today()


def conf():
    c = cfg.Config(token=TOKEN, owner_id=OWNER, backup_channel_id=None, forms_url=ORIGIN + "/Repo/")
    return c


def init(user_id: int, auth_date: int | None = None, token: str = TOKEN) -> str:
    return webapi.sign_init_data({"id": user_id, "first_name": "X"}, token, auth_date)


def run(con, scenario):
    """Запускает сервер API и сценарий: scenario(call) — call(метод, путь, кто, тело) -> (статус, json, заголовки)."""
    session = FakeSession()
    bot = Bot(TOKEN, session=session)

    async def main():
        app = webapi.build_app(con, conf(), bot)
        async with TestClient(TestServer(app)) as client:
            async def call(method, path, user=None, body=None, origin=ORIGIN, raw_init=None):
                headers = {"Origin": origin}
                if user is not None or raw_init is not None:
                    headers["X-Init-Data"] = raw_init if raw_init is not None else init(user)
                data = json.dumps(body, ensure_ascii=False) if body is not None else None
                resp = await client.request(method, path, headers=headers, data=data)
                try:
                    payload = await resp.json()
                except Exception:  # noqa: BLE001
                    payload = None
                return resp.status, payload, resp.headers
            await scenario(call)
            await asyncio.sleep(0.05)     # фоновые сообщения в чат
    asyncio.run(main())
    return session


def setup(con):
    repo.set_setting(con, ACTOR, "bot_username", "school_test_bot", quiet=True)
    tid = make_teacher(con, TEACHER_TG, "Дилноза Каримова")
    g = make_group(con, "10-А", teacher_id=tid, stage="a2")
    other = make_group(con, "11-Б", teacher_id=None, stage="b1")
    sids = [repo.add_student(con, ACTOR, n, "ru", True, g, TODAY) for n in ("Мадина Юсупова", "Азиз Каримов")]
    code = repo.make_invite(con, ACTOR, sids[0])
    repo.link_student(con, code, KID_TG)
    return tid, g, other, sids


def body(t, **extra):
    return {"v": 1, "u": str(uuid.uuid4()), "t": t, **extra}


# ================================================================ подпись

def test_init_data_signature_rules():
    good = init(42)
    assert webapi.check_init_data(good, TOKEN)["id"] == 42
    assert webapi.check_init_data(good, "999:" + "B" * 35) is None                # чужой токен
    assert webapi.check_init_data(good.replace("42", "43"), TOKEN) is None          # подмена пользователя
    assert webapi.check_init_data(init(42, int(time.time()) - 2 * 86400), TOKEN) is None   # устарела
    assert webapi.check_init_data("", TOKEN) is None and webapi.check_init_data("a=b", TOKEN) is None
    assert webapi.check_init_data(good + "&hash=1", TOKEN) is None                  # повтор поля


# ================================================================ кто и что видит

def test_roles_and_views(con):
    tid, g, other, sids = setup(con)
    repo.set_manager(con, OWNER, MANAGER_TG, "Сабина")

    async def scenario(call):
        st, me, _ = await call("GET", "/api/me", OWNER)
        assert st == 200 and me["roles"] == ["admin"] and me["owner"]
        st, me, _ = await call("GET", "/api/me", MANAGER_TG)
        assert me["roles"] == ["admin"] and me["manager"] and not me["owner"] and me["name"] == "Сабина"
        st, me, _ = await call("GET", "/api/me", TEACHER_TG)
        assert me["roles"] == ["teacher"] and me["name"] == "Дилноза Каримова"
        st, me, _ = await call("GET", "/api/me", KID_TG)
        assert me["roles"] == ["student"] and me["lang"] == "ru"
        st, me, _ = await call("GET", "/api/me", STRANGER)
        assert me["ok"] is False and str(STRANGER) in me["text"]
        st, data, _ = await call("GET", "/api/me")                     # без подписи
        assert st == 401
        # учитель: свои группы и журнал своей группы; чужая группа — отказ
        st, data, _ = await call("GET", "/api/view/groups", TEACHER_TG)
        assert [x[1] for x in data["g"]] == ["10-А"] and data["g"][0][4] == 2
        st, data, _ = await call("GET", f"/api/view/hub?g={g}", TEACHER_TG)
        assert st == 200 and data["f"] == "hub" and len(data["st"]) == 2
        st, data, _ = await call("GET", f"/api/view/hub?g={other}", TEACHER_TG)
        assert st == 403
        st, data, _ = await call("GET", "/api/view/panel", TEACHER_TG)
        assert st == 403
        # руководитель: панель, ученики центра, настройки
        st, data, _ = await call("GET", "/api/view/panel", MANAGER_TG)
        assert st == 200 and data["f"] == "owner"
        st, data, _ = await call("GET", "/api/view/students", OWNER)
        assert data["f"] == "ostu" and data["total"] == 2 and data["s"][0][1] == "Азиз Каримов"
        st, data, _ = await call("GET", "/api/view/admin", MANAGER_TG)
        assert data["owner"] == 0 and any(x[2] == "Дилноза Каримова" for x in data["t"])
        assert any(k == "center_name" for k, *_ in data["set"])
        # ученик: свой кабинет
        st, data, _ = await call("GET", "/api/view/student", KID_TG)
        assert data["f"] == "stu" and data["me"][1] == "Мадина"
        st, data, _ = await call("GET", "/api/view/student", TEACHER_TG)
        assert st == 403
        st, data, _ = await call("GET", "/api/view/hub?g=abc", TEACHER_TG)
        assert st == 400
    run(con, scenario)


def test_cors_only_for_the_site(con):
    async def scenario(call):
        st, _, headers = await call("GET", "/api/ping")
        assert st == 200 and headers.get("Access-Control-Allow-Origin") == ORIGIN
        st, _, headers = await call("GET", "/api/ping", origin="https://evil.example")
        assert "Access-Control-Allow-Origin" not in headers
        st, _, headers = await call("OPTIONS", "/api/send")
        assert st in (200, 204) and "X-Init-Data" in headers.get("Access-Control-Allow-Headers", "")
    run(con, scenario)


# ================================================================ действия без закрытия

def test_teacher_actions_through_api(con):
    from bot import reports
    tid, g, other, sids = setup(con)
    grp = repo.group(con, g)
    qs = [q["id"] for q in reports.questions_for_group(con, grp)]

    async def scenario(call):
        week = reports.week_start(TODAY).isoformat()
        st, out, _ = await call("POST", "/api/send", TEACHER_TG,
                                body("wk", g=g, w=week, q=qs, r=[[sids[0], "3212" + "2", "Молодец"]]))
        assert st == 200 and out["ok"] and "Сохранено: недельный отчёт 10-А" in out["text"]
        st, out, _ = await call("POST", "/api/send", TEACHER_TG, body("hw", g=g, op="add", x="Unit 6, упр. 2"))
        assert out["ok"] and "домашнее задание" in out["text"]
        st, out, _ = await call("POST", "/api/send", TEACHER_TG,
                                body("sm", g=g, op="add", n="Лола Новикова", l="uz", c=1, inv=1))
        assert out["ok"] and out["invites"][0][0] == "Лола Новикова" and "start=s_" in out["invites"][0][1]
        # чужая группа и испорченные данные — понятный отказ, без падения
        st, out, _ = await call("POST", "/api/send", TEACHER_TG, body("hw", g=other, op="add", x="x"))
        assert out["ok"] is False and "не назначена" in out["text"]
        st, out, _ = await call("POST", "/api/send", TEACHER_TG, "not json")
        assert out["ok"] is False
        st, out, _ = await call("POST", "/api/send", KID_TG, body("hw", g=g, op="add", x="x"))
        assert st == 403
    session = run(con, scenario)
    assert homework.active_count(con, g) == 1
    # ученик-подписчик получил сообщение о задании, учитель — приглашение в чат
    texts = session.texts()
    assert any("Новое домашнее задание" in x for x in texts) and any("Приглашение в кабинет" in x for x in texts)


def test_student_and_owner_actions_through_api(con):
    tid, g, other, sids = setup(con)
    hw = homework.add(con, TEACHER_TG, g, "Слова", None, None)

    async def scenario(call):
        st, out, _ = await call("POST", "/api/send", KID_TG, body("stu", r=[["en/a2/1", 8, 8]], h=[[hw, 1]]))
        assert out["ok"] and "+21" in out["text"]
        st, out, _ = await call("POST", "/api/send", OWNER,
                                body("os", ops=[["edit", sids[1], "Азиз Каримов-Младший", "uz", 1],
                                                ["add", "Новый Ученик", "ru", 1, g]]))
        assert out["ok"] and "Сохранено изменений: 2" in out["text"]
        st, out, _ = await call("POST", "/api/send", TEACHER_TG, body("os", ops=[["archive", sids[0]]]))
        assert st == 403
    run(con, scenario)
    assert homework.done_ids(con, hw) == {sids[0]}
    assert repo.student(con, sids[1])["full_name"] == "Азиз Каримов-Младший"


def test_group_screen_and_archive_restore(con):
    """Экран группы у руководителя: учитель, ученики и как у них дела; архив групп и возврат."""
    tid, g, other, sids = setup(con)
    week = reports.week_start(TODAY)
    con.execute("INSERT INTO weekly_reports (student_id, group_id, week_start, created_by) VALUES (?, ?, ?, ?)",
                (sids[0], g, week.isoformat(), TEACHER_TG))

    async def scenario(call):
        st, out, _ = await call("GET", f"/api/view/group?g={g}", TEACHER_TG)
        assert st == 403                                          # учителю — нет, только руководителю
        st, out, _ = await call("GET", f"/api/view/group?g={g}", OWNER)
        assert st == 200 and out["name"] == "10-А" and out["tn"] == "Дилноза Каримова" and out["n"] == 2
        assert out["done"] == 1
        rows = {r[1]: r for r in out["st"]}
        assert rows["Мадина Юсупова"][2] == 1 and rows["Мадина Юсупова"][4] == 1      # кабинет, отчёт недели
        assert rows["Азиз Каримов"][4] == 0 and len(rows["Азиз Каримов"][5]) == 8
        # убрать и добавить ученика прямо из экрана группы
        st, out, _ = await call("POST", "/api/send", OWNER, body("os", ops=[["unenroll", sids[1], g]]))
        assert out["ok"]
        st, out, _ = await call("POST", "/api/send", OWNER, body("os", ops=[["add", "Лола Турсунова", "uz", 1, g]]))
        assert out["ok"]
        st, out, _ = await call("GET", f"/api/view/group?g={g}", OWNER)
        assert sorted(r[1] for r in out["st"]) == ["Лола Турсунова", "Мадина Юсупова"]
        # в архив и обратно
        st, out, _ = await call("POST", "/api/send", OWNER, body("adm", op="group_archive", id=other))
        assert out["ok"]
        st, out, _ = await call("GET", "/api/view/admin", OWNER)
        assert [x[1] for x in out["ga"]] == ["11-Б"]
        st, out, _ = await call("GET", f"/api/view/group?g={other}", OWNER)
        assert st != 200
        st, out, _ = await call("POST", "/api/send", OWNER, body("adm", op="group_restore", id=other))
        assert out["ok"] and "снова работает" in out["text"]
        assert repo.group(con, other)["active"] == 1
        st, out, _ = await call("POST", "/api/send", OWNER, body("adm", op="group_restore", id=other))
        assert not out["ok"]                                       # уже работает
    run(con, scenario)


def test_admin_settings_in_app(con):
    tid, g, other, sids = setup(con)
    repo.set_manager(con, OWNER, MANAGER_TG, "Сабина")
    a1 = repo.stage_by_code(con, "en", "a1")["id"]
    q = con.execute("SELECT id FROM questions WHERE code = 'speaking'").fetchone()[0]

    async def scenario(call):
        async def adm(user, **extra):
            st, out, _ = await call("POST", "/api/send", user, body("adm", **extra))
            return out
        out = await adm(MANAGER_TG, op="teacher_add", tg=600777, name="Бахтиёр Рахимов", lang="uz", role="support")
        assert out["ok"] and "добавлен" in out["text"]
        new_t = repo.teacher_by_tg(con, 600777)
        assert new_t["role"] == "support" and new_t["lang"] == "uz"
        assert (await adm(MANAGER_TG, op="teacher_add", tg="abc", name="X Y", lang="ru"))["ok"] is False
        # раздел «Люди»: смена роли — понятный ответ, только то, что изменилось
        out = await adm(OWNER, op="teacher_edit", id=new_t["id"], name="Бахтиёр Рахимов", lang="uz", role="teacher", active=1)
        assert out["ok"] and out["text"] == "Бахтиёр Рахимов — роль: учитель своих групп.", out
        assert repo.teacher(con, new_t["id"])["role"] == "teacher"
        out = await adm(OWNER, op="teacher_edit", id=new_t["id"], name="Бахтиёр Рахимов", lang="uz", role="teacher", active=1)
        assert out["text"] == "Бахтиёр Рахимов: ничего не изменилось."
        out = await adm(OWNER, op="teacher_edit", id=new_t["id"], role="support", active=0)
        assert "саппорт-учитель" in out["text"] and "доступ к боту закрыт" in out["text"]
        assert not repo.teacher(con, new_t["id"])["active"]
        assert (await adm(OWNER, op="teacher_edit", id=new_t["id"], active=1))["ok"]
        out = await adm(OWNER, op="group_add", name="12-В", subject="en", teacher_id=new_t["id"], stage_id=a1,
                        start_date="01.12.2026", weekdays="Вт, Чт", lesson_time="17:30")
        assert out["ok"], out
        gid = repo.group_by_name(con, "12-В")["id"]
        assert repo.group(con, gid)["weekdays"] == "2,4" and repo.group(con, gid)["lesson_time"] == "17:30"
        out = await adm(OWNER, op="group_edit", id=gid, lesson_time="18:00", name="12-Г")
        assert out["ok"] and repo.group(con, gid)["name"] == "12-Г"
        assert (await adm(OWNER, op="group_add", name="12-Г", subject="en", stage_id=a1, start_date="01.12.2026",
                          weekdays="1", lesson_time="10:00"))["ok"] is False          # имя занято
        assert (await adm(OWNER, op="setting", key="center_name", value="Premium Basis"))["ok"]
        assert repo.get_setting(con, "center_name") == "Premium Basis"
        assert (await adm(OWNER, op="setting", key="reminder_time", value="23:00"))["ok"] is False
        assert (await adm(OWNER, op="setting", key="attendance_on", value="1"))["ok"] and repo.attendance_on(con)
        assert (await adm(OWNER, op="scores", id=a1, **{"pass": 60, "max": 100}))["ok"]
        assert repo.stage(con, a1)["pass_score"] == 60
        assert (await adm(OWNER, op="question", id=q, text_ru="Говорение на уроке", active=1))["ok"]
        assert (await adm(OWNER, op="phrase_add", text_ru="Отличная работа!", text_uz="Ajoyib ish!"))["ok"]
        assert (await adm(OWNER, op="goal_add", text_ru="Читать вслух 10 минут", text_uz="10 daqiqa ovoz chiqarib oʻqish",
                          subjects="en"))["ok"]
        # менеджер не может назначать менеджера, владелец — может
        assert (await adm(MANAGER_TG, op="manager", tg=700002, name="Другой"))["ok"] is False
        assert (await adm(OWNER, op="manager", tg=0))["ok"] and repo.manager_id(con) is None
        out = await adm(OWNER, op="group_archive", id=gid)
        assert out["ok"] and not repo.group(con, gid)["active"]
        assert (await adm(OWNER, op="excel_template"))["ok"]
        # учитель настройки не меняет
        st, out, _ = await call("POST", "/api/send", TEACHER_TG, body("adm", op="setting", key="center_name", value="X"))
        assert st == 403
    session = run(con, scenario)
    assert any(type(c).__name__ == "SendDocument" for c in session.calls)


def test_excel_upload_from_app(con):
    from bot import excel
    setup(con)
    template = excel.build_template(con)

    async def scenario(call):
        st, out, _ = await call("POST", "/api/excel", OWNER, {"file": base64.b64encode(template).decode()})
        assert st == 200 and out["ok"] and "text" in out
        st, out, _ = await call("POST", "/api/excel", OWNER, {"file": "%%%"})
        assert out["ok"] is False
        st, out, _ = await call("POST", "/api/excel", TEACHER_TG, {"file": ""})
        assert st == 403
    run(con, scenario)


# ================================================================ чат в режиме приложения

def test_chat_points_to_the_app(chat, con):
    """На /start — одно сообщение и большая кнопка приложения; у руководителя — ещё «Настроить роли».

    Меню из кнопок в чате нет ни у кого: старые кнопки под строкой ввода убираются.
    """
    from bot.launch import open_markup
    setup(con)
    chat.dp["conf"].app_url = "https://example.github.io/Repo/?api=https%3A%2F%2Fx.trycloudflare.com"
    for user, word, admin in ((OWNER, "Здравствуйте", True), (TEACHER_TG, "Дилноза", False), (KID_TG, "Мадина", False)):
        calls = asyncio.run(chat.send(user, "/start"))
        sent = [c for c in calls if type(c).__name__ == "SendMessage"]
        removed = [c for c in sent if type(c.reply_markup).__name__ == "ReplyKeyboardRemove"]
        assert removed and any(type(c).__name__ == "DeleteMessage" for c in calls)   # служебное сообщение удалено
        visible = [c for c in sent if c not in removed]
        assert len(visible) == 1 and word in visible[0].text, [c.text for c in sent]
        rows = visible[0].reply_markup.inline_keyboard
        assert rows[0][0].text == "Зайти в мини-приложение" and rows[0][0].style == "primary"
        assert rows[0][0].web_app.url.startswith("https://example.github.io/Repo/?api=")
        assert len(rows) == (2 if admin else 1)
        if admin:
            assert rows[1][0].text == "Настроить роли" and rows[1][0].web_app.url.endswith("&open=roles")
        assert all(b.callback_data is None for row in rows for b in row)
    # кнопка ☰ и /admin тоже ведут в приложение, без меню из кнопок
    for text in ("/admin", "/cancel"):
        calls = asyncio.run(chat.send(OWNER, text))
        assert not any(getattr(getattr(c, "reply_markup", None), "inline_keyboard", None) and
                       any(b.callback_data for row in c.reply_markup.inline_keyboard for b in row) for c in calls)
    assert open_markup(chat.dp["conf"], "uz").inline_keyboard[0][0].text == "Mini-ilovaga kirish"


def test_open_message_is_single_and_follows_new_address(chat, con):
    """Повторный /start убирает прежнее приветствие; новый адрес туннеля — кнопка в нём меняется сама."""
    from bot import launch
    setup(con)
    conf = chat.dp["conf"]
    conf.app_url = "https://example.github.io/Repo/?api=https%3A%2F%2Fold.trycloudflare.com"
    asyncio.run(chat.send(OWNER, "/start"))
    first = repo.get_setting(con, launch.OPEN_KEY + str(OWNER))
    assert first.endswith(":ru:1")
    calls = asyncio.run(chat.send(OWNER, "/start"))
    deleted = [c.message_id for c in calls if type(c).__name__ == "DeleteMessage"]
    assert int(first.split(":")[0]) in deleted                      # прежнее приветствие удалено
    assert repo.get_setting(con, launch.OPEN_KEY + str(OWNER)) != first
    asyncio.run(chat.send(KID_TG, "/start"))
    conf.app_url = "https://example.github.io/Repo/?api=https%3A%2F%2Fnew.trycloudflare.com"
    start = len(chat.session.calls)
    assert asyncio.run(launch.refresh_buttons(chat.bot, con, conf)) == 2
    edits = [c for c in chat.session.calls[start:] if type(c).__name__ == "EditMessageReplyMarkup"]
    assert {c.chat_id for c in edits} == {OWNER, KID_TG}
    for c in edits:
        rows = c.reply_markup.inline_keyboard
        assert "new.trycloudflare.com" in rows[0][0].web_app.url and len(rows) == (2 if c.chat_id == OWNER else 1)
    repo.set_setting(con, 0, launch.OPEN_KEY + "5", "мусор", quiet=True)    # повреждённая запись удаляется
    asyncio.run(launch.refresh_buttons(chat.bot, con, conf))
    assert repo.get_setting(con, launch.OPEN_KEY + "5") == ""


# ================================================================ туннель (без сети: поддельный cloudflared)

def _fake_cloudflared(tmp_path, monkeypatch, lines):
    import stat
    tools = tmp_path / "tools"
    tools.mkdir(exist_ok=True)
    fake = tools / "cloudflared"
    fake.write_text("#!/bin/sh\n" + "".join(f"echo '{x}'\n" for x in lines) + "sleep 30\n")
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("SB_ROOT", str(tmp_path))
    from bot import tunnel
    monkeypatch.setattr(tunnel, "DNS_PAUSE", 0)
    return tunnel


ADDR = ["INF Requesting new quick Tunnel on trycloudflare.com...", "INF |  https://quiet-river-bank.trycloudflare.com  |"]
REG = "INF Registered tunnel connection connIndex=0 location=fra08 protocol=quic"


def test_tunnel_reads_address_and_stops(tmp_path, monkeypatch):
    import sys
    if sys.platform == "win32":
        return
    tunnel = _fake_cloudflared(tmp_path, monkeypatch, ADDR + [REG])

    async def ready(self):
        return True, ""
    monkeypatch.setattr(tunnel.Tunnel, "_wait_ready", ready)

    async def main():
        t = tunnel.Tunnel(8787)
        url = await t.start()
        assert url == "https://quiet-river-bank.trycloudflare.com" and t.alive()
        await t.stop()
        assert not t.alive()
    asyncio.run(main())
    log = (tmp_path / "data" / "cloudflared.log").read_text(encoding="utf-8")
    assert "Registered tunnel connection" in log and "quiet-river-bank" in log     # вывод cloudflared — в файле


def test_tunnel_waits_for_connection_and_accepts_public_dns(tmp_path, monkeypatch):
    """Без «Registered» адрес не принимается; если компьютер сам не открыл адрес, но публичный DNS его знает — принимается."""
    import sys
    if sys.platform == "win32":
        return
    tunnel = _fake_cloudflared(tmp_path, monkeypatch, ADDR)
    monkeypatch.setattr(tunnel, "REGISTER_TIMEOUT", 1)
    asked = []

    async def ready(self):
        asked.append(1)
        return False, "Cannot connect to host"
    monkeypatch.setattr(tunnel.Tunnel, "_wait_ready", ready)

    async def nobody(host):
        return []
    monkeypatch.setattr(tunnel, "public_ips", nobody)

    async def main():
        t = tunnel.Tunnel(8787)
        assert await t.start() is None and "не подключился" in t.why and not t.alive()
        assert not asked                                   # DNS не спрашивали до подключения
    asyncio.run(main())

    tunnel = _fake_cloudflared(tmp_path, monkeypatch, ADDR + [REG])

    async def main2():
        t = tunnel.Tunnel(8787)
        assert await t.start() is None and "не отвечает" in t.why      # публичный DNS тоже не знает — не принят

        async def known(host):
            return ["104.16.1.1"]
        monkeypatch.setattr(tunnel, "public_ips", known)
        t = tunnel.Tunnel(8787)
        assert await t.start() == "https://quiet-river-bank.trycloudflare.com"
        await t.stop()
    asyncio.run(main2())


def test_pinned_resolver_only_for_tunnel_host():
    from bot import tunnel

    async def main():
        r = tunnel._Pinned("a-b.trycloudflare.com", ["104.16.1.1"])
        res = await r.resolve("a-b.trycloudflare.com", 443)
        assert res[0]["host"] == "104.16.1.1" and res[0]["port"] == 443
        res = await r.resolve("127.0.0.1", 80)
        assert res[0]["host"] == "127.0.0.1"
        await r.close()
    asyncio.run(main())


def test_app_url_for_menu_button():
    c = conf()
    url = webapi.app_url(c, "https://quiet-river-bank.trycloudflare.com")
    assert url == "https://example.github.io/Repo/?api=https%3A%2F%2Fquiet-river-bank.trycloudflare.com"


def test_announce_needs_app_mode(con):
    from bot import admin_ops
    from bot.config import Config
    setup(con)
    c = Config(token=TOKEN, owner_id=OWNER, backup_channel_id=None, forms_url=ORIGIN + "/Repo/")
    res = admin_ops.apply(con, c, OWNER, True, {"op": "announce", "u": str(uuid.uuid4())}, TODAY)
    assert not res.ok and "режиме кнопок" in res.text
    c.app_url = ORIGIN + "/Repo/?api=x"
    res = admin_ops.apply(con, c, OWNER, True, {"op": "announce", "u": str(uuid.uuid4())}, TODAY)
    assert res.ok and res.after == "announce"
