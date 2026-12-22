from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator


class TaskCreate(BaseModel):
    titulo: str = Field(min_length=1)
    estado: str = Field(min_length=1)

    @field_validator("titulo", "estado")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo no puede estar vacío")
        return cleaned


class Task(TaskCreate):
    id: int


def create_app() -> FastAPI:
    app = FastAPI(title="Cue_Code API", version="0.1.0")
    tasks: list[Task] = []

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/tareas", response_model=list[Task])
    def list_tasks() -> list[Task]:
        return tasks

    @app.get("/tareas/{id}", response_model=Task)
    def get_task(id: int) -> Task:
        for task in tasks:
            if task.id == id:
                return task
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )

    @app.post("/tareas", response_model=Task, status_code=status.HTTP_201_CREATED)
    def create_task(task: TaskCreate) -> Task:
        created = Task(id=len(tasks) + 1, **task.model_dump())
        tasks.append(created)
        return created

    return app


app = create_app()
