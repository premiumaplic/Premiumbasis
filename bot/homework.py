"""Домашние задания: учитель задаёт группе, ученик отмечает «сделал» в своём кабинете.

Задание — короткий текст (до 300 знаков), срок и, по желанию, набор практики из учебного
контента (docs/content). Ученики, подключённые к боту, получают сообщение о новом задании.
"""

import re
from datetime import date

TEXT_MAX = 300
ACTIVE_MAX = 12          # открытых заданий на группу
QUIZ_RE = re.compile(r"^[a-z]{2,4}/[a-z0-9-]{1,12}/\d{1,2}$")


def clean_text(value) -> str | None:
    if not isinstance(value, str):
        return None
    text = " ".join(value.split())
    return text if 0 < len(text) <= TEXT_MAX else None


def add(con, actor: int, group_id: int, text: str, due: date | None, quiz: str | None) -> int:
    from bot import repo
    cur = con.execute("INSERT INTO homework (group_id, text, due_date, quiz, created_by) VALUES (?, ?, ?, ?, ?)",
                      (group_id, text, due.isoformat() if due else None, quiz, actor))
    repo.audit(con, actor, "homework_add", f"group:{group_id}", f"hw={cur.lastrowid}")
    return cur.lastrowid


def get(con, hw_id: int):
    return con.execute("SELECT * FROM homework WHERE id = ?", (hw_id,)).fetchone()


def close(con, actor: int, hw_id: int) -> bool:
    from bot import repo
    cur = con.execute("UPDATE homework SET active = 0 WHERE id = ? AND active = 1", (hw_id,))
    if cur.rowcount:
        repo.audit(con, actor, "homework_close", f"hw:{hw_id}")
    return cur.rowcount > 0


def active_count(con, group_id: int) -> int:
    return con.execute("SELECT count(*) FROM homework WHERE group_id = ? AND active = 1", (group_id,)).fetchone()[0]


def for_group(con, group_id: int) -> list[dict]:
    """Открытые задания группы, новые сверху, и сколько учеников (из записанных сейчас) отметили «сделал»."""
    rows = con.execute(
        "SELECT h.*, (SELECT count(*) FROM homework_done d JOIN enrollments e ON e.student_id = d.student_id "
        "  AND e.group_id = h.group_id AND e.date_to IS NULL WHERE d.homework_id = h.id) AS done "
        "FROM homework h WHERE h.group_id = ? AND h.active = 1 ORDER BY h.id DESC", (group_id,)).fetchall()
    return [dict(r) for r in rows]


def done_ids(con, hw_id: int) -> set[int]:
    return {r[0] for r in con.execute("SELECT student_id FROM homework_done WHERE homework_id = ?", (hw_id,))}


def for_student(con, student_id: int, group_ids: list[int]) -> list[dict]:
    """Открытые задания групп ученика с отметкой, сделал ли он."""
    if not group_ids:
        return []
    marks = ",".join("?" * len(group_ids))
    rows = con.execute(
        f"SELECT h.*, d.done_at FROM homework h LEFT JOIN homework_done d ON d.homework_id = h.id "
        f"AND d.student_id = ? WHERE h.active = 1 AND h.group_id IN ({marks}) ORDER BY h.id DESC",
        [student_id, *group_ids]).fetchall()
    return [dict(r) for r in rows]


def set_done(con, student_id: int, hw_id: int, done: bool) -> bool:
    """True — отметка изменилась."""
    if done:
        cur = con.execute("INSERT OR IGNORE INTO homework_done (homework_id, student_id) VALUES (?, ?)",
                          (hw_id, student_id))
    else:
        cur = con.execute("DELETE FROM homework_done WHERE homework_id = ? AND student_id = ?", (hw_id, student_id))
    return cur.rowcount > 0
