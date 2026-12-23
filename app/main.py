import os
from contextlib import asynccontextmanager
from enum import Enum
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic.json_schema import SkipJsonSchema

from app.storage import TaskRepository


class TaskStatus(str, Enum):
    PENDIENTE = "pendiente"
    EN_PROGRESO = "en_progreso"
    COMPLETADA = "completada"


class TaskCreate(BaseModel):
    titulo: str = Field(min_length=1)
    estado: TaskStatus

    @field_validator("titulo")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo no puede estar vacío")
        return cleaned


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str | SkipJsonSchema[None] = Field(default=None)
    estado: TaskStatus | SkipJsonSchema[None] = Field(default=None)

    @field_validator("titulo")
    @classmethod
    def reject_whitespace_only(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo no puede estar vacío")
        return cleaned

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "TaskUpdate":
        if not self.model_fields_set:
            raise ValueError("Debe enviar al menos un campo para actualizar")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Los campos enviados no pueden ser nulos")
        return self


class Task(TaskCreate):
    id: int


def _database_path(db_path: str | Path | None) -> Path:
    project_root = Path(__file__).resolve().parent.parent
    if db_path is None:
        configured_path = os.environ.get("CUE_CODE_DB_PATH")
        db_path = configured_path if configured_path else project_root / "tareas.db"

    path = Path(db_path).expanduser()
    if not path.is_absolute():
        path = project_root / path
    return path


def create_app(db_path: str | Path | None = None) -> FastAPI:
    repository = TaskRepository(_database_path(db_path))

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        repository.initialize()
        yield

    app = FastAPI(title="Cue_Code API", version="0.1.0", lifespan=lifespan)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/tareas", response_model=list[Task])
    def list_tasks(estado: TaskStatus | None = None) -> list[Task]:
        value = estado.value if estado is not None else None
        return [Task(**task) for task in repository.list_tasks(value)]

    @app.get("/tareas/{id}", response_model=Task)
    def get_task(id: int) -> Task:
        task = repository.get_task(id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarea no encontrada",
            )
        return Task(**task)

    @app.patch("/tareas/{id}", response_model=Task)
    def update_task(id: int, changes: TaskUpdate) -> Task:
        updated_task = repository.update_task(
            id, changes.model_dump(mode="json", exclude_unset=True)
        )
        if updated_task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarea no encontrada",
            )
        return Task(**updated_task)

    @app.delete("/tareas/{id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_task(id: int) -> Response:
        if not repository.delete_task(id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarea no encontrada",
            )
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @app.post("/tareas", response_model=Task, status_code=status.HTTP_201_CREATED)
    def create_task(task: TaskCreate) -> Task:
        created = repository.create_task(task.titulo, task.estado.value)
        return Task(**created)

    return app


app = create_app()
