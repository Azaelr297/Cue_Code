from fastapi.testclient import TestClient

from app.main import create_app


def make_client() -> TestClient:
    return TestClient(create_app())


def test_health_returns_ok() -> None:
    response = make_client().get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_tasks_starts_empty() -> None:
    response = make_client().get("/tareas")

    assert response.status_code == 200
    assert response.json() == []


def test_create_task_returns_created_task() -> None:
    client = make_client()
    response = client.post("/tareas", json={"titulo": "Revisar API", "estado": "pendiente"})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "titulo": "Revisar API",
        "estado": "pendiente",
    }
    assert client.get("/tareas").json() == [response.json()]


def test_create_task_rejects_blank_fields() -> None:
    response = make_client().post("/tareas", json={"titulo": "   ", "estado": "pendiente"})

    assert response.status_code == 422
