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

## Endpoints iniciales

- `GET /health`: devuelve `{"status":"ok"}`.
- `GET /tareas`: devuelve las tareas guardadas en memoria.
- `POST /tareas`: recibe `{"titulo":"...","estado":"..."}` y devuelve la tarea creada con HTTP 201.

Los datos se mantienen en memoria durante la vida del proceso y se reinician al reiniciarlo.

## Pruebas

```bash
python -m pytest -q
```

## Flujo de cambios

El scaffold inicial corresponde a `main`. Las funcionalidades posteriores se implementan en ramas `feature/...` y se proponen mediante pull request en borrador. La verificación smoke por el Agente Verificador se realiza después de la revisión estática y de las instrucciones de coordinación.
