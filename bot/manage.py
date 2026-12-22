"""«Ученики центра» — раздел руководителя (владелец и менеджер) в приложении docs/owner/.

Все ученики центра в одном списке: группы, станции, согласие родителя, подключён ли кабинет.
Руководитель меняет сразу несколько учеников и сохраняет одним нажатием (sendData, тип "os"):
добавить, изменить, записать в группу, убрать из группы, перевести, поставить на станцию,
в архив, приглашение в кабинет, отключить кабинет.

Здесь полные имена учеников: этот раздел открывается только у руководителя.
Если центр большой и список не помещается в одну ссылку — несколько кнопок по частям алфавита.
"""

import json
import re
from dataclasses import dataclass, field
from datetime import date

from aiogram.types import KeyboardButton, WebAppInfo

from bot import repo, schedule
from bot.payload import SEND_DATA_LIMIT, byte_size, encode_param

STUDENTS_LIMIT = 7000    # символов ссылки (Telegram принимает до 8000 — проверено на этапе 0)
OPS_MAX = 40
BTN_STUDENTS = "🎓 Ученики центра"
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def _student_rows(con) -> list[list]:
    stages = {}
    for r in con.execute("SELECT student_id, stage_id FROM student_stage WHERE status = 'current' ORDER BY id"):
        stages.setdefault(r["student_id"], []).append(r["stage_id"])
    groups = {}
    for r in con.execute("SELECT e.student_id, e.group_id FROM enrollments e JOIN groups g ON g.id = e.group_id "
                         "WHERE e.date_to IS NULL AND g.active = 1 ORDER BY e.group_id"):
        groups.setdefault(r["student_id"], []).append(r["group_id"])
    rows = con.execute("SELECT * FROM students WHERE active = 1").fetchall()
    out = [[s["id"], s["full_name"], s["card_lang"], s["consent"], 1 if s["tg_id"] else 0,
            groups.get(s["id"], []), stages.get(s["id"], [])] for s in rows]
    return sorted(out, key=lambda r: r[1].casefold())


def base_payload(con, today: date) -> dict:
    subjects = repo.list_subjects(con)
    return {
        "v": 3, "f": "ostu", "lang": "ru", "today": today.isoformat(), "center": repo.get_setting(con, "center_name"),
        "sj": [[s["code"], s["name_ru"], s["has_map"]] for s in subjects],
        "stg": {s["code"]: [[st["id"], st["name_ru"], st["section_ru"] or ""] for st in repo.list_stages(con, s["code"])]
                for s in subjects if s["has_map"]},
        "gr": [[g["id"], g["name"], g["subject"], repo.short_name(g["teacher_name"]) if g["teacher_name"] else "",
                g["stage_id"] or 0, g["student_count"]] for g in repo.list_groups(con)],
        "ar": con.execute("SELECT count(*) FROM students WHERE active = 0").fetchone()[0],
        "app": 1 if repo.students_app_on(con) else 0,
    }


def urls(con, conf, today: date | None = None) -> list[str]:
    """Ссылки раздела: одна, а если не помещается — несколько частей по алфавиту."""
    today = today or schedule.today()
    base = base_payload(con, today)
    students = _student_rows(con)
    parts = 1
    while True:
        size = -(-len(students) // parts) if students else 0
        chunks = [students[i:i + size] for i in range(0, len(students), size)] if students else [[]]
        links = []
        for i, chunk in enumerate(chunks):
            data = dict(base, s=chunk, total=len(students))
            if len(chunks) > 1:
                data["part"] = [i + 1, len(chunks), chunk[0][1][:1] if chunk else "", chunk[-1][1][:1] if chunk else ""]
            links.append(f"{conf.forms_url}owner/#d={encode_param(data)}")
        if max(len(x) for x in links) <= STUDENTS_LIMIT or size <= 1:
            return [x for x in links if len(x) <= STUDENTS_LIMIT]
        parts += 1


def buttons(con, conf) -> list[KeyboardButton]:
    links = urls(con, conf)
    if len(links) == 1:
        return [KeyboardButton(text=BTN_STUDENTS, web_app=WebAppInfo(url=links[0]))]
    return [KeyboardButton(text=f"🎓 Ученики {i + 1}/{len(links)}", web_app=WebAppInfo(url=x))
            for i, x in enumerate(links)]


# ================================================================ изменения из раздела

class OpsError(Exception):
    pass


@dataclass
class Applied:
    lines: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    invites: list = field(default_factory=list)     # [(имя, код)]
    changed: int = 0


def is_ops(raw: str) -> bool:
    try:
        data = json.loads(raw)
    except ValueError:
        return False
    return isinstance(data, dict) and data.get("t") == "os"


def _ints(*values) -> bool:
    return all(isinstance(v, int) and not isinstance(v, bool) for v in values)


def _name(value) -> str | None:
    if not isinstance(value, str):
        return None
    name = " ".join(value.split())
    return name if 3 <= len(name) <= 60 and not any(ch.isdigit() for ch in name) else None


def parse(raw: str) -> dict:
    if byte_size(raw) > SEND_DATA_LIMIT:
        raise OpsError
    try:
        data = json.loads(raw)
    except ValueError:
        raise OpsError from None
    if (not isinstance(data, dict) or data.get("v") != 1 or data.get("t") != "os"
            or not isinstance(data.get("u"), str) or not UUID_RE.match(data["u"])
            or not isinstance(data.get("ops"), list) or not 0 < len(data["ops"]) <= OPS_MAX):
        raise OpsError
    for op in data["ops"]:
        if not isinstance(op, list) or not op or not isinstance(op[0], str):
            raise OpsError
    return data


def apply(con, actor: int, data: dict, today: date) -> Applied:
    """Применяет изменения по одному. Ошибка в данных — отказ целиком (OpsError);
    устаревшее изменение (ученика уже нет, группу закрыли) — пропуск с пояснением."""
    out = Applied()

    def student(sid):
        s = repo.student(con, sid) if _ints(sid) else None
        if s is None or not s["active"]:
            out.skipped.append(f"ученик №{sid}: его нет в списке (обновите раздел)")
            return None
        return s

    def group(gid):
        g = repo.group(con, gid) if _ints(gid) else None
        if g is None or not g["active"]:
            out.skipped.append(f"группа №{gid}: её нет или она закрыта")
            return None
        return g

    for op in data["ops"]:
        kind, args = op[0], op[1:]
        if kind == "add":
            if len(args) != 4 or _name(args[0]) is None or args[1] not in ("ru", "uz") or args[2] not in (0, 1) \
                    or not _ints(args[2], args[3]):
                raise OpsError
            name = _name(args[0])
            if args[3]:
                g = group(args[3])
                if g is None:
                    continue
                repo.add_student(con, actor, name, args[1], bool(args[2]), g["id"], today)
                out.lines.append(f"➕ {name} — в группу {g['name']}")
            else:
                cur = con.execute("INSERT INTO students (full_name, card_lang, consent) VALUES (?, ?, ?)",
                                  (name, args[1], args[2]))
                repo.audit(con, actor, "student_add", f"student:{cur.lastrowid}", f"lang={args[1]} consent={args[2]}")
                out.lines.append(f"➕ {name} — пока без группы")
        elif kind == "edit":
            if len(args) != 4 or not _ints(args[0]) or args[2] not in ("ru", "uz") or args[3] not in (0, 1) \
                    or not _ints(args[3]) or _name(args[1]) is None:
                raise OpsError
            s = student(args[0])
            if s is None:
                continue
            name = _name(args[1])
            changes = []
            if name != s["full_name"]:
                repo.set_student_field(con, actor, s["id"], "full_name", name)
                changes.append("имя")
            if args[2] != s["card_lang"]:
                repo.set_student_field(con, actor, s["id"], "card_lang", args[2])
                changes.append("язык карточки")
            if args[3] != s["consent"]:
                repo.set_student_field(con, actor, s["id"], "consent", args[3])
                changes.append("согласие родителя")
            if changes:
                out.lines.append(f"✏️ {name}: {', '.join(changes)}")
        elif kind in ("enroll", "unenroll"):
            if len(args) != 2 or not _ints(*args):
                raise OpsError
            s, g = student(args[0]), group(args[1])
            if s is None or g is None:
                continue
            if kind == "enroll":
                if repo.enroll(con, actor, s["id"], g["id"], today):
                    repo.place_on_map_if_needed(con, actor, s["id"], g["id"], today)
                    out.lines.append(f"👥 {s['full_name']} — записан(а) в {g['name']}")
            elif repo.unenroll(con, actor, s["id"], g["id"], today):
                out.lines.append(f"➖ {s['full_name']} — убран(а) из {g['name']}")
        elif kind == "move":
            if len(args) != 3 or not _ints(*args) or args[1] == args[2]:
                raise OpsError
            s, g_from, g_to = student(args[0]), group(args[1]), group(args[2])
            if s is None or g_from is None or g_to is None:
                continue
            if not repo.is_enrolled(con, s["id"], g_from["id"]):
                out.skipped.append(f"{s['full_name']}: уже не в группе {g_from['name']}")
                continue
            repo.transfer_student(con, actor, s["id"], g_from["id"], g_to["id"], today)
            out.lines.append(f"🔀 {s['full_name']}: {g_from['name']} → {g_to['name']}")
        elif kind == "stage":
            if len(args) != 2 or not _ints(*args):
                raise OpsError
            s, st = student(args[0]), repo.stage(con, args[1])
            if s is None:
                continue
            if st is None:
                raise OpsError
            if repo.move_station(con, actor, s["id"], st["id"], today):
                out.lines.append(f"🗺 {s['full_name']} — станция {st['name_ru']}")
        elif kind == "archive":
            if len(args) != 1:
                raise OpsError
            s = student(args[0])
            if s is None:
                continue
            repo.archive_student(con, actor, s["id"], today)
            out.lines.append(f"🗄 {s['full_name']} — в архиве")
        elif kind == "invite":
            if len(args) != 1:
                raise OpsError
            s = student(args[0])
            if s is None:
                continue
            out.invites.append((s["full_name"], repo.make_invite(con, actor, s["id"])))
            out.lines.append(f"✉️ {s['full_name']} — приглашение ниже")
        elif kind == "unlink":
            if len(args) != 1:
                raise OpsError
            s = student(args[0])
            if s is None:
                continue
            if s["tg_id"]:
                repo.unlink_student(con, actor, s["id"])
                out.lines.append(f"🔌 {s['full_name']} — кабинет отключён")
        else:
            raise OpsError
    out.changed = len(out.lines)
    return out
