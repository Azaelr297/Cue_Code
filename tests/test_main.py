import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def make_client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture(autouse=True)
def isolate_database(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CUE_CODE_DB_PATH", str(tmp_path / "tareas.sqlite3"))


def test_health_returns_ok() -> None:
    response = make_client().get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_tasks_starts_empty() -> None:
    response = make_client().get("/tareas")

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_without_filter_returns_all_states() -> None:
    client = make_client()
    for estado in ("pendiente", "en_progreso", "completada"):
        response = client.post(
            "/tareas", json={"titulo": f"Tarea {estado}", "estado": estado}
        )
        assert response.status_code == 201

    response = client.get("/tareas")

    assert response.status_code == 200
    assert {task["estado"] for task in response.json()} == {
        "pendiente",
        "en_progreso",
        "completada",
    }
    assert len(response.json()) == 3


def test_list_tasks_filters_by_estado() -> None:
    client = make_client()
    client.post("/tareas", json={"titulo": "Pendiente", "estado": "pendiente"})
    matching = client.post(
        "/tareas", json={"titulo": "En progreso", "estado": "en_progreso"}
    ).json()
    client.post("/tareas", json={"titulo": "Completada", "estado": "completada"})

    response = client.get("/tareas", params={"estado": "en_progreso"})

    assert response.status_code == 200
    assert response.json() == [matching]


def test_list_tasks_rejects_invalid_estado_filter() -> None:
    response = make_client().get("/tareas", params={"estado": "en progreso"})

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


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


def test_tasks_persist_after_recreating_app(tmp_path) -> None:
    database_path = tmp_path / "persistencia.sqlite3"
    payload = {"titulo": "Persistir entre reinicios", "estado": "en_progreso"}

    with TestClient(create_app(db_path=database_path)) as first_client:
        created = first_client.post("/tareas", json=payload)
        assert created.status_code == 201

    with TestClient(create_app(db_path=database_path)) as restarted_client:
        assert restarted_client.get("/tareas").json() == [created.json()]
        task_id = created.json()["id"]
        persisted = restarted_client.get(f"/tareas/{task_id}")
        assert persisted.json() == created.json()


def test_create_task_rejects_blank_fields() -> None:
    response = make_client().post("/tareas", json={"titulo": "   ", "estado": "pendiente"})

    assert response.status_code == 422


def test_create_task_rejects_blank_estado() -> None:
    response = make_client().post("/tareas", json={"titulo": "Revisar API", "estado": "   "})

    assert response.status_code == 422


def test_create_task_rejects_invalid_estado() -> None:
    response = make_client().post(
        "/tareas", json={"titulo": "Revisar API", "estado": "en progreso"}
    )

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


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
        json={"estado": "en_progreso"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": created.json()["id"],
        "titulo": "Revisar API",
        "estado": "en_progreso",
    }


def test_patch_task_rejects_invalid_estado() -> None:
    client = make_client()
    created = client.post("/tareas", json={"titulo": "Revisar API", "estado": "pendiente"})

    response = client.patch(
        f"/tareas/{created.json()['id']}", json={"estado": "en progreso"}
    )

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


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
    title_schema = update_schema["properties"]["titulo"]
    assert title_schema["type"] == "string"
    assert "anyOf" not in title_schema

    state_schema = update_schema["properties"]["estado"]
    if "$ref" in state_schema:
        component_name = state_schema["$ref"].rsplit("/", maxsplit=1)[-1]
        state_schema = openapi["components"]["schemas"][component_name]
    assert state_schema["type"] == "string"
    assert "anyOf" not in state_schema
    assert state_schema["enum"] == [
        "pendiente",
        "en_progreso",
        "completada",
    ]
