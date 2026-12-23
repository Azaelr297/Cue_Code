# Cue_Code — handoff del ciclo #8: CI y compatibilidad de TestClient

## Estado y alcance

Rama `feature/fix-ci-and-warning`, derivada de `main` actualizado en `8aa2db36b3129d0a0141ff48382d137f70ba8ab0`. PR #8 sigue en borrador: https://github.com/Azaelr297/Cue_Code/pull/8.
Commits previos a esta actualización: `7fa332a2a9916d076a6f5ec8e128dafeef0f458b` (`fix: preserve Python 3.10 TestClient compatibility`) y `759304d9cde5be5146132ee6afe15fdce16e0762` (HANDOFF/evidencia del run anterior).

Se conserva el soporte declarado para Python 3.10 y se mantiene Python 3.12 en CI. No cambia el contrato ni la implementación del API.

## Diagnóstico de GitHub Actions

Los runs de PR #7 `51217379968` y `51217414280`, el run de `main` posterior al merge `51219576502` y los runs de PR #8 `51238974545`, `51239105042`, `51241244826` y `51241376296` concluyeron con `startup_failure`. Los dos más recientes tienen cero jobs, cero check-runs y `billable: null`; descargar sus logs responde `log not found`. El último run, `51241376296`, corresponde al HEAD actual `759304d9cde5be5146132ee6afe15fdce16e0762`, con workflow `CI`, ID `464754423` y ruta `.github/workflows/ci.yml`, que sigue activo.

El resumen de `gh run view --verbose` sí muestra la frase genérica `This run likely failed because of a workflow file issue.` No señala línea ni causa. El YAML se parsea localmente, contiene el job `pytest` y la matriz Python 3.10/3.12; además, `actionlint` v1.7.12 termina sin errores. Esto reduce la posibilidad de un error estático obvio, pero no prueba que GitHub no tenga un problema de configuración o procesamiento del workflow. No se debe tomar la frase genérica como diagnóstico definitivo.

Las capturas que Azael adjuntó muestran varios runs consecutivos fallidos en la rama y el detalle del `pull_request` al commit `759304d`: “Falla al iniciar”, duración 0 s y sin artefactos ni tiempo facturable. Corroboran que el job no arrancó, pero no muestran el motivo.

La configuración del repositorio confirma Actions habilitado, acciones permitidas (`all`), workflow activo, repositorio privado y no archivado. El endpoint de uso de caché de Actions informa 0 bytes y 0 cachés activas; esto no representa el almacenamiento total de artifacts. Los endpoints de facturación personal (`/users/Azaelr297/settings/billing/usage`, su resumen y el endpoint heredado de Actions) responden `403 Resource not accessible by integration`; por tanto, desde esta sesión no se puede ver el uso, los límites ni las alertas de pago de la cuenta. La consulta anterior del endpoint de facturación del repositorio devolvió 404 y tampoco determina la causa.

**Dato que Azael debe confirmar en GitHub:** en la cuenta dueña del repositorio, abrir **Settings → Billing & licensing → Usage**, filtrar por **GitHub Actions** y revisar el período actual: cómputo incluido y consumido/restante, uso o límite de almacenamiento de Actions, presupuesto/límite de gasto y cualquier alerta de pago rechazado o método de pago requerido. También confirmar si la cuenta conserva un plan heredado por repositorio, que la documentación de GitHub señala como excepción para Actions en repositorios privados. Compartir los valores y mensajes visibles; no aumentar presupuesto ni añadir un método de pago sin autorización explícita.

La [documentación oficial de facturación de Actions](https://docs.github.com/billing/managing-billing-for-github-actions/about-billing-for-github-actions) describe los límites de cómputo, almacenamiento y presupuesto; la [guía de disponibilidad y facturación](https://docs.github.com/en/actions/concepts/billing-and-usage) menciona la excepción de planes heredados por repositorio. La API de GitHub Status reportó “All Systems Operational” y ningún incidente sin resolver al momento de la consulta.

**Conclusión observable:** GitHub no creó el job y no expone una causa concreta en los metadatos disponibles. Hay una pista genérica que recomienda revisar el archivo del workflow, pero la validación estática local pasó y no se identificó un error corregible; no se atribuye el fallo al workflow, a `pip check`, a pytest ni a dependencias. Si Azael confirma uso y presupuesto normales, ausencia de alertas y un plan compatible, el siguiente paso es escalar a GitHub con los runs `51241376296` y `51241244826`, junto con el workflow ID `464754423`. No hay check verde confirmado; PR #8 permanece en borrador y no se hace merge ni se declara `clean`.

## Compatibilidad de `httpx2` y Python 3.10

La [guía de migración de `httpx2`](https://pydantic.dev/docs/httpx2/get-started/migration/) declara Python 3.11 o posterior; por eso no puede ser una dependencia incondicional mientras README prometa Python 3.10. `requirements.txt` ahora elige por versión:

- Python <3.11: FastAPI `>=0.115,<0.116`, Starlette `>=0.40,<0.47`, httpx `>=0.27,<0.29` y AnyIO `>=4.0,<4.15`.
- Python >=3.11: FastAPI `>=0.115,<1.0` y `httpx2>=2.18,<3.0`.

El límite de AnyIO evita una segunda advertencia no relacionada que aparece con AnyIO 4.15+: Starlette antiguo importa el alias `anyio.abc.BlockingPortal`, ahora deprecado. La [historia de versiones de AnyIO](https://anyio.readthedocs.io/en/stable/versionhistory.html) y el [issue de Starlette sobre TestClient](https://github.com/Kludex/starlette/issues/3497) documentan esa interacción. Las [notas de Starlette](https://starlette.dev/release-notes/) también registran el cambio de requisito a Python 3.11 en versiones posteriores.

La prueba `tests/test_testclient_compatibility.py` falla específicamente ante la advertencia de Starlette por usar el fallback de httpx, pero no convierte advertencias ajenas en fallos. El workflow y README ahora usan una matriz de Python 3.10 y 3.12; se mantienen `pip check` y `python -m pytest -q` en ambos jobs. `FEATURES.md` y la receta de verificación local quedaron actualizados.

## Verificación local

En entornos limpios, instalando desde el `requirements.txt` actual:

| Intérprete | Dependencias relevantes resueltas | `pip check` | Suite |
|---|---|---|---|
| CPython 3.10.21 | FastAPI 0.115.14, Starlette 0.46.2, httpx 0.28.1, AnyIO 4.14.2 | Sin dependencias incompatibles | 27 pasan |
| CPython 3.12.3 | FastAPI 0.168.4, Starlette 1.11.2, httpx2 2.18.1, AnyIO 4.16.0 | Sin dependencias incompatibles | 27 pasan |

La prueba dirigida pasó con una advertencia ajena de AnyIO presente y falló en un control negativo con Starlette 1.11.2 + httpx 0.28.1 sin httpx2, detectando el mensaje específico de fallback deprecado. `git diff --check` y el parseo del workflow también pasaron.

## Handoff para revisión

Se actualizaron `.github/workflows/ci.yml`, `requirements.txt`, `tests/test_testclient_compatibility.py`, `README.md`, `FEATURES.md` y este archivo. Los cambios quedan para revisión estática en el PR #8, que permanece en borrador.

El Verificador permanece en espera hasta que Revisor apruebe. Ningún PR se aprueba para merge sin CI verde y la aprobación explícita de Azael; no se hace merge directo.
