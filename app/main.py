from enum import Enum

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic.json_schema import SkipJsonSchema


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


def create_app() -> FastAPI:
    app = FastAPI(title="Cue_Code API", version="0.1.0")
    tasks: list[Task] = []
    next_task_id = 1

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/tareas", response_model=list[Task])
    def list_tasks(estado: TaskStatus | None = None) -> list[Task]:
        if estado is None:
            return tasks
        return [task for task in tasks if task.estado == estado]

    @app.get("/tareas/{id}", response_model=Task)
    def get_task(id: int) -> Task:
        for task in tasks:
            if task.id == id:
                return task
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )

    @app.patch("/tareas/{id}", response_model=Task)
    def update_task(id: int, changes: TaskUpdate) -> Task:
        for index, task in enumerate(tasks):
            if task.id == id:
                updated_task = task.model_copy(
                    update=changes.model_dump(exclude_unset=True)
                )
                tasks[index] = updated_task
                return updated_task
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )

    @app.delete("/tareas/{id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_task(id: int) -> Response:
        for index, task in enumerate(tasks):
            if task.id == id:
                del tasks[index]
                return Response(status_code=status.HTTP_204_NO_CONTENT)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )

    @app.post("/tareas", response_model=Task, status_code=status.HTTP_201_CREATED)
    def create_task(task: TaskCreate) -> Task:
        nonlocal next_task_id
        created = Task(id=next_task_id, **task.model_dump())
        next_task_id += 1
        tasks.append(created)
        return created

    return app


app = create_app()
