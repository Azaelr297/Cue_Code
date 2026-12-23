# Cue_Code — handoff del ciclo #9: diagnóstico de `startup_failure`

## Estado del ciclo

Rama `feature/fix-ci-startup-failure`, creada desde `main` actualizado en `cebf1e073af25b45d93aef081fff5b13f89ddd4a`. PR #8 fue integrado por `Azaelr297` el `2026-12-23T04:05:18Z`; su merge SHA es `cebf1e073af25b45d93aef081fff5b13f89ddd4a`. Este ciclo no hizo ese merge ni cambió la visibilidad privada del repositorio.

No se encontró una corrección controlada por el repositorio y respaldada por evidencia. La sonda temporal se ejecutó para aislar el problema y se retiró del árbol final; `FEATURES.md` y la receta de CI en `README.md` reflejan el resultado. No se modificaron código de aplicación, dependencias ni contrato del API. La rama se entregará en un PR en borrador; no se debe fusionar hasta que GitHub Actions ejecute correctamente y Azael apruebe explícitamente.

## Evidencia del fallo

| Run | Evento / workflow | Commit / suite | Resultado observable |
|---|---|---|---|
| [51243620127](https://github.com/Azaelr297/Cue_Code/actions/runs/51243620127) | `push` a `main`; workflow `CI`, ID `464754423`, `.github/workflows/ci.yml` | `cebf1e073af25b45d93aef081fff5b13f89ddd4a`; suite `138452859191` | `startup_failure`; cero jobs y check-runs; `check_suite.output=null`; descarga de logs devuelve `log not found`; `timing.billable={}`. |
| [51248768841](https://github.com/Azaelr297/Cue_Code/actions/runs/51248768841) | `push` a `feature/fix-ci-startup-failure`; workflow `CI startup probe`, ID `464926784` | `e626596da3457a17ca987ae52b9784ae3ff77f15`; suite `138466788735` | `startup_failure`; cero jobs y check-runs; `check_suite.output=null`; la descarga de logs responde HTTP 404. |

La sonda usó `ubuntu-latest`, permiso `contents: read` y un único paso que imprimía `runner-started`; no hacía checkout, no instalaba dependencias, no ejecutaba Python/pytest ni necesitaba secretos. `actionlint` v1.7.12 aceptó tanto el workflow CI existente como la sonda. El CLI solo dio la frase genérica `This run likely failed because of a workflow file issue.`; no hubo anotación ni mensaje que identificara una línea o causa.

Tras retirar la sonda, `actionlint` v1.7.12 y `git diff --check` pasaron; `python -m pip check` informó que no hay dependencias rotas, y `python -m pytest -q` dio 27 pruebas aprobadas. No se añadieron pruebas de aplicación porque no cambió código ni comportamiento del API.

La sonda falló igual que el CI original, por lo que el problema no está limitado al contenido del job de pytest. Esto no identifica por sí mismo si la causa está en la cuenta, en el backend de Actions u otro control de GitHub; tampoco demuestra un problema de facturación ni que el YAML de CI sea culpable.

## Configuración visible y alcance

La API del repositorio muestra `private=true`, Actions habilitado, `allowed_actions=all`, workflow CI activo y permisos predeterminados del token `read`, coincidentes con el YAML. El propietario es una cuenta personal (`User`), no una organización con políticas visibles; no hay runners autohospedados, y los jobs solicitan `ubuntu-latest`. No se cambió visibilidad, límites, presupuesto, facturación, método de pago ni seguridad.

La consulta de GitHub Status del `2026-12-23T04:34:34Z` reportó todos los sistemas operativos, incluido Actions, y cero incidentes sin resolver. El API de uso de caché dio cero cachés activas, dato que no informa sobre cómputo o facturación. Los endpoints de facturación personal no fueron accesibles a esta integración; por eso no hay evidencia sobre consumo, presupuestos o alertas de la cuenta. Ninguno de estos datos descubre la causa interna del `startup_failure`.

## Paso pendiente de Azael

Azael, como propietario de la cuenta, debe abrir una solicitud con GitHub Support para que revisen el motivo interno por el que el servicio rechazó iniciar estos workflows. Incluir el repositorio privado `Azaelr297/Cue_Code`, los runs `51243620127` y `51248768841`, los commits `cebf1e073af25b45d93aef081fff5b13f89ddd4a` y `e626596da3457a17ca987ae52b9784ae3ff77f15`, los workflow IDs `464754423` y `464926784`, y las suites `138452859191` y `138466788735`. Pedir a soporte el motivo de backend/scheduler y si hace falta una acción concreta del propietario. La evidencia adjunta es que ambos runs concluyeron `startup_failure` sin jobs/check-runs, sin salida de suite y sin logs, incluso con una sonda de un solo `echo`.

Hasta recibir esa explicación, no hay un cambio de YAML, pytest, dependencias o configuración del repositorio que se pueda justificar como arreglo de raíz. No declarar `clean` ni aprobar merge mientras no exista un check de CI verde. Revisor y Verificador permanecen en espera.

## Contexto integrado del ciclo #8

PR #8 incorporó compatibilidad de `TestClient` para Python 3.10 y 3.12: en Python 3.10 se usan versiones compatibles de FastAPI/Starlette/httpx y AnyIO `<4.15`; desde Python 3.11 se selecciona `httpx2`. La matriz y las pruebas locales de ese ciclo fueron documentadas en `FEATURES.md` y `README.md`. El presente ciclo no modifica esos paquetes ni el comportamiento de la API.
