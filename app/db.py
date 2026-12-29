"""Task storage: PostgreSQL when DATABASE_URL is set, memory otherwise."""

from itertools import count

import psycopg
from psycopg.rows import dict_row

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id    serial  PRIMARY KEY,
    title text    NOT NULL,
    done  boolean NOT NULL DEFAULT false
)
"""


class MemoryStore:
    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._ids = count(1)

    def list(self, done: bool | None = None) -> list[dict]:
        tasks = list(self._tasks.values())
        return tasks if done is None else [t for t in tasks if t["done"] is done]

    def get(self, task_id: int) -> dict | None:
        return self._tasks.get(task_id)

    def create(self, title: str) -> dict:
        task = {"id": next(self._ids), "title": title, "done": False}
        self._tasks[task["id"]] = task
        return task

    def complete(self, task_id: int) -> dict | None:
        task = self._tasks.get(task_id)
        if task is not None:
            task["done"] = True
        return task

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def reset(self) -> None:
        self._tasks.clear()
        self._ids = count(1)


class PostgresStore:
    def __init__(self, url: str) -> None:
        self._url = url
        with psycopg.connect(url) as conn:  # one transaction, commits on exit
            # workers start in parallel: create the schema one at a time
            conn.execute("SELECT pg_advisory_xact_lock(1)")
            conn.execute(SCHEMA)

    def _connect(self) -> psycopg.Connection:
        return psycopg.connect(self._url, row_factory=dict_row)

    def list(self, done: bool | None = None) -> list[dict]:
        with self._connect() as conn:
            if done is None:
                return conn.execute(
                    "SELECT id, title, done FROM tasks ORDER BY id"
                ).fetchall()
            return conn.execute(
                "SELECT id, title, done FROM tasks WHERE done = %s ORDER BY id",
                (done,),
            ).fetchall()

    def get(self, task_id: int) -> dict | None:
        with self._connect() as conn:
            return conn.execute(
                "SELECT id, title, done FROM tasks WHERE id = %s", (task_id,)
            ).fetchone()

    def create(self, title: str) -> dict:
        with self._connect() as conn:
            return conn.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
                (title,),
            ).fetchone()

    def complete(self, task_id: int) -> dict | None:
        with self._connect() as conn:
            return conn.execute(
                "UPDATE tasks SET done = true WHERE id = %s "
                "RETURNING id, title, done",
                (task_id,),
            ).fetchone()

    def delete(self, task_id: int) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,)
            ).fetchone()
            return row is not None

    def reset(self) -> None:
        with self._connect() as conn:
            conn.execute("TRUNCATE tasks RESTART IDENTITY")


def make_store(url: str | None) -> MemoryStore | PostgresStore:
    return PostgresStore(url) if url else MemoryStore()
