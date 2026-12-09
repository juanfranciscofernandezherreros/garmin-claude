# Informe de auditoría 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Commit auditado**: 60ca622062ff08fb8b81b0c512255c8103550068
- **Commit anterior**: 4158b8c03257fb0f25f999bcc26d5b0a244fe350
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: funcional
- **Justificación del riesgo**: la retirada cambia flujos de sincronización, validaciones y distribución, aunque conserva los contratos conectados y no requiere migrar datos. La revisión usó exclusivamente fixtures sintéticos.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 1
- **Verificación final**: no
- **CI**: `comprobar.py ci` ejecutado localmente: 19/19 comprobaciones obligatorias superadas; `regresion` y `plan` omitidas por los motivos registrados por la matriz
- **Fecha**: 2026-12-09

## Qué revisa el auditor

En una sesión independiente y en solo lectura se validó primero `handoff.md` y se revisó la auditoría anterior bloqueada, el diff `origin/main...60ca622062ff08fb8b81b0c512255c8103550068`, las correcciones descritas en `informe-final.md`, la documentación vigente, la guarda de retirada, sus pruebas, la matriz y la coherencia entre plan y modo `comprobar.py coherencia`. No se leyeron `.env`, `.garmin_tokens`, `data/` ni PostgreSQL; no se contactó Garmin Connect. Solo se modificó este `audit.md`.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | superada | `comprobar.py ci`: 19/19 obligatorias en OK; `regresion` (opcional) omitida por navegador/puertos y `plan` omitida porque requiere la base. |
| transferencia | no | superada | `comprobar.py transferencia specs/0095-eliminar-aplicaciones-antiguas/handoff.md`: OK. |
| retirado y documentación | no | superada | La matriz CI ejecutó `retirado`, `docs`, `reglas`, `specs` y `git`: OK. La guarda ahora permite rutas Android futuras y rechaza las rutas/identidad de la aplicación Kotlin retirada. |
| backend | no | superada | Las pruebas de backend incluidas en CI: 220, OK; incluye las pruebas nuevas de `coherencia` y de las rutas Android futuras. |
| coherencia | no | superada | CI ejecutó `comprobar.py coherencia` con `ci/plan_ficticio.json`: OK. La implementación ahora usa el dominio Python, sin Node ni `ui/*.js`. |
| e2e | no | omitida | No se volvió a ejecutar Playwright: la corrección no modifica `frontend/`; la matriz omitió la comprobación opcional de regresión por depender del navegador y los puertos 5180–5182. El informe anterior registra los 43 casos listados como correctos, pero el proceso no terminó con código 0. |
| revisión A-01 a A-03 | no | fallida | A-02 y A-03 están resueltos. A-01 conserva dos afirmaciones activas incorrectas en `ARQUITECTURA.md:40,55`, detalladas en Hallazgos. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-01 | P2 | `ARQUITECTURA.md:40,55` | La tabla de arquitectura vigente aún afirma que `frontend/montaje.py` puede producir «la página con datos dentro» y que `frontend/src/app/` elige la fuente de datos. La app actual solo compila React conectado y ya no selecciona fuentes offline. Las secciones 7 y 8 históricas sí están identificadas como tales; estas dos filas están en la descripción vigente de la arquitectura. | Inspección directa de las filas actuales de la tabla de componentes, contrastada con `frontend/montaje.py`, `frontend/src/app/` y la propia documentación actualizada de la spec 0095. | Mantiene instrucciones contradictorias sobre una salida offline y un selector que ya no existen; FR-010 y SC-008 siguen sin cumplirse completamente. | Corregir ambas filas de `ARQUITECTURA.md` para describir exclusivamente el montaje React conectado y las rutas de la aplicación; regenerar la documentación inversa y ejecutar `comprobar.py docs`. | abierto |
| A-02 | P2 | `comprobar.py:1100-1109,1128-1135`; `backend/tests/unit/test_retirado.py:16-34` | Corregido: la guarda ya no prohíbe `android/` completo. Bloquea rutas e identidades específicas de la antigua app Kotlin y las pruebas distinguen rutas retiradas de una estructura Android futura. | Inspección de `RUTAS_RETIRADAS`, `TERMINOS_RETIRADOS` y `test_bloquea_la_app_kotlin_retirada_y_permite_android_futuro`; CI superada. | Sin impacto pendiente en este hallazgo. | Mantener la lista específica y sus pruebas de regresión. | corregido |
| A-03 | P2 | `comprobar.py:291-315`; `backend/tests/unit/test_comprobar_coherencia.py`; `ui/comprobar_coherencia.js` | Corregido: `comprobar.py coherencia` calcula con `backend/app/domain/calculations/coherencia.py`; se retiró el harness JavaScript de coherencia y existe prueba sintética que comprueba el resultado y que no se invoquen Node ni `ui/plan.js`. | Inspección del modo y de la prueba; CI ejecutó `coherencia` y las 220 pruebas backend en OK. | Sin impacto pendiente en este hallazgo. | Mantener el modo Python y la prueba de regresión sintética. | corregido |

## Veredicto

`BLOQUEADA`: A-02 y A-03 están corregidos en el primer ciclo, pero A-01 permanece abierto por las dos descripciones vigentes de `ARQUITECTURA.md`. CI pasa (19/19 obligatorias), y no se detectó una regresión en las correcciones de lógica. Corregir A-01 y preparar un nuevo handoff para la siguiente verificación. La auditoría no autoriza publicación, PR ni merge.
