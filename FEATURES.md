# Cue_Code — mapa inicial de funcionalidades

Este archivo es la fuente inicial de alcance del MVP. El proyecto parte desde cero; `proyecto-prueba` es únicamente un entorno sandbox de verificación y no se reutiliza ni publica como contenido de Cue_Code.

## F1 — Health check
- `GET /health` responde HTTP 200 con JSON que indica estado saludable.

## F2 — Listado de tareas
- `GET /tareas` responde HTTP 200 con una colección JSON de tareas.
- En un proceso nuevo, la colección empieza vacía.
- El query param opcional `estado` filtra el listado por estado; sin él se devuelven todas las tareas.
- Los únicos valores aceptados para `estado` son `pendiente`, `en_progreso` y `completada`; otro valor devuelve HTTP 422 con el formato de errores de validación de FastAPI.

## F3 — Alta de tareas
- `POST /tareas` acepta un JSON con `titulo` y `estado` no vacíos.
- `estado` debe ser uno de `pendiente`, `en_progreso` o `completada`; los demás valores se rechazan.
- Una solicitud válida guarda la tarea en memoria y devuelve HTTP 201 con la tarea creada.
- Una solicitud inválida devuelve HTTP 422 mediante la validación de FastAPI.

## F4 — Persistencia inicial
- El almacenamiento es en memoria; las tareas se reinician al reiniciar el proceso.

## F5 — Pruebas básicas
- Hay pruebas automatizadas para salud, listado vacío y sin filtro, filtro por estado, creación válida y estados inválidos en POST, PATCH y GET.
- El comando de ejecución se documenta en README.md.

## F6 — Base de proyecto
- La rama inicial `main` contiene `README.md`, `.gitignore`, `FEATURES.md`, código base y pruebas.
- El scaffold inicial puede integrarse directamente en `main`; cambios funcionales posteriores se desarrollan en ramas `feature/...` y se proponen mediante PR en borrador.

## F7 — Consulta de una tarea por ID
- `GET /tareas/{id}` devuelve HTTP 200 y la tarea cuando existe.
- Si el ID no existe, devuelve HTTP 404 con el JSON estable `{"detail":"Tarea no encontrada"}`.
- Hay pruebas automatizadas para ambos resultados.

## F8 — Actualización parcial de una tarea por ID
- `PATCH /tareas/{id}` actualiza uno o ambos campos: `titulo` y `estado`; los demás conservan su valor.
- `estado` debe ser uno de `pendiente`, `en_progreso` o `completada`, igual que en POST y en el filtro de GET. Los demás valores se rechazan.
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

## Fuera de alcance del scaffold
- No copiar, publicar ni reutilizar el contenido de `proyecto-prueba`.
- No implementar usuarios, autenticación, proyectos CRUD ni persistencia durable.
- La verificación smoke de los endpoints corresponde al Agente Verificador después de la revisión estática e instrucciones de coordinación.
