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


def test_get_task_returns_existing_task() -> None:
    client = make_client()
    created = client.post("/tareas", json={"titulo": "Revisar API", "estado": "pendiente"})

    response = client.get(f"/tareas/{created.json()['id']}")

    assert response.status_code == 200
    assert response.json() == created.json()


def test_get_missing_task_returns_consistent_json_404() -> None:
    response = make_client().get("/tareas/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Tarea no encontrada"}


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


def test_create_task_rejects_blank_estado() -> None:
    response = make_client().post("/tareas", json={"titulo": "Revisar API", "estado": "   "})

    assert response.status_code == 422


def test_create_task_rejects_missing_required_fields() -> None:
    response = make_client().post("/tareas", json={})

    assert response.status_code == 422
    missing_fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert missing_fields == {"titulo", "estado"}
