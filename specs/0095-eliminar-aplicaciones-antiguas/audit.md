# Informe de auditoría 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Commit auditado**: 35d7d3c41e765c911ab612a1126df374dc1a270f
- **Commit anterior**: 60ca622062ff08fb8b81b0c512255c8103550068
- **Auditor**: Codex
- **Estado**: verificada
- **Riesgo**: funcional
- **Justificación del riesgo**: la retirada cambia flujos de sincronización, validaciones y distribución, aunque conserva los contratos conectados y no requiere migrar datos. La revisión usó exclusivamente fixtures sintéticos.
- **Nivel de auditoría**: independiente
- **Veredicto**: APROBADA
- **Ciclos de corrección**: 2
- **Verificación final**: sí
- **CI**: `comprobar.py ci` ejecutado localmente: 19/19 comprobaciones obligatorias superadas; `regresion` y `plan` omitidas por los motivos registrados por la matriz
- **Fecha**: 2026-12-09

## Qué revisa el auditor

En una sesión independiente y en solo lectura se validó primero `handoff.md`, se revisó la auditoría anterior y se comprobó la segunda corrección de A-01 descrita en `informe-final.md`. Se inspeccionaron las filas `frontend/` y `app/` de `ARQUITECTURA.md`, el diff desde el commit auditado anterior y el resultado de CI. No se leyeron `.env`, `.garmin_tokens`, `data/` ni PostgreSQL; no se contactó Garmin Connect. Solo se modificó este `audit.md`.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | superada | `comprobar.py ci`: 19/19 obligatorias en OK; `regresion` (opcional) omitida porque requiere navegador y puertos 5180–5182; `plan` omitida porque leería la base. |
| transferencia | no | superada | `comprobar.py transferencia specs/0095-eliminar-aplicaciones-antiguas/handoff.md`: OK. |
| docs y retirado | no | superada | CI ejecutó `docs`, `retirado`, `reglas`, `specs` y `git`: OK. La documentación inversa regenerada coincide con sus fuentes. |
| backend | no | superada | Suite incluida en CI: 220 pruebas, OK. |
| A-01 a A-03 | no | superada | A-01: las dos filas de arquitectura describen solo React conectado y la API local; A-02 y A-03 constan corregidos en la primera reauditoría. |
| e2e | no | omitida | No se volvió a ejecutar Playwright: la segunda corrección modifica documentación y no toca `frontend/`. La regresión opcional de CI se omitió con el motivo indicado. |
| contrato OpenAPI | no | superada | `git diff origin/main...HEAD -- docs/openapi-v1.json` no muestra cambios; el contrato se mantiene. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-01 | P2 | `ARQUITECTURA.md:40,55` | Corregido en el segundo ciclo. La fila `frontend/` indica que `montaje.py` compila React a `frontend/dist/` y que la web obtiene los datos de la API local. La fila `app/` describe proveedores y rutas de las diez pestañas, con la API local como fuente única. | Inspección directa de ambas filas y contraste con `frontend/montaje.py` y `frontend/src/app/config.ts`. La sección «Segunda corrección de A-01» documenta además la retirada de otras frases desactualizadas y la regeneración de `docs/ingenieria-inversa.html`; `comprobar.py docs` pasa en CI. | Sin impacto pendiente en este hallazgo. | Mantener la descripción conectada; las referencias a la web anterior necesarias para historia permanecen marcadas como tales. | corregido |
| A-02 | P2 | `comprobar.py:1100-1109,1128-1135`; `backend/tests/unit/test_retirado.py:16-34` | Corregido en el primer ciclo: la guarda distingue la aplicación Kotlin retirada de una estructura Android futura y sus pruebas cubren ambas. | La evidencia fue verificada en la reauditoría anterior; CI actual vuelve a pasar. | Sin impacto pendiente. | Mantener las rutas específicas y las pruebas de regresión. | corregido |
| A-03 | P2 | `comprobar.py:291-315`; `backend/tests/unit/test_comprobar_coherencia.py` | Corregido en el primer ciclo: `comprobar.py coherencia` usa el dominio Python y su prueba sintética confirma que no invoca Node ni `ui/*.js`. | La evidencia fue verificada en la reauditoría anterior; CI actual ejecuta `coherencia` y la suite backend en OK. | Sin impacto pendiente. | Mantener el modo Python y la prueba sintética. | corregido |

## Veredicto

`APROBADA`: A-01, A-02 y A-03 están corregidos; esta auditoría completa la verificación final del segundo ciclo. CI termina con las 19 comprobaciones obligatorias en OK. La aprobación no cierra por sí sola la spec ni autoriza push, PR o merge: quedan la aprobación final del propietario y el cierre conforme a SDD.
