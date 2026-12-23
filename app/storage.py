from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from threading import Lock
from typing import Iterator


class TaskRepository:
    """SQLite storage for tasks, initialized on app startup or first use."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self._initialized = False
        self._initialization_lock = Lock()

    def initialize(self) -> None:
        with self._initialization_lock:
            if self._initialized:
                return

            self.database_path.parent.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(str(self.database_path), timeout=30)
            try:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS tareas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        titulo TEXT NOT NULL CHECK (length(trim(titulo)) > 0),
                        estado TEXT NOT NULL CHECK (
                            estado IN ('pendiente', 'en_progreso', 'completada')
                        )
                    )
                    """
                )
                connection.commit()
            finally:
                connection.close()

            self._initialized = True

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        self.initialize()
        connection = sqlite3.connect(str(self.database_path), timeout=30)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _to_task(row: sqlite3.Row) -> dict[str, int | str]:
        return {
            "id": row["id"],
            "titulo": row["titulo"],
            "estado": row["estado"],
        }

    def list_tasks(self, estado: str | None = None) -> list[dict[str, int | str]]:
        with self._connection() as connection:
            if estado is None:
                rows = connection.execute(
                    "SELECT id, titulo, estado FROM tareas ORDER BY id"
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT id, titulo, estado FROM tareas WHERE estado = ? ORDER BY id",
                    (estado,),
                ).fetchall()
            return [self._to_task(row) for row in rows]

    def get_task(self, task_id: int) -> dict[str, int | str] | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT id, titulo, estado FROM tareas WHERE id = ?",
                (task_id,),
            ).fetchone()
            return self._to_task(row) if row is not None else None

    def create_task(self, titulo: str, estado: str) -> dict[str, int | str]:
        with self._connection() as connection:
            cursor = connection.execute(
                "INSERT INTO tareas (titulo, estado) VALUES (?, ?)",
                (titulo, estado),
            )
            row = connection.execute(
                "SELECT id, titulo, estado FROM tareas WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
            if row is None:
                raise RuntimeError("No se pudo leer la tarea recién creada")
            return self._to_task(row)

    def update_task(
        self, task_id: int, changes: dict[str, str]
    ) -> dict[str, int | str] | None:
        assignments: list[str] = []
        values: list[str | int] = []
        for field in ("titulo", "estado"):
            if field in changes:
                assignments.append(f"{field} = ?")
                values.append(changes[field])

        if not assignments:
            return self.get_task(task_id)

        with self._connection() as connection:
            cursor = connection.execute(
                f"UPDATE tareas SET {', '.join(assignments)} WHERE id = ?",
                (*values, task_id),
            )
            if cursor.rowcount == 0:
                return None
            row = connection.execute(
                "SELECT id, titulo, estado FROM tareas WHERE id = ?",
                (task_id,),
            ).fetchone()
            return self._to_task(row) if row is not None else None

    def delete_task(self, task_id: int) -> bool:
        with self._connection() as connection:
            cursor = connection.execute("DELETE FROM tareas WHERE id = ?", (task_id,))
            return cursor.rowcount > 0
