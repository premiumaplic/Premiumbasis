-- Версия 3: вопросы недели по станциям, менеджер центра, кабинет ученика в боте,
-- домашние задания и практика (тесты ученика).

-- ---------------------------------------------------------------- вопросы недели по станциям
-- min_sort — с какой станции вопрос появляется в отчёте (сравнивается с stages.sort станции группы),
-- req_sort — с какой станции вопрос обязательный (до неё его можно пропустить).
-- NULL — без ограничения. У группы без станции (арабский, русский, корейский) ограничения не действуют.
ALTER TABLE questions ADD COLUMN min_sort INTEGER;
ALTER TABLE questions ADD COLUMN req_sort INTEGER;

-- Учитель каждую неделю отвечает на три главных вопроса: домашнее задание, слова, грамматика.
-- «Работа на уроке» и «Дисциплина» выключены (включить снова: меню → Тексты → Вопросы недели).
UPDATE questions SET active = 0 WHERE code IN ('classwork', 'discipline');
UPDATE questions SET optional = 0, min_sort = NULL, req_sort = NULL WHERE code IN ('homework', 'words', 'grammar');
-- Говорение — уже с Roundup 1 (sort 20), но до B2 его можно пропустить; с B2 (sort 90) — обязательно.
UPDATE questions SET optional = 1, min_sort = 20, req_sort = 90 WHERE code = 'speaking';
-- Аудирование — с A2 (sort 70); чтение и письмо — с B1 (sort 80). С этих станций — обязательно.
UPDATE questions SET optional = 1, min_sort = 70, req_sort = 70 WHERE code = 'listening';
UPDATE questions SET optional = 1, min_sort = 80, req_sort = 80 WHERE code IN ('reading', 'writing');

-- ---------------------------------------------------------------- ученик в боте
-- Ученик подключается по одноразовой ссылке-приглашению (t.me/<бот>?start=s_<код>).
-- В базе — только Telegram ID; ни телефона, ни имени аккаунта.
ALTER TABLE students ADD COLUMN tg_id INTEGER;
ALTER TABLE students ADD COLUMN invite_code TEXT;
ALTER TABLE students ADD COLUMN invite_at TEXT;
ALTER TABLE students ADD COLUMN linked_at TEXT;
CREATE UNIQUE INDEX students_tg ON students(tg_id) WHERE tg_id IS NOT NULL;
CREATE UNIQUE INDEX students_invite ON students(invite_code) WHERE invite_code IS NOT NULL;

-- ---------------------------------------------------------------- домашние задания
CREATE TABLE homework (
    id         INTEGER PRIMARY KEY,
    group_id   INTEGER NOT NULL REFERENCES groups(id),
    text       TEXT NOT NULL,
    due_date   TEXT,                       -- к какому дню (ГГГГ-ММ-ДД), может быть пустым
    quiz       TEXT,                       -- набор практики к заданию, например en/a1/3
    created_by INTEGER NOT NULL,           -- Telegram ID учителя
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    active     INTEGER NOT NULL DEFAULT 1  -- 0 — учитель закрыл задание
);
CREATE INDEX homework_group ON homework(group_id, active);

CREATE TABLE homework_done (
    homework_id INTEGER NOT NULL REFERENCES homework(id),
    student_id  INTEGER NOT NULL REFERENCES students(id),
    done_at     TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (homework_id, student_id)
);

-- ---------------------------------------------------------------- практика ученика
-- Один пройденный урок теста. Очки считает бот, а не страница (с дневным пределом).
CREATE TABLE practice (
    id         INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    subject    TEXT NOT NULL,
    set_code   TEXT NOT NULL,
    total      INTEGER NOT NULL,
    correct    INTEGER NOT NULL,
    xp         INTEGER NOT NULL,
    day        TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX practice_student ON practice(student_id, day);

-- ---------------------------------------------------------------- настройки
-- Менеджер центра (один): Telegram ID и имя. Права — как у владельца, кроме назначения менеджера.
INSERT OR IGNORE INTO settings (key, value) VALUES ('manager_tg_id', '');
INSERT OR IGNORE INTO settings (key, value) VALUES ('manager_name', '');
-- Кабинет ученика: 1 — ученики могут подключаться по приглашениям
INSERT OR IGNORE INTO settings (key, value) VALUES ('students_app_on', '1');
-- Сколько очков практики ученик может получить за день
INSERT OR IGNORE INTO settings (key, value) VALUES ('xp_daily_cap', '150');
-- Имя бота в Telegram (бот записывает сам при запуске) — для ссылок-приглашений
INSERT OR IGNORE INTO settings (key, value) VALUES ('bot_username', '');
