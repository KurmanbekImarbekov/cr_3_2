"""Все SQL-запросы проекта находятся только в этом файле."""

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER NOT NULL UNIQUE,
    first_name  TEXT    NOT NULL
)
"""

CREATE_TASKS_TABLE = """
CREATE TABLE IF NOT EXISTS tasks (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    num     INTEGER NOT NULL,              -- порядковый номер задачи у пользователя
    title   TEXT    NOT NULL,
    is_done INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users (id),
    UNIQUE (user_id, num)
)
"""

# --- users ---
INSERT_USER = """
INSERT OR IGNORE INTO users (telegram_id, first_name) VALUES (?, ?)
"""

UPDATE_USER_NAME = """
UPDATE users SET first_name = ? WHERE telegram_id = ?
"""

# --- tasks ---
# Новый порядковый номер = максимальный номер пользователя + 1
INSERT_TASK = """
INSERT INTO tasks (user_id, num, title)
SELECT u.id,
       COALESCE((SELECT MAX(t.num) FROM tasks t WHERE t.user_id = u.id), 0) + 1,
       ?
FROM users u
WHERE u.telegram_id = ?
"""

# INNER JOIN: задачи + владелец
SELECT_TASKS = """
SELECT t.num, t.title, t.is_done
FROM tasks t
INNER JOIN users u ON u.id = t.user_id
WHERE u.telegram_id = ?
ORDER BY t.num
"""

SELECT_TASK_BY_NUM = """
SELECT t.id, t.num, t.title, t.is_done
FROM tasks t
INNER JOIN users u ON u.id = t.user_id
WHERE u.telegram_id = ? AND t.num = ?
"""

# Отметить выполненной (только если задача принадлежит этому пользователю)
UPDATE_TASK_DONE = """
UPDATE tasks
SET is_done = 1
WHERE num = ?
  AND user_id = (SELECT id FROM users WHERE telegram_id = ?)
"""

DELETE_TASK = """
DELETE FROM tasks
WHERE num = ?
  AND user_id = (SELECT id FROM users WHERE telegram_id = ?)
"""

# GROUP BY: количество задач по статусу
SELECT_STATS = """
SELECT t.is_done, COUNT(*) AS cnt
FROM tasks t
INNER JOIN users u ON u.id = t.user_id
WHERE u.telegram_id = ?
GROUP BY t.is_done
"""
