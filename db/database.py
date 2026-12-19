import sqlite3
from contextlib import closing
from pathlib import Path

import config
from db import queries


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with closing(_connect()) as conn, conn:
        conn.execute(queries.CREATE_USERS_TABLE)
        conn.execute(queries.CREATE_TASKS_TABLE)


def register_user(telegram_id: int, first_name: str) -> None:
    with closing(_connect()) as conn, conn:
        conn.execute(queries.INSERT_USER, (telegram_id, first_name))
        conn.execute(queries.UPDATE_USER_NAME, (first_name, telegram_id))


def add_task(telegram_id: int, title: str) -> bool:
    with closing(_connect()) as conn, conn:
        cur = conn.execute(queries.INSERT_TASK, (title, telegram_id))
        return cur.rowcount > 0


def get_tasks(telegram_id: int) -> list[sqlite3.Row]:
    with closing(_connect()) as conn, conn:
        return conn.execute(queries.SELECT_TASKS, (telegram_id,)).fetchall()


def get_task(telegram_id: int, num: int):
    with closing(_connect()) as conn, conn:
        return conn.execute(queries.SELECT_TASK_BY_NUM, (telegram_id, num)).fetchone()


def mark_done(telegram_id: int, num: int) -> bool:
    with closing(_connect()) as conn, conn:
        cur = conn.execute(queries.UPDATE_TASK_DONE, (num, telegram_id))
        return cur.rowcount > 0


def delete_task(telegram_id: int, num: int) -> bool:
    with closing(_connect()) as conn, conn:
        cur = conn.execute(queries.DELETE_TASK, (num, telegram_id))
        return cur.rowcount > 0


def get_stats(telegram_id: int) -> dict:
    with closing(_connect()) as conn, conn:
        rows = conn.execute(queries.SELECT_STATS, (telegram_id,)).fetchall()
    done = sum(r["cnt"] for r in rows if r["is_done"] == 1)
    not_done = sum(r["cnt"] for r in rows if r["is_done"] == 0)
    return {"total": done + not_done, "done": done, "not_done": not_done}
