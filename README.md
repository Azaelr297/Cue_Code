# Cue_Code

API mínima para tareas de proyectos de código, construida desde cero con Python y FastAPI. El alcance del MVP está descrito en [FEATURES.md](FEATURES.md); no se reutiliza contenido de `proyecto-prueba`, que permanece como entorno sandbox de verificación.

## Requisitos

Python 3.10 o posterior. `requirements.txt` elige dependencias compatibles con la versión: en Python 3.10 usa FastAPI/Starlette/httpx compatibles y limita AnyIO a `<4.15`; en Python 3.11 o posterior usa `httpx2`, que requiere Python 3.11+. SQLite se usa mediante el módulo estándar de Python; no requiere una dependencia adicional.

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

La API queda disponible en `http://127.0.0.1:8000`. Documentación interactiva: `http://127.0.0.1:8000/docs`.

## Persistencia SQLite

La aplicación guarda las tareas en `tareas.db`, en la carpeta raíz del proyecto. Al iniciar la aplicación crea automáticamente la base y la tabla `tareas` si todavía no existen. El archivo se conserva al detener y volver a iniciar el servidor.

Para usar otra ubicación, configura `CUE_CODE_DB_PATH` antes de iniciar Uvicorn. Acepta una ruta absoluta o una ruta relativa a la carpeta del proyecto:

```bash
CUE_CODE_DB_PATH=/tmp/cue-code/tareas.db uvicorn app.main:app --reload
```

La variable se lee cuando se crea la aplicación. Para comenzar desde cero con la base predeterminada, detén el servidor y elimina `tareas.db` (y, si existen, sus archivos auxiliares `tareas.db-wal`, `tareas.db-shm` y `tareas.db-journal`). No elimines la base si necesitas conservar las tareas.

## Endpoints

- `GET /health`: devuelve `{"status":"ok"}` con HTTP 200.
- `GET /tareas`: devuelve todas las tareas guardadas en SQLite con HTTP 200. Acepta el query param opcional `estado` para filtrar por `pendiente`, `en_progreso` o `completada`; otro valor responde HTTP 422.
- `GET /tareas/{id}`: devuelve la tarea solicitada con HTTP 200; si no existe, responde HTTP 404 con `{"detail":"Tarea no encontrada"}`.
- `POST /tareas`: recibe `{"titulo":"...","estado":"..."}` y devuelve la tarea creada con HTTP 201. `estado` debe ser `pendiente`, `en_progreso` o `completada`; otro valor responde HTTP 422.
- `PATCH /tareas/{id}`: acepta uno o ambos campos de la tarea, por ejemplo `{"titulo":"..."}` o `{"estado":"en_progreso"}`. Los campos omitidos no cambian. `estado` debe ser `pendiente`, `en_progreso` o `completada`; valores no permitidos y cuerpos inválidos responden HTTP 422.
- `DELETE /tareas/{id}`: elimina la tarea y responde HTTP 204 sin cuerpo. Si no existe —también en un segundo borrado— responde HTTP 404 con `{"detail":"Tarea no encontrada"}`.

Los IDs son incrementales y no se reutilizan después de borrar una tarea.

## Pruebas automatizadas

```bash
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
```

Cada prueba configura `CUE_CODE_DB_PATH` con un archivo propio bajo el directorio temporal de pytest. Por eso las pruebas no escriben ni borran tareas de `tareas.db`; pytest limpia los archivos aislados al terminar. La prueba de persistencia usa una ruta temporal compartida por dos instancias de la aplicación para confirmar que la tarea sobrevive al reinicio. La prueba de compatibilidad captura las advertencias al importar `TestClient` y falla solo ante la advertencia de Starlette que indica el fallback de `httpx`; otras advertencias de dependencias no relacionadas no hacen fallar esa prueba.

## Integración continua

Cada pull request dirigido a `main` ejecuta en GitHub Actions una matriz con Python 3.10 y 3.12; conserva 3.12 y valida también el soporte declarado para 3.10. En cada versión, CI instala `requirements.txt`, ejecuta `python -m pip check` y `python -m pytest -q`; el flujo también corre en cada push a `main`. Para reproducir la matriz localmente, crea un entorno virtual limpio con cada versión de Python y ejecuta los comandos del apartado de pruebas. Para consultar el resultado remoto, abre el pull request y revisa **Checks**.

Si GitHub muestra `startup_failure` y no crea jobs ni check-runs, ese run no llegó a ejecutar `pip` o `pytest`; la receta local no diagnostica la causa interna de arranque. Registra el run y la suite, confirma que la configuración visible de Actions permite el workflow y solicita a GitHub Support que identifique la razón interna antes de cambiar código o configuración. El estado específico de este incidente está en [HANDOFF.md](HANDOFF.md).

## Verificación smoke en vivo

Usa una base temporal para que el smoke no lea ni modifique la base de desarrollo. En una terminal, crea un directorio temporal, imprime la ruta y lanza el servidor con esa base. Guarda la ruta impresa: la misma debe usarse en ambos lanzamientos.

```bash
DB_DIR="$(mktemp -d /tmp/cue-code-smoke.XXXXXX)"
DB_FILE="$DB_DIR/tareas.db"
printf 'CUE_CODE_DB_PATH=%s\n' "$DB_FILE"
CUE_CODE_DB_PATH="$DB_FILE" uvicorn app.main:app --port 8000
```

En otra terminal, configura exactamente el `CUE_CODE_DB_PATH` impreso. Sobre el primer lanzamiento, verifica las respuestas indicadas y conserva la tarea pendiente para probar el reinicio:

```bash
export CUE_CODE_DB_PATH='/tmp/cue-code-smoke.XXXXXX/tareas.db' # reemplaza por la ruta impresa
curl -i http://127.0.0.1:8000/health                         # 200
curl -i http://127.0.0.1:8000/tareas                         # 200, [] al inicio
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Persistir tras reinicio","estado":"pendiente"}' # 201; guarda su ID
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Filtro de regresión","estado":"en_progreso"}' # 201
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Tarea completada","estado":"completada"}' # 201
curl -i -X POST http://127.0.0.1:8000/tareas \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Estado inválido","estado":"en progreso"}' # 422
curl -i http://127.0.0.1:8000/tareas                         # 200, las tres tareas
curl -i 'http://127.0.0.1:8000/tareas?estado=en_progreso'   # 200, solo la coincidencia
curl -i 'http://127.0.0.1:8000/tareas?estado=en%20progreso' # 422
curl -i http://127.0.0.1:8000/tareas/1                      # 200, tarea pendiente
curl -i -X PATCH http://127.0.0.1:8000/tareas/1 \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Título actualizado"}'                    # 200
curl -i -X PATCH http://127.0.0.1:8000/tareas/1 \
  -H 'Content-Type: application/json' \
  -d '{"estado":"en progreso"}'                           # 422
curl -i http://127.0.0.1:8000/tareas/999999                  # 404, JSON estable
curl -i -X PATCH http://127.0.0.1:8000/tareas/999999 \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"No existe"}'                              # 404, JSON estable
curl -i -X PATCH http://127.0.0.1:8000/tareas/1 \
  -H 'Content-Type: application/json' -d '{}'                # 422
curl -i -X DELETE http://127.0.0.1:8000/tareas/3             # 204, cuerpo vacío
curl -i http://127.0.0.1:8000/tareas/3                      # 404
curl -i -X DELETE http://127.0.0.1:8000/tareas/3             # 404, segundo borrado
curl -i http://127.0.0.1:8000/tareas                         # 200, tareas 1 y 2
```

Detén el servidor con `Ctrl-C` y espera a que termine el proceso. Ese cleanup detiene la instancia, pero **no borres el archivo SQLite**. Vuelve a lanzar el servidor con la misma ruta:

```bash
CUE_CODE_DB_PATH='/tmp/cue-code-smoke.XXXXXX/tareas.db' uvicorn app.main:app --port 8000
```

Reemplaza la ruta de ejemplo por el valor impreso en el primer lanzamiento. Confirma que el listado y el GET individual conservan la tarea creada y su título actualizado:

```bash
curl -i http://127.0.0.1:8000/tareas                         # 200, tareas 1 y 2 aún existen
curl -i http://127.0.0.1:8000/tareas/1                      # 200, título actualizado y estado pendiente
```

Al terminar, detén el servidor. Solo después, limpia el directorio temporal creado para este smoke (no la base predeterminada):

```bash
rm -f "$DB_FILE" "$DB_FILE-wal" "$DB_FILE-shm" "$DB_FILE-journal"
rmdir "$DB_DIR"
```

## Flujo de cambios

El scaffold inicial corresponde a `main`. Las funcionalidades posteriores se implementan en ramas `feature/...` y se proponen mediante pull request en borrador. La revisión estática precede a la verificación smoke en vivo; el merge requiere aprobación explícita del propietario.
