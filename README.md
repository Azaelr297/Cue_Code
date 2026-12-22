# Cue_Code

API mínima para tareas de proyectos de código, construida desde cero con Python y FastAPI. El alcance del MVP está descrito en [FEATURES.md](FEATURES.md); no se reutiliza contenido de `proyecto-prueba`, que permanece como entorno sandbox de verificación.

## Requisitos

Python 3.10 o posterior.

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

La API queda disponible en `http://127.0.0.1:8000`. Documentación interactiva: `http://127.0.0.1:8000/docs`.

## Endpoints

- `GET /health`: devuelve `{"status":"ok"}`.
- `GET /tareas`: devuelve todas las tareas guardadas en memoria. Acepta el query param opcional `estado` para filtrar por `pendiente`, `en_progreso` o `completada`; otro valor responde HTTP 422.
- `GET /tareas/{id}`: devuelve la tarea solicitada; si no existe, responde HTTP 404 con `{"detail":"Tarea no encontrada"}`.
- `POST /tareas`: recibe `{"titulo":"...","estado":"..."}` y devuelve la tarea creada con HTTP 201. `estado` debe ser `pendiente`, `en_progreso` o `completada`; otro valor responde HTTP 422.
- `PATCH /tareas/{id}`: acepta uno o ambos campos de la tarea, por ejemplo `{"titulo":"..."}` o `{"estado":"en_progreso"}`. Los campos omitidos no cambian. `estado` debe ser `pendiente`, `en_progreso` o `completada`; valores no permitidos y cuerpos inválidos responden HTTP 422.
- `DELETE /tareas/{id}`: elimina la tarea y responde HTTP 204 sin cuerpo. Si no existe —también en un segundo borrado— responde HTTP 404 con `{"detail":"Tarea no encontrada"}`.

Los datos se mantienen en memoria durante la vida del proceso y se reinician al reiniciarlo.

## Pruebas

```bash
python -m pytest -q
```

## Verificación smoke manual

Reinicia la API para empezar con la lista en memoria vacía y corre estas solicitudes. Los GET de lista cubren ausencia de filtro, un filtro válido entre estados distintos (debe devolver solo la coincidencia) y un filtro inválido (HTTP 422). El POST y PATCH con estado inválido también deben responder HTTP 422; el PATCH inválido no debe cambiar la tarea. Los IDs inexistentes y el segundo DELETE deben responder HTTP 404 con el JSON indicado, el DELETE exitoso HTTP 204 sin cuerpo y el cuerpo vacío del PATCH HTTP 422. Tras borrar, comprueba que el GET individual devuelve 404 y el listado ya no contiene la tarea:

```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/tareas
curl -i 'http://127.0.0.1:8000/tareas?estado=en%20progreso'
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Verificación smoke","estado":"pendiente"}'
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Estado inválido","estado":"en progreso"}'
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Otra tarea","estado":"en_progreso"}'
curl -i http://127.0.0.1:8000/tareas
curl -i 'http://127.0.0.1:8000/tareas?estado=pendiente'
curl -i http://127.0.0.1:8000/tareas/1
curl -i -X PATCH http://127.0.0.1:8000/tareas/1 \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Verificación smoke actualizada"}'
curl -i -X PATCH http://127.0.0.1:8000/tareas/1 \
  -H 'Content-Type: application/json' \
  -d '{"estado":"en progreso"}'
curl -i http://127.0.0.1:8000/tareas/1
curl -i -X PATCH http://127.0.0.1:8000/tareas/999999 \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"No existe"}'
curl -i -X PATCH http://127.0.0.1:8000/tareas/1 \
  -H 'Content-Type: application/json' \
  -d '{}'
curl -i -X DELETE http://127.0.0.1:8000/tareas/1
curl -i http://127.0.0.1:8000/tareas/1
curl -i http://127.0.0.1:8000/tareas
curl -i -X DELETE http://127.0.0.1:8000/tareas/1
curl -i -X DELETE http://127.0.0.1:8000/tareas/999999
```

## Flujo de cambios

El scaffold inicial corresponde a `main`. Las funcionalidades posteriores se implementan en ramas `feature/...` y se proponen mediante pull request en borrador. La verificación smoke por el Agente Verificador se realiza después de la revisión estática y de las instrucciones de coordinación.
