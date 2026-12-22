import pytest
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


def test_delete_task_returns_no_content_and_removes_task() -> None:
    client = make_client()
    created = client.post("/tareas", json={"titulo": "Borrar", "estado": "pendiente"})
    task_id = created.json()["id"]

    response = client.delete(f"/tareas/{task_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/tareas/{task_id}").status_code == 404
    assert client.get("/tareas").json() == []


def test_delete_missing_task_returns_consistent_json_404() -> None:
    response = make_client().delete("/tareas/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Tarea no encontrada"}


def test_second_delete_of_same_task_returns_consistent_json_404() -> None:
    client = make_client()
    created = client.post("/tareas", json={"titulo": "Borrar", "estado": "pendiente"})
    task_id = created.json()["id"]

    assert client.delete(f"/tareas/{task_id}").status_code == 204
    response = client.delete(f"/tareas/{task_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Tarea no encontrada"}


def test_create_after_delete_uses_a_new_id() -> None:
    client = make_client()
    first = client.post("/tareas", json={"titulo": "Primera", "estado": "pendiente"})
    client.delete(f"/tareas/{first.json()['id']}")

    second = client.post("/tareas", json={"titulo": "Segunda", "estado": "pendiente"})

    assert second.status_code == 201
    assert second.json()["id"] > first.json()["id"]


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


def test_patch_task_updates_only_title() -> None:
    client = make_client()
    created = client.post("/tareas", json={"titulo": "Revisar API", "estado": "pendiente"})

    response = client.patch(
        f"/tareas/{created.json()['id']}",
        json={"titulo": "Revisar API actualizada"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": created.json()["id"],
        "titulo": "Revisar API actualizada",
        "estado": "pendiente",
    }


def test_patch_task_updates_only_estado() -> None:
    client = make_client()
    created = client.post("/tareas", json={"titulo": "Revisar API", "estado": "pendiente"})

    response = client.patch(
        f"/tareas/{created.json()['id']}",
        json={"estado": "en progreso"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": created.json()["id"],
        "titulo": "Revisar API",
        "estado": "en progreso",
    }


def test_patch_missing_task_returns_consistent_json_404() -> None:
    response = make_client().patch("/tareas/999", json={"titulo": "Nueva"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Tarea no encontrada"}


@pytest.mark.parametrize(
    "payload",
    [{}, {"titulo": "   "}, {"estado": ""}, {"titulo": None}],
)
def test_patch_rejects_invalid_payload_with_422(payload: dict[str, object]) -> None:
    response = make_client().patch("/tareas/1", json=payload)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_patch_openapi_fields_are_optional_but_not_nullable() -> None:
    openapi = create_app().openapi()
    request_schema_ref = openapi["paths"]["/tareas/{id}"]["patch"]["requestBody"][
        "content"
    ]["application/json"]["schema"]["$ref"]
    schema_name = request_schema_ref.rsplit("/", maxsplit=1)[-1]
    update_schema = openapi["components"]["schemas"][schema_name]

    assert not {"titulo", "estado"}.intersection(update_schema.get("required", []))
    for field in ("titulo", "estado"):
        field_schema = update_schema["properties"][field]
        assert field_schema["type"] == "string"
        assert "anyOf" not in field_schema
