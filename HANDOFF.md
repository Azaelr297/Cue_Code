# Cue_Code — handoff del ciclo #7: integración continua con GitHub Actions

## Alcance

Agregar `.github/workflows/ci.yml` para ejecutar la suite completa de pytest en pushes a `main` y pull requests hacia `main`. El job configura Python 3.12, instala `requirements.txt` y ejecuta `python -m pytest -q`; un fallo de pytest falla el job. No se levanta el servidor ni se ejecuta smoke en este workflow.

No cambia el contrato del API. No se modificaron archivos de `app/` ni `tests/`. `requirements.txt` ya incluye pytest y las dependencias necesarias, así que no se añadieron ni cambiaron dependencias.

## Archivos del ciclo

- `.github/workflows/ci.yml`: job CI para pytest.
- `README.md`: cómo opera CI y dónde revisar el check; la receta local de pytest y la receta smoke existente se conservan.
- `FEATURES.md`: F10 documenta los criterios de CI.
- `HANDOFF.md`: alcance y estado de entrega.

## Base y estado

Rama `feature/ci-github-actions`, creada desde `main` en `d46cf3b6131ace0ff4fadf2719ccf2a446338321`.

Commit de implementación: `6cee3052ab61f217496a64e68fd69b21774a9c42` (`ci: run pytest with GitHub Actions`).

PR borrador #7: https://github.com/Azaelr297/Cue_Code/pull/7

El handoff está listo. El implementador no ha iniciado la revisión estática ni la verificación; esperar el despacho del Orquestador antes de iniciar ambas. El Verificador de este ciclo debe confirmar que el YAML está bien formado y que pytest local conserva su comportamiento y termina en `clean`; no necesita esperar a que el workflow corra en GitHub antes del merge.
