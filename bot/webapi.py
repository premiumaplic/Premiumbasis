"""HTTP-API для приложений: приложение не закрывается после сохранения.

Приложения лежат на GitHub Pages. Открываются кнопкой «Приложение» рядом со строкой ввода
(кнопка меню бота) или кнопкой под сообщением бота. Страница обращается к боту по адресу
туннеля Cloudflare (bot/tunnel.py), который ведёт на 127.0.0.1 этого компьютера — входящие
порты не открываются.

Каждый запрос несёт initData — строку, которую Telegram подписывает токеном бота. Бот
проверяет подпись (HMAC-SHA256, как в документации Telegram) и узнаёт, кто это: владелец,
менеджер, учитель, ученик. Посторонний получает только свой Telegram ID. Все данные,
которые приходят из приложения, проверяются теми же функциями, что и раньше (forms.process,
student.process, manage.apply, admin_ops.apply).

Ответы — JSON: {"ok": true, ...} или {"ok": false, "error": "...", "text": "понятная причина"}.
"""

import asyncio
import base64
import hashlib
import hmac
import json
import logging
import time
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timezone
from types import SimpleNamespace

from aiohttp import web

from bot import __version__, admin_ops, forms, hints, hub, manage, panel, repo, reports, schedule
from bot import student as cabinet
from bot.access import RateLimiter
from bot.db import tx
from bot.payload import SEND_DATA_LIMIT, byte_size
from bot.texts import t

log = logging.getLogger("api")

INIT_MAX_AGE = 24 * 3600        # подпись приложения действует сутки (потом — открыть приложение заново)
BODY_MAX = 3 * 1024 * 1024      # Excel до 3 МБ (в base64 — чуть больше)
API_RATE = 90                   # запросов в минуту от одного человека

CON, CONF, BOT = web.AppKey("con", object), web.AppKey("conf", object), web.AppKey("bot", object)
ORIGINS, LIMITER = web.AppKey("origins", set), web.AppKey("limiter", object)


# ================================================================ подпись Telegram

def check_init_data(init_data: str, token: str, now: float | None = None, max_age: int = INIT_MAX_AGE) -> dict | None:
    """Проверяет initData по правилам Telegram. Возвращает данные пользователя или None."""
    if not init_data or len(init_data) > 4096:
        return None
    try:
        pairs = urllib.parse.parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
    except ValueError:
        return None
    data = dict(pairs)
    received = data.pop("hash", "")
    if not received or len(pairs) != len(data) + 1:
        return None
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        return None
    try:
        auth_date = int(data.get("auth_date", "0"))
        user = json.loads(data.get("user", "{}"))
    except ValueError:
        return None
    now = time.time() if now is None else now
    if auth_date <= 0 or now - auth_date > max_age or auth_date - now > 300:
        return None
    if not isinstance(user, dict) or not isinstance(user.get("id"), int):
        return None
    return user


def sign_init_data(user: dict, token: str, auth_date: int | None = None) -> str:
    """Подпись как у Telegram — для автотестов и проверки на компьютере (не для настоящих людей)."""
    data = {"auth_date": str(auth_date or int(time.time())), "query_id": "test",
            "user": json.dumps(user, ensure_ascii=False, separators=(",", ":"))}
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    data["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urllib.parse.urlencode(data)


# ================================================================ кто это

@dataclass
class Person:
    tg_id: int
    real_owner: bool
    manager: bool
    teacher: object
    student: object

    @property
    def admin(self) -> bool:
        return self.real_owner or self.manager

    @property
    def lang(self) -> str:
        if self.teacher is not None:
            return self.teacher["lang"]
        if self.student is not None:
            return "uz" if self.student["card_lang"] == "uz" else "ru"
        return "ru"

    def roles(self) -> list[str]:
        out = []
        if self.admin:
            out.append("admin")
        if self.teacher is not None:
            out.append("teacher")
        if self.student is not None:
            out.append("student")
        return out


def who(con, conf, tg_id: int) -> Person:
    real_owner = conf.owner_id is not None and tg_id == conf.owner_id
    mid = repo.manager_id(con)
    manager = not real_owner and mid is not None and tg_id == mid
    teacher = repo.teacher_by_tg(con, tg_id)
    if teacher is not None and not teacher["active"]:
        teacher = None
    student = None
    if not (real_owner or manager) and teacher is None:
        student = repo.student_by_tg(con, tg_id)
    return Person(tg_id, real_owner, manager, teacher, student)


# ================================================================ чат как «получатель» для старых функций

class ChatTarget:
    """Подменяет Message для функций, которые отвечают в чат (карточки, Excel, бэкап)."""

    def __init__(self, bot, chat_id: int):
        self.bot, self.chat = bot, chat_id
        self.from_user = SimpleNamespace(id=chat_id)

    async def answer(self, text, reply_markup=None, **kw):
        return await self.bot.send_message(self.chat, text, reply_markup=reply_markup)

    async def answer_photo(self, photo, caption=None, **kw):
        return await self.bot.send_photo(self.chat, photo, caption=caption)

    async def answer_document(self, document, caption=None, **kw):
        return await self.bot.send_document(self.chat, document, caption=caption)


async def _safe_send(bot, chat_id: int, text: str) -> None:
    try:
        await bot.send_message(chat_id, text)
    except Exception as e:  # noqa: BLE001 — недоступный получатель не мешает остальным
        log.info("Сообщение %s не доставлено: %s", chat_id, type(e).__name__)


def _background(coro, what: str) -> None:
    async def run():
        try:
            await coro
        except Exception:  # noqa: BLE001
            log.exception("Ошибка в фоне: %s", what)
    asyncio.get_running_loop().create_task(run())


# ================================================================ данные экранов

def teacher_groups(con, teacher, today) -> list[list]:
    """Группы учителя для выбора в приложении (свои; у саппорт-учителя — все группы центра)."""
    week = reports.week_start(today)
    lang = teacher["lang"]
    suffix = "uz" if lang == "uz" else "ru"
    out = []
    for g in repo.teacher_groups(con, teacher):
        n = g["student_count"]
        left = len(reports.students_without_report(con, g["id"], week))
        timing = hub.timing(g, today)
        open_hints = len([h for h in hints.open_hints(con, g["id"]) if h["rule"].split(":")[0] != "growth"])
        out.append([g["id"], g["name"], g[f"subject_{suffix}"], g[f"stage_{suffix}"] or "", n, n - left,
                    timing["exd"], g["weekdays"] or "", g["lesson_time"] or "", open_hints,
                    1 if g["teacher_id"] == teacher["id"] else 0, g["subject"]])
    own_first = sorted(out, key=lambda r: (-r[10], r[1].casefold()))
    return own_first


def view_me(con, conf, p: Person, today) -> dict:
    return {
        "ok": True, "id": p.tg_id, "roles": p.roles(), "lang": p.lang, "owner": p.real_owner, "manager": p.manager,
        "name": (p.teacher["name"] if p.teacher is not None else
                 p.student["full_name"].split()[0] if p.student is not None else
                 repo.get_setting(con, "manager_name") if p.manager else ""),
        "center": repo.get_setting(con, "center_name"), "version": __version__, "today": today.isoformat(),
    }


def view(con, conf, p: Person, name: str, query, today) -> dict:
    if name == "me":
        return view_me(con, conf, p, today)
    if name == "groups":
        _need(p.teacher is not None)
        return {"ok": True, "lang": p.lang, "today": today.isoformat(), "cn": repo.get_setting(con, "center_name"),
                "support": 1 if repo.is_support(p.teacher) else 0, "g": teacher_groups(con, p.teacher, today)}
    if name == "hub":
        _need(p.teacher is not None)
        g = repo.group(con, _int(query.get("g")))
        _need(repo.can_teach(p.teacher, g))
        reports.set_current_group(con, p.teacher["id"], g["id"])
        data = hub.payload(con, g, p.teacher["lang"], today, p.teacher)
        return {"ok": True, **data}
    if name == "panel":
        _need(p.admin)
        return {"ok": True, **panel.payload(con, today)}
    if name == "group":
        _need(p.admin)
        g = repo.group(con, _int(query.get("g")))
        _need(g is not None and g["active"])
        return {"ok": True, **panel.group_detail(con, g, today)}
    if name == "students":
        _need(p.admin)
        data = manage.base_payload(con, today)
        rows = manage._student_rows(con)   # noqa: SLF001 — тот же список, что и в ссылке, только целиком
        return {"ok": True, **data, "s": rows, "total": len(rows)}
    if name == "admin":
        _need(p.admin)
        return {"ok": True, **admin_ops.payload(con, conf, p.real_owner)}
    if name == "student":
        _need(p.student is not None)
        return {"ok": True, **cabinet.payload(con, p.student, today)}
    raise _Refuse("unknown_view", "Неизвестный экран.")


class _Refuse(Exception):
    def __init__(self, code: str, text: str = "", status: int = 403):
        super().__init__(code)
        self.code, self.text, self.status = code, text, status


def _need(ok: bool) -> None:
    if not ok:
        raise _Refuse("forbidden", "Нет доступа к этому экрану.")


def _int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        raise _Refuse("bad_request", "Неверный номер.", 400) from None


# ================================================================ действия

TEACHER_TYPES = set(forms.SAVERS)
PANEL_TYPES = set(panel.OWNER_ACTIONS)


async def act(app, p: Person, raw: str) -> dict:
    """Одно действие из приложения. Возвращает ответ для экрана (текст бота и строки)."""
    con, conf, bot = app[CON], app[CONF], app[BOT]
    try:
        data = json.loads(raw)
    except ValueError:
        raise _Refuse("bad_request", "Данные повреждены.", 400) from None
    if not isinstance(data, dict):
        raise _Refuse("bad_request", "Данные повреждены.", 400)
    kind = data.get("t")
    now = datetime.now(timezone.utc)

    if kind in TEACHER_TYPES:
        _need(p.teacher is not None)
        result = forms.process(con, p.teacher, p.tg_id, raw, now, now)
        out = {"ok": bool(result.group_id), "text": result.text, "lines": result.lines}
        if result.notify_owner:
            for admin in repo.admin_ids(con, conf):
                if admin != p.tg_id:
                    _background(_safe_send(bot, admin, result.notify_owner), "уведомление руководителю")
        for tg_id, text in result.notify_students:
            _background(_safe_send(bot, tg_id, text), "уведомление ученику")
        if result.invites:
            out["invites"] = [[name, repo.invite_link(con, code)] for name, code in result.invites]
            for name, code in result.invites:
                _background(_safe_send(bot, p.tg_id, t("invite_text", p.lang, name=name,
                                                        link=repo.invite_link(con, code))), "приглашение")
        if result.action == "cards" and result.group_id:
            from bot.handlers.teacher import send_cards_for
            target = ChatTarget(bot, p.tg_id)
            _background(send_cards_for(target, con, p.teacher, repo.group(con, result.group_id), result.ids),
                        "карточки")
            out["text"] = t("api_cards_sent", p.lang)
        if result.action == "export" and result.group_id:
            from bot.handlers.teacher import send_export
            _background(send_export(ChatTarget(bot, p.tg_id), con, p.teacher, repo.group(con, result.group_id)),
                        "выгрузка")
            out["text"] = t("api_export_sent", p.lang)
        return out

    if kind == "stu":
        _need(p.student is not None)
        saved = cabinet.process(con, p.student, p.tg_id, raw, now, now)
        return {"ok": saved.ok, "text": saved.text, "lines": saved.lines}

    if kind == "os":
        _need(p.admin)
        try:
            parsed = manage.parse(raw)
        except manage.OpsError:
            return {"ok": False, "text": "Изменения не сохранены: данные повреждены или устарели."}
        if reports.submission_seen(con, parsed["u"]):
            return {"ok": True, "text": "Эти изменения уже сохранены."}
        try:
            with tx(con):
                res = manage.apply(con, p.tg_id, parsed, schedule.today())
                reports.record_submission(con, parsed["u"], p.tg_id, "os", "saved")
        except manage.OpsError:
            return {"ok": False, "text": "Изменения не сохранены: данные повреждены или устарели."}
        lines = [f"Сохранено изменений: {res.changed}."] + res.lines[:40]
        if res.skipped:
            lines += ["Пропущено:"] + [f"• {x}" for x in res.skipped[:20]]
        out = {"ok": True, "text": "\n".join(lines), "lines": lines}
        if res.invites:
            out["invites"] = [[name, repo.invite_link(con, code)] for name, code in res.invites]
            for name, code in res.invites:
                _background(_safe_send(bot, p.tg_id, t("invite_text", "ru", name=name,
                                                        link=repo.invite_link(con, code))), "приглашение")
        return out

    if kind in PANEL_TYPES:
        _need(p.admin)
        return await _panel_action(app, p, data)

    if kind == "adm":
        _need(p.admin)
        res = admin_ops.apply(con, conf, p.tg_id, p.real_owner, data, schedule.today())
        if res.ok and res.notify:
            for tg_id, text in res.notify:
                _background(_safe_send(bot, tg_id, text), "уведомление")
        if res.ok and res.after == "announce":
            _background(_announce(bot, con, conf, p.tg_id), "рассылка кнопки приложения")
        if res.ok and res.after == "excel_template":
            from aiogram.types import BufferedInputFile
            from bot import excel
            _background(bot.send_document(p.tg_id, BufferedInputFile(excel.build_template(con), "shablon_zagruzki.xlsx"),
                                          caption="Шаблон загрузки. Заполните и загрузите в приложении."), "шаблон")
        return {"ok": res.ok, "text": res.text}

    raise _Refuse("bad_request", "Неизвестное действие.", 400)


async def _announce(bot, con, conf, actor: int) -> None:
    """Всем учителям, ученикам с кабинетом и менеджеру: старые кнопки убрать, дать кнопку приложения."""
    from bot import launch
    people = [(x["tg_id"], x["lang"], x["name"]) for x in repo.list_teachers(con, only_active=True)]
    people += [(s["tg_id"], "uz" if s["card_lang"] == "uz" else "ru", s["full_name"].split()[0])
               for s in con.execute("SELECT * FROM students WHERE active = 1 AND tg_id IS NOT NULL")]
    mid = repo.manager_id(con)
    if mid:
        people.append((mid, "ru", repo.get_setting(con, "manager_name")))
    sent = 0
    for tg_id, lang, name in people:
        if tg_id == actor:
            continue
        try:
            await launch.send_open(ChatTarget(bot, tg_id), conf, lang, t("hello_name", lang, name=name), con=con)
            sent += 1
        except Exception as e:  # noqa: BLE001
            log.info("Кнопка приложения не доставлена %s: %s", tg_id, type(e).__name__)
        await asyncio.sleep(0.1)
    repo.audit(con, actor, "announce_app", "", f"sent={sent}")
    await _safe_send(bot, actor, f"Кнопка приложения отправлена: {sent} чел.")


async def _panel_action(app, p: Person, data: dict) -> dict:
    from bot.handlers.admin_more import do_backup, remind_now, send_centre_export
    from bot import summary
    con, conf, bot = app[CON], app[CONF], app[BOT]
    uuid = data.get("u")
    if not isinstance(uuid, str) or not forms.UUID_RE.match(uuid):
        raise _Refuse("bad_request", "Данные повреждены.", 400)
    if reports.submission_seen(con, uuid):
        return {"ok": True, "text": "Эта команда уже выполнена."}
    reports.record_submission(con, uuid, p.tg_id, data["t"], "saved")
    kind = data["t"]
    if kind == "o_remind":
        sent = await remind_now(bot, con)
        repo.audit(con, p.tg_id, "remind_now", "", f"sent={sent}")
        return {"ok": True, "text": (f"Напоминание отправлено учителям: {sent}." if sent
                                     else "Напоминать некому: у всех учителей отчёты этой недели заполнены.")}
    if kind == "o_summary":
        _background(_safe_send(bot, p.tg_id, summary.text(con, reports.week_start(schedule.today()))), "сводка")
        return {"ok": True, "text": "Сводка отправлена в чат с ботом."}
    if kind == "o_export":
        _background(send_centre_export(ChatTarget(bot, p.tg_id), con), "выгрузка центра")
        return {"ok": True, "text": "Excel с отчётами отправлен в чат с ботом."}
    report = await do_backup(bot, con, conf)
    return {"ok": not report.startswith("⚠️"), "text": report}


# ================================================================ Excel из приложения

_plans: dict[int, tuple[float, dict]] = {}   # руководитель -> (время, план загрузки)


def excel_preview(con, p: Person, body: dict) -> dict:
    from bot import excel
    _need(p.admin)
    try:
        raw = base64.b64decode(body.get("file", ""), validate=True)
    except (ValueError, TypeError):
        return {"ok": False, "text": "Файл не прочитан."}
    if not raw or len(raw) > excel.MAX_FILE_BYTES:
        return {"ok": False, "text": "Нужен файл Excel (.xlsx) до 3 МБ."}
    try:
        plan = excel.parse(con, raw)
    except Exception as e:  # noqa: BLE001 — повреждённый файл или не тот формат
        log.warning("Не удалось прочитать Excel: %s", type(e).__name__)
        return {"ok": False, "text": "Не смог прочитать файл. Возьмите шаблон и заполните его."}
    _plans[p.tg_id] = (time.time(), excel.plan_to_dict(plan))
    return {"ok": True, "text": excel.preview_text(plan), "can_apply": bool(plan.has_changes)}


def excel_apply(con, p: Person) -> dict:
    from bot import excel
    _need(p.admin)
    item = _plans.pop(p.tg_id, None)
    if item is None or time.time() - item[0] > 1800:
        return {"ok": False, "text": "Нет загруженного файла (или прошло больше 30 минут). Загрузите файл ещё раз."}
    plan = excel.plan_from_dict(item[1])
    try:
        with tx(con):
            counts = excel.apply(con, p.tg_id, plan, schedule.today())
    except Exception:  # noqa: BLE001
        log.exception("Ошибка при загрузке Excel из приложения")
        return {"ok": False, "text": "Не удалось загрузить — ничего не изменено."}
    parts = ", ".join(f"{k}: {v}" for k, v in counts.items())
    return {"ok": True, "text": f"Загружено. {parts}"}


# ================================================================ сервер

def _origins(conf) -> set[str]:
    parsed = urllib.parse.urlsplit(conf.forms_url)
    return {f"{parsed.scheme}://{parsed.netloc}"}


@web.middleware
async def _cors(request, handler):
    origin = request.headers.get("Origin", "")
    allowed = origin in request.app[ORIGINS]
    if request.method == "OPTIONS":
        resp = web.Response(status=204)
    else:
        try:
            resp = await handler(request)
        except _Refuse as e:
            resp = web.json_response({"ok": False, "error": e.code, "text": e.text}, status=e.status)
        except web.HTTPException as e:
            resp = web.json_response({"ok": False, "error": "http", "text": e.reason}, status=e.status)
    if allowed:
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Vary"] = "Origin"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Init-Data"
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        resp.headers["Access-Control-Max-Age"] = "600"
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


def _person(request) -> Person:
    app = request.app
    user = check_init_data(request.headers.get("X-Init-Data", ""), app[CONF].token)
    if user is None:
        raise _Refuse("auth", "Откройте приложение заново кнопкой в чате с ботом.", 401)
    if not app[LIMITER].allow(user["id"], API_RATE):
        raise _Refuse("rate", "Слишком много запросов. Подождите минуту.", 429)
    p = who(app[CON], app[CONF], user["id"])
    if not p.roles():
        raise _Refuse("stranger", t("no_access", "ru", id=user["id"]), 403)
    return p


async def h_ping(request):
    return web.json_response({"ok": True, "version": __version__})


async def h_me(request):
    app = request.app
    user = check_init_data(request.headers.get("X-Init-Data", ""), app[CONF].token)
    if user is None:
        raise _Refuse("auth", "Откройте приложение заново кнопкой в чате с ботом.", 401)
    p = who(app[CON], app[CONF], user["id"])
    data = view_me(app[CON], app[CONF], p, schedule.today())
    if not p.roles():
        data.update(ok=False, error="stranger",
                    text=t("no_access", "ru", id=user["id"]) + "\n\n" + t("no_access", "uz", id=user["id"]))
    return web.json_response(data)


async def h_view(request):
    p = _person(request)
    data = view(request.app[CON], request.app[CONF], p, request.match_info["name"], request.query, schedule.today())
    return web.json_response(data)


async def h_send(request):
    p = _person(request)
    raw = await request.text()
    if byte_size(raw) > SEND_DATA_LIMIT * 4:
        raise _Refuse("bad_request", "Слишком большие данные.", 413)
    out = await act(request.app, p, raw)
    log.info("Действие из приложения от %s: %s", p.tg_id, "сохранено" if out.get("ok") else "отклонено")
    return web.json_response(out)


async def h_excel(request):
    p = _person(request)
    body = await request.json()
    if body.get("apply"):
        return web.json_response(excel_apply(request.app[CON], p))
    return web.json_response(excel_preview(request.app[CON], p, body))


def build_app(con, conf, bot) -> web.Application:
    app = web.Application(middlewares=[_cors], client_max_size=BODY_MAX)
    app[CON], app[CONF], app[BOT] = con, conf, bot
    app[ORIGINS] = _origins(conf)
    app[LIMITER] = RateLimiter()
    app.router.add_get("/api/ping", h_ping)
    app.router.add_get("/api/me", h_me)
    app.router.add_get("/api/view/{name}", h_view)
    app.router.add_post("/api/send", h_send)
    app.router.add_post("/api/excel", h_excel)
    app.router.add_route("OPTIONS", "/{tail:.*}", h_ping)
    return app


async def start(con, conf, bot) -> web.AppRunner:
    """Сервер только на 127.0.0.1: снаружи к нему ведёт лишь туннель."""
    runner = web.AppRunner(build_app(con, conf, bot), access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", conf.api_port)
    await site.start()
    log.info("API приложений слушает 127.0.0.1:%s", conf.api_port)
    return runner


def app_url(conf, api_url: str) -> str:
    """Адрес приложения для кнопки меню: страница-запуск на GitHub Pages + адрес API бота."""
    return f"{conf.forms_url}?api={urllib.parse.quote(api_url, safe='')}"

