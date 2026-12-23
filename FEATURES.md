# Cue_Code — mapa inicial de funcionalidades

Este archivo es la fuente inicial de alcance del MVP. El proyecto parte desde cero; `proyecto-prueba` es únicamente un entorno sandbox de verificación y no se reutiliza ni publica como contenido de Cue_Code.

## F1 — Health check
- `GET /health` responde HTTP 200 con JSON que indica estado saludable.

## F2 — Listado de tareas
- `GET /tareas` responde HTTP 200 con una colección JSON de tareas almacenadas en SQLite.
- El listado conserva las tareas después de reiniciar el proceso.
- El query param opcional `estado` filtra el listado; sin él se devuelven todas las tareas.
- Los únicos valores aceptados para `estado` son `pendiente`, `en_progreso` y `completada`; otro valor devuelve HTTP 422 con el formato de errores de validación de FastAPI.

## F3 — Alta de tareas
- `POST /tareas` acepta un JSON con `titulo` y `estado` no vacíos.
- `estado` debe ser uno de `pendiente`, `en_progreso` o `completada`; los demás valores se rechazan.
- Una solicitud válida guarda la tarea en SQLite y devuelve HTTP 201 con la tarea creada.
- Una solicitud inválida devuelve HTTP 422 mediante la validación de FastAPI.

## F4 — Persistencia SQLite
- La aplicación crea automáticamente el archivo de base de datos y la tabla `tareas` si no existen.
- Por defecto, el archivo es `tareas.db` en la carpeta raíz del proyecto.
- `CUE_CODE_DB_PATH` permite elegir una ruta absoluta o relativa a la raíz del proyecto.
- Las tareas sobreviven a la detención y al reinicio del proceso; los IDs no se reutilizan al borrar tareas.
- Las pruebas seleccionan una ruta SQLite temporal por caso y no alteran la base predeterminada.

## F5 — Pruebas básicas
- Hay pruebas automatizadas para salud, listado, filtro de estado, creación, consulta individual, actualización parcial, borrado y validaciones 404/422.
- Una prueba crea una tarea, construye otra instancia de la aplicación y confirma la persistencia en el listado y el GET individual.
- Cada prueba usa un archivo SQLite aislado bajo el directorio temporal de pytest.
- El comando de ejecución, la configuración de la base y la receta smoke se documentan en README.md.

## F6 — Base de proyecto
- La rama inicial `main` contiene `README.md`, `.gitignore`, `FEATURES.md`, código base y pruebas.
- El scaffold inicial puede integrarse directamente en `main`; cambios funcionales posteriores se desarrollan en ramas `feature/...` y se proponen mediante PR en borrador.

## F7 — Consulta de una tarea por ID
- `GET /tareas/{id}` devuelve HTTP 200 y la tarea cuando existe.
- Si el ID no existe, devuelve HTTP 404 con el JSON estable `{"detail":"Tarea no encontrada"}`.
- Hay pruebas automatizadas para ambos resultados.

## F8 — Actualización parcial de una tarea por ID
- `PATCH /tareas/{id}` actualiza uno o ambos campos: `titulo` y/o `estado`; los demás conservan su valor.
- `estado` debe ser uno de `pendiente`, `en_progreso` y `completada`, igual que en POST y en el filtro de GET. Los demás valores se rechazan.
- `titulo` debe ser texto no vacío después de quitar espacios.
- El cuerpo vacío, valores nulos, campos desconocidos y valores vacíos o solo de espacios se rechazan con HTTP 422 y el formato de errores de validación de FastAPI.
- Si el ID no existe, devuelve HTTP 404 con el JSON estable `{"detail":"Tarea no encontrada"}`.
- Hay pruebas automatizadas para actualizaciones parciales, 404 y validación de payload.

## F9 — Eliminación de una tarea por ID
- `DELETE /tareas/{id}` elimina la tarea existente y responde HTTP 204 sin cuerpo.
- Si el ID no existe, responde HTTP 404 con el JSON estable `{"detail":"Tarea no encontrada"}`.
- Un segundo DELETE sobre el mismo ID responde HTTP 404 con el mismo cuerpo JSON.
- Los IDs asignados a nuevas tareas no se reutilizan después de borrar una tarea.
- Hay pruebas automatizadas para el borrado exitoso, 404, el segundo borrado y la unicidad de IDs tras eliminar.
- La receta smoke de README.md verifica el DELETE y comprueba que el GET individual devuelve 404 y que el listado ya no incluye la tarea.

## F10 — Integración continua con GitHub Actions
- `.github/workflows/ci.yml` ejecuta la suite completa de pytest en cada push a `main` y en cada pull request dirigido a `main`.
- El job usa una matriz con Python 3.10 y 3.12, instala las dependencias de `requirements.txt`, ejecuta `python -m pip check` y luego `python -m pytest -q`.
- En Python 3.10, los marcadores de `requirements.txt` seleccionan FastAPI/Starlette/httpx compatibles y fijan AnyIO por debajo de 4.15; en Python 3.11 o posterior seleccionan `httpx2`.
- La prueba de compatibilidad falla específicamente si importar `TestClient` emite la advertencia de Starlette sobre el fallback de httpx; advertencias ajenas a ese caso no provocan fallo.
- Un fallo de pruebas hace fallar el job; el resultado y el registro se consultan en los checks del pull request o commit.
- Estado del diagnóstico (ciclo #9): el run `51243620127` del workflow CI y una sonda temporal mínima en `ubuntu-latest` (run `51248768841`, un solo `echo`, sin checkout ni dependencias) terminaron ambos en `startup_failure` antes de crear jobs/check-runs. No se identificó causa raíz ni ajuste del repositorio que la corrija; detalles y siguiente paso están en `HANDOFF.md`.

## Fuera de alcance del scaffold
- No copiar, publicar ni reutilizar el contenido de `proyecto-prueba`.
- No implementar usuarios ni autenticación.
- La verificación smoke de los endpoints corresponde al Agente Verificador después de la aprobación del Revisor y de las instrucciones de coordinación.
