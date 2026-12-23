# Cue_Code — handoff del ciclo #6: persistencia SQLite

## Cambio semántico que deben revisar Revisor y Verificador

El esquema y los códigos de respuesta existentes del API se conservan, incluido HTTP 201 para `POST /tareas`, HTTP 200 para las lecturas y el PATCH exitosos, HTTP 204 para DELETE, y los cuerpos JSON actuales de 404/422. Sin embargo, cambia la semántica observable de `GET /tareas`: antes la colección era volátil y se vaciaba al reiniciar el proceso; ahora las tareas aceptadas por `POST /tareas` se guardan en SQLite y el listado —así como `GET /tareas/{id}`— las conserva después de reiniciar la aplicación. Verificar esa persistencia además de las regresiones de CRUD y del filtro `?estado=`.

## Almacenamiento y pruebas

La base predeterminada es `tareas.db` en la raíz del proyecto. `CUE_CODE_DB_PATH` permite elegir otra ruta absoluta o relativa a esa raíz. La aplicación crea automáticamente la tabla `tareas` si no existe. Las pruebas asignan un archivo bajo `tmp_path` a cada caso; una prueba dedicada comparte una ruta temporal entre dos instancias de la app para confirmar persistencia. Pytest limpia esos archivos temporales; para resetear una base manual, detener primero el servidor y borrar solo el archivo configurado y sus eventuales archivos auxiliares SQLite.

## Archivos y estado del ciclo

- `app/main.py` y `app/storage.py`: integración de SQLite y operaciones CRUD parametrizadas.
- `tests/test_main.py`: aislamiento por prueba y persistencia al recrear la app.
- `FEATURES.md` y `README.md`: alcance actualizado, configuración y receta smoke de reinicio/CRUD/filtro.
- `.gitignore`: exclusión de bases y archivos auxiliares.

Rama `feature/sqlite-persistencia`, creada desde `main` `d2cd3ad863bbf9e69019b917a587a367167a663e`. PR borrador #6: https://github.com/Azaelr297/Cue_Code/pull/6. No correr pytest ni smoke en vivo hasta la aprobación estática del Revisor. No hacer merge; después de una verificación `clean`, esperar aprobación explícita del propietario.
