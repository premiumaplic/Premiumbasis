"""Настройки центра из приложения руководителя: учителя, группы, настройки, вопросы недели,
готовые фразы, цели, баллы экзаменов, менеджер, шаблон Excel.

Приложение присылает одно изменение: {"t": "adm", "u": UUID, "op": "...", ...}.
Каждое значение проверяется теми же правилами, что и в меню чата (bot/handlers/admin.py).
Менеджера назначает и снимает только владелец.
"""

from dataclasses import dataclass, field
from datetime import date

from bot import forms, repo, reports, schedule

OPS = {"teacher_add", "teacher_edit", "group_add", "group_edit", "group_archive", "group_restore", "setting", "scores",
       "question", "phrase_add", "phrase_edit", "goal_add", "goal_edit", "manager", "excel_template", "announce"}


@dataclass
class Done:
    ok: bool
    text: str
    notify: list = field(default_factory=list)     # [(Telegram ID, текст)]
    after: str = ""                                 # "excel_template" — прислать шаблон в чат


def _settings():
    from bot.handlers.admin import SETTINGS, check_setting
    return SETTINGS, check_setting


def payload(con, conf, real_owner: bool) -> dict:
    """Всё, что нужно разделу «Настройки центра» в приложении."""
    settings, _ = _settings()
    values = repo.all_settings(con)
    teachers = repo.list_teachers(con)
    groups = repo.list_groups(con)
    counts = {}
    for g in groups:
        counts[g["teacher_id"]] = counts.get(g["teacher_id"], 0) + 1
    subjects = repo.list_subjects(con)
    return {
        "owner": 1 if real_owner else 0,
        "t": [[x["id"], x["tg_id"], x["name"], x["lang"], x["role"] if "role" in x.keys() else "teacher",
               x["active"], counts.get(x["id"], 0)] for x in teachers],
        "g": [[g["id"], g["name"], g["subject"], g["teacher_id"] or 0, g["stage_id"] or 0, g["start_date"] or "",
               g["weekdays"] or "", g["lesson_time"] or "", g["student_count"], g["stage_start"] or ""] for g in groups],
        "ga": [[g["id"], g["name"], g["subject_ru"], g["teacher_name"] or ""]
               for g in repo.list_groups(con, active=False)],
        "sj": [[s["code"], s["name_ru"], s["has_map"]] for s in subjects],
        "st": {s["code"]: [[x["id"], x["name_ru"], x["section_ru"] or "", x["pass_score"], x["max_score"],
                            x["exam_transition"]] for x in repo.list_stages(con, s["code"])] for s in subjects},
        "set": [[k, v[0], v[1], values.get(k, "")] for k, v in settings.items()],
        "q": [[q["id"], q["code"] or "", q["subjects"], q["text_ru"], q["text_uz"],
               [q[f"opt{i}_ru"] for i in range(4)], [q[f"opt{i}_uz"] for i in range(4)],
               q["active"], q["optional"], q["min_sort"], q["req_sort"]]
              for q in con.execute("SELECT * FROM questions ORDER BY active DESC, sort")],
        "ph": [[x["id"], x["text_ru"], x["text_uz"], x["active"]] for x in con.execute("SELECT * FROM phrases ORDER BY sort, id")],
        "gl": [[x["id"], x["subjects"], x["text_ru"], x["text_uz"], x["active"]]
               for x in con.execute("SELECT * FROM goals ORDER BY sort, id")],
        "mg": [repo.manager_id(con) or 0, repo.get_setting(con, "manager_name")],
        "ver": __import__("bot").__version__,
        "bk": [1 if conf.backup_channel_id else 0, 1 if conf.backup_password else 0, repo.get_setting(con, "backup_ok")],
    }


def _ints(*values) -> bool:
    return all(isinstance(v, int) and not isinstance(v, bool) for v in values)


def _text(value, low: int, high: int) -> str | None:
    if not isinstance(value, str):
        return None
    text = " ".join(value.split())
    return text if low <= len(text) <= high else None


def apply(con, conf, actor: int, real_owner: bool, data: dict, today: date) -> Done:
    from bot.db import tx
    op, uuid = data.get("op"), data.get("u")
    if op not in OPS or not isinstance(uuid, str) or not forms.UUID_RE.match(uuid):
        return Done(False, "Данные повреждены.")
    if reports.submission_seen(con, uuid):
        return Done(True, "Уже сохранено.")
    try:
        with tx(con):
            done = _apply(con, conf, actor, real_owner, op, data, today)
            if done.ok:
                reports.record_submission(con, uuid, actor, "adm", "saved")
    except _Bad as e:
        return Done(False, str(e))
    return done


class _Bad(Exception):
    pass


def _bad(text: str):
    raise _Bad(text)


def _apply(con, conf, actor, real_owner, op, d, today) -> Done:
    from bot.handlers.admin import check_group_value

    if op == "teacher_add":
        tg, name, lang = d.get("tg"), _text(d.get("name"), 2, 60), d.get("lang")
        if not _ints(tg) or tg < 1000:
            _bad("Telegram ID — только цифры (учитель узнаёт его командой /myid).")
        if name is None:
            _bad("Имя учителя — от 2 до 60 знаков.")
        if lang not in ("ru", "uz"):
            _bad("Язык — русский или узбекский.")
        if tg == conf.owner_id or tg == repo.manager_id(con):
            _bad("Это руководитель центра, а не учитель.")
        if repo.student_by_tg(con, tg):
            _bad("К этому Telegram подключён кабинет ученика.")
        tid, created = repo.save_teacher(con, actor, tg, name, lang)
        if d.get("role") in repo.ROLES:
            repo.set_teacher_role(con, actor, tid, d["role"])
        return Done(True, f"Учитель {'добавлен' if created else 'обновлён'}: {name}. Пусть он откроет бота и нажмёт Start.",
                    notify=[(tg, "Здравствуйте! Вас добавили учителем в бот учебного центра. Нажмите /start.")])

    if op == "teacher_edit":
        row = repo.teacher(con, d.get("id")) if _ints(d.get("id")) else None
        if row is None:
            _bad("Учитель не найден.")
        changes = []
        name = row["name"]
        if "name" in d:
            name = _text(d["name"], 2, 60) or _bad("Имя учителя — от 2 до 60 знаков.")
            if name != row["name"]:
                con.execute("UPDATE teachers SET name = ? WHERE id = ?", (name, row["id"]))
                repo.audit(con, actor, "teacher_name", f"teacher:{row['id']}")
                changes.append("имя")
        if "lang" in d:
            if d["lang"] not in ("ru", "uz"):
                _bad("Язык — русский или узбекский.")
            if d["lang"] != row["lang"]:
                repo.set_teacher_lang(con, actor, row["id"], d["lang"])
                changes.append("язык: " + ("узбекский" if d["lang"] == "uz" else "русский"))
        if "role" in d:
            if d["role"] not in repo.ROLES:
                _bad("Неизвестная роль.")
            if d["role"] != (row["role"] if "role" in row.keys() else "teacher"):
                repo.set_teacher_role(con, actor, row["id"], d["role"])
                changes.append("роль: " + ("саппорт-учитель, видит все группы" if d["role"] == "support" else "учитель своих групп"))
        if "active" in d:
            if d["active"] not in (0, 1) or isinstance(d["active"], bool):
                _bad("Данные повреждены.")
            if bool(d["active"]) != bool(row["active"]):
                repo.set_teacher_active(con, actor, row["id"], bool(d["active"]))
                changes.append("доступ к боту открыт" if d["active"] else "доступ к боту закрыт")
        if not changes:
            return Done(True, f"{name}: ничего не изменилось.")
        return Done(True, f"{name} — " + "; ".join(changes) + ".")

    if op in ("group_add", "group_edit"):
        g = None
        if op == "group_edit":
            g = repo.group(con, d.get("id")) if _ints(d.get("id")) else None
            if g is None or not g["active"]:
                _bad("Группа не найдена.")
        values = {}
        for key in ("name", "start_date", "weekdays", "lesson_time"):
            if key in d:
                if not isinstance(d[key], str):
                    _bad("Данные повреждены.")
                value, err = check_group_value(con, key, d[key], g["id"] if g else None)
                if value is None:
                    _bad(err)
                values[key] = value
        teacher_id = d.get("teacher_id")
        if teacher_id is not None:
            if not _ints(teacher_id) or (teacher_id and repo.teacher(con, teacher_id) is None):
                _bad("Учитель не найден.")
        stage_id = d.get("stage_id")
        if op == "group_add":
            subject = d.get("subject")
            subj = repo.subject(con, subject) if isinstance(subject, str) else None
            if subj is None:
                _bad("Выберите предмет.")
            for key in ("name", "start_date", "weekdays", "lesson_time"):
                if key not in values:
                    _bad({"name": "Нужно название группы.", "start_date": "Нужна дата старта.",
                          "weekdays": "Нужны дни занятий.", "lesson_time": "Нужно время урока."}[key])
            if subj["has_map"]:
                st = repo.stage(con, stage_id) if _ints(stage_id) else None
                if st is None or st["subject"] != subject:
                    _bad("Выберите станцию (этап) группы.")
            else:
                stage_id = None
            gid = repo.create_group(con, actor, values["name"], subject, teacher_id or None, stage_id,
                                    date.fromisoformat(values["start_date"]), values["weekdays"], values["lesson_time"])
            text = f"Группа {values['name']} создана."
            notify = []
            if teacher_id:
                t_row = repo.teacher(con, teacher_id)
                notify.append((t_row["tg_id"], f"Вам назначена группа {values['name']}. Откройте приложение."))
            return Done(True, text, notify=notify)
        changes = []
        for key, value in values.items():
            if value != g[key]:
                repo.set_group_field(con, actor, g["id"], key, value)
                changes.append({"name": "название", "start_date": "дата старта", "weekdays": "дни",
                                "lesson_time": "время"}[key])
        notify = []
        if teacher_id is not None and teacher_id != (g["teacher_id"] or 0):
            if not teacher_id:
                _bad("У группы должен быть учитель.")
            repo.set_group_teacher(con, actor, g["id"], teacher_id)
            t_row = repo.teacher(con, teacher_id)
            notify.append((t_row["tg_id"], f"Вам назначена группа {g['name']}. Откройте приложение."))
            changes.append("учитель")
        if stage_id is not None and stage_id != (g["stage_id"] or 0):
            st = repo.stage(con, stage_id) if _ints(stage_id) else None
            if st is None or st["subject"] != g["subject"]:
                _bad("Станция не подходит к предмету группы.")
            moved = repo.move_group_station(con, actor, g["id"], stage_id, today)
            changes.append(f"станция ({len(moved)} учеников переведены)")
        return Done(True, f"Группа {values.get('name', g['name'])}: " + (", ".join(changes) or "без изменений") + ".",
                    notify=notify)

    if op == "group_archive":
        g = repo.group(con, d.get("id")) if _ints(d.get("id")) else None
        if g is None or not g["active"]:
            _bad("Группа не найдена.")
        repo.archive_group(con, actor, g["id"], today)
        return Done(True, f"Группа {g['name']} в архиве. История отчётов сохранена.")

    if op == "group_restore":
        g = repo.group(con, d.get("id")) if _ints(d.get("id")) else None
        if g is None or g["active"]:
            _bad("Группа не найдена в архиве.")
        if repo.group_by_name(con, g["name"]):
            _bad(f"Уже есть рабочая группа «{g['name']}». Переименуйте её и попробуйте снова.")
        con.execute("UPDATE groups SET active = 1 WHERE id = ?", (g["id"],))
        repo.audit(con, actor, "group_restore", f"group:{g['id']}")
        return Done(True, f"Группа {g['name']} снова работает. Учеников запишите заново: "
                          "в группе → «Добавить ученика» (история прежних отчётов сохранена).")

    if op == "setting":
        settings, check = _settings()
        key, value = d.get("key"), d.get("value")
        if key not in settings or not isinstance(value, str):
            _bad("Неизвестная настройка.")
        if settings[key][1] == "bool":
            if value not in ("0", "1"):
                _bad("Данные повреждены.")
            clean = value
        else:
            clean, err = check(key, value)
            if clean is None:
                _bad(err)
        repo.set_setting(con, actor, key, clean)
        return Done(True, f"{settings[key][0]}: сохранено.")

    if op == "scores":
        st = repo.stage(con, d.get("id")) if _ints(d.get("id")) else None
        ps, mx = d.get("pass"), d.get("max")
        if st is None:
            _bad("Станция не найдена.")
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (ps, mx)) or not 0 < ps <= mx <= 1000:
            _bad("Проходной балл — больше 0 и не больше максимального (до 1000).")
        repo.set_stage_scores(con, actor, st["id"], ps, mx)
        return Done(True, f"{st['name_ru']}: проходной {ps:g} из {mx:g}.")

    if op == "question":
        q = con.execute("SELECT * FROM questions WHERE id = ?", (d.get("id"),)).fetchone() if _ints(d.get("id")) else None
        if q is None:
            _bad("Вопрос не найден.")
        for flag in ("active", "optional"):
            if flag in d:
                if d[flag] not in (0, 1) or isinstance(d[flag], bool):
                    _bad("Данные повреждены.")
                if flag == "active" and not d[flag]:
                    left = con.execute("SELECT count(*) FROM questions WHERE active = 1 AND id != ? AND "
                                       "(subjects = '*' OR subjects = ?)", (q["id"], q["subjects"])).fetchone()[0]
                    if left < 2:
                        _bad("Нельзя: должно остаться хотя бы 2 вопроса.")
                con.execute(f"UPDATE questions SET {flag} = ? WHERE id = ?", (d[flag], q["id"]))
        for lang in ("ru", "uz"):
            if f"text_{lang}" in d:
                text = _text(d[f"text_{lang}"], 2, 60) or _bad("Вопрос — от 2 до 60 знаков.")
                con.execute(f"UPDATE questions SET text_{lang} = ? WHERE id = ?", (text, q["id"]))
            if f"opts_{lang}" in d:
                opts = d[f"opts_{lang}"]
                if not isinstance(opts, list) or len(opts) != 4:
                    _bad("Нужно 4 варианта ответа.")
                clean = [_text(o, 1, 50) for o in opts]
                if any(c is None for c in clean):
                    _bad("Каждый вариант — от 1 до 50 знаков.")
                con.execute(f"UPDATE questions SET opt0_{lang} = ?, opt1_{lang} = ?, opt2_{lang} = ?, opt3_{lang} = ? "
                            "WHERE id = ?", (*clean, q["id"]))
        if "text_uz" in d or "opts_uz" in d:
            con.execute("UPDATE questions SET uz_checked = 1 WHERE id = ?", (q["id"],))
        repo.audit(con, actor, "question_edit", f"question:{q['id']}")
        return Done(True, "Вопрос сохранён. Учителя увидят его после обновления приложения.")

    if op in ("phrase_add", "goal_add"):
        ru, uz = _text(d.get("text_ru"), 2, 80), _text(d.get("text_uz"), 2, 80)
        if ru is None or uz is None:
            _bad("Нужен текст по-русски и по-узбекски, от 2 до 80 знаков.")
        if op == "phrase_add":
            sort = (con.execute("SELECT max(sort) FROM phrases").fetchone()[0] or 0) + 10
            con.execute("INSERT INTO phrases (sort, text_ru, text_uz) VALUES (?, ?, ?)", (sort, ru, uz))
        else:
            subjects = d.get("subjects") or "*"
            if subjects != "*" and not all(repo.subject(con, s) for s in str(subjects).split(",")):
                _bad("Неизвестный предмет.")
            sort = (con.execute("SELECT max(sort) FROM goals").fetchone()[0] or 0) + 10
            con.execute("INSERT INTO goals (subjects, sort, text_ru, text_uz) VALUES (?, ?, ?, ?)", (subjects, sort, ru, uz))
        repo.audit(con, actor, op, "")
        return Done(True, "Добавлено.")

    if op in ("phrase_edit", "goal_edit"):
        table = "phrases" if op == "phrase_edit" else "goals"
        row = con.execute(f"SELECT * FROM {table} WHERE id = ?", (d.get("id"),)).fetchone() if _ints(d.get("id")) else None
        if row is None:
            _bad("Не найдено.")
        if "active" in d:
            if d["active"] not in (0, 1) or isinstance(d["active"], bool):
                _bad("Данные повреждены.")
            con.execute(f"UPDATE {table} SET active = ? WHERE id = ?", (d["active"], row["id"]))
        for lang in ("ru", "uz"):
            if f"text_{lang}" in d:
                text = _text(d[f"text_{lang}"], 2, 80) or _bad("Текст — от 2 до 80 знаков.")
                con.execute(f"UPDATE {table} SET text_{lang} = ? WHERE id = ?", (text, row["id"]))
        repo.audit(con, actor, op, f"{table}:{row['id']}")
        return Done(True, "Сохранено.")

    if op == "manager":
        if not real_owner:
            _bad("Назначить менеджера может только владелец.")
        tg = d.get("tg")
        if tg in (0, None):
            repo.set_manager(con, actor, None)
            return Done(True, "Менеджер снят.")
        name = _text(d.get("name"), 2, 60)
        if not _ints(tg) or tg < 1000 or name is None:
            _bad("Нужны Telegram ID (только цифры) и имя менеджера.")
        if tg == conf.owner_id:
            _bad("Это ваш собственный ID.")
        if repo.teacher_by_tg(con, tg):
            _bad("Этот человек уже учитель. Менеджер — отдельный человек.")
        if repo.student_by_tg(con, tg):
            _bad("К этому Telegram подключён кабинет ученика.")
        repo.set_manager(con, actor, tg, name)
        return Done(True, f"Менеджер — {name}.",
                    notify=[(tg, f"Здравствуйте, {name}. Вас назначили менеджером учебного центра. Нажмите /start.")])

    if op == "announce":
        if not conf.app_url:
            _bad("Сейчас приложение работает в режиме кнопок (туннель не запущен) — рассылать нечего.")
        return Done(True, "Рассылаю учителям и ученикам кнопку приложения — займёт около минуты.", after="announce")

    if op == "excel_template":
        return Done(True, "Шаблон Excel отправлен в чат с ботом.", after="excel_template")

    _bad("Неизвестное действие.")


__all__ = ["OPS", "Done", "apply", "payload", "schedule"]
