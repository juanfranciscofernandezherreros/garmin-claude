# Informe de auditoría 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Commit auditado**: 4158b8c03257fb0f25f999bcc26d5b0a244fe350
- **Commit anterior**: ninguno
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: funcional
- **Justificación del riesgo**: la retirada cambia flujos de sincronización, validaciones y distribución, aunque conserva los contratos conectados y no requiere migrar datos. La revisión usó exclusivamente fixtures sintéticos.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: `comprobar.py ci` ejecutado localmente: 19/19 comprobaciones obligatorias superadas; `regresion` y `plan` omitidas por los motivos registrados por la matriz
- **Fecha**: 2026-12-09

## Qué revisa el auditor

En una sesión independiente y en solo lectura se validó primero `handoff.md` y se revisaron `spec.md`, `plan.md`, `tasks.md`, `matriz-trazabilidad.md`, `informe-final.md`, la constitución, el diff `origin/main...4158b8c03257fb0f25f999bcc26d5b0a244fe350`, las rutas y dependencias retiradas, los consumidores de `ui/*.js`, el contrato OpenAPI, las pruebas y la privacidad. No se leyeron `.env`, `.garmin_tokens`, `data/` ni PostgreSQL; no se contactó Garmin Connect. No se modificó código de producto.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | superada | `comprobar.py ci`: 19/19 obligatorias en OK; `regresion` (opcional) omitida por navegador/puertos y `plan` omitida porque requiere la base. |
| transferencia | no | superada | `comprobar.py transferencia specs/0095-eliminar-aplicaciones-antiguas/handoff.md`: OK. |
| retirado | no | superada | `comprobar.py retirado`: 1050 ficheros versionados, 451 revisados, OK. |
| backend | no | superada | Suite completa con la `.venv` indicada: 215 pruebas, OK. |
| frontend | no | superada | `npm run typecheck`, `npm run lint`, Vitest (14 ficheros, 91 pruebas) y `npm run build`: OK. |
| lanzadores | no | superada | `frontend/tests/test_lanzadores_bat.py`: 4 pruebas, OK; `dashboard_al_dia.py` prueba que solo invoca sync/details y nunca pasa `--borrar-eliminadas`. |
| e2e | no | fallida | `npm.cmd run test:e2e` mostró los 43 casos como correctos, pero el proceso no terminó tras el último caso; se interrumpió manualmente y no hubo código de salida 0. |
| contrato y vistas | no | superada | `docs/openapi-v1.json` sin cambios; `hash_vistas.py`: variante escasa coincide con baseline (`2cbd2162…`); la completa tiene hash temporal distinto según el propio baseline. El renombrado conserva 95 % del módulo y la suite backend pasa. |
| diff y privacidad | no | superada | `git diff --check` solo señala espacios finales en dos comentarios de `ui/`; no hay cambios de `.env`, `.garmin_tokens` ni `data/`, ni se accedió a esos datos. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-01 | P2 | `ARQUITECTURA.md:35-41, 274, 284, 290, 298, 308, 329, 351, 511, 631`; `docs/fuente/cuerpo.html:119, 127, 139, 178` | La documentación vigente aún describe snapshots/ficheros de apps, consumidores nativos de `ui/*.js`, datos `datos.json`, una APK y el flujo que genera/abre `dashboard.html` offline. Esas secciones no están marcadas como historia; contradicen la retirada y la afirmación de documentación actualizada. | Búsqueda directa en las fuentes versionadas de arquitectura y de la ingeniería inversa; el diff también modifica esas fuentes sin retirar todas las instrucciones antiguas. `comprobar.py docs` solo verifica que el HTML generado coincida con sus fuentes y no detecta esta contradicción semántica. | Propietario y agentes pueden seguir instrucciones de productos inexistentes; no se cumple FR-010 ni SC-008. | Claude debe actualizar las fuentes vigentes y regenerar `docs/ingenieria-inversa.html`; dejar explícitamente como historia solo el contenido que se necesite para trazabilidad y volver a ejecutar `comprobar.py docs`. | abierto |
| A-02 | P2 | `comprobar.py:1105-1108, 1129-1134`; `backend/tests/unit/test_retirado.py:16-23` | `RUTAS_RETIRADAS` prohíbe cualquier archivo bajo `android/`, aunque FR-011 exige que la guarda no impida una futura aplicación Capacitor con infraestructura Android. Los tests permiten las palabras Kotlin/Gradle y `build.gradle`, pero no una ruta futura `android/`; por tanto, la guarda falla el caso de compatibilidad que la propia spec exige. | La ruta raíz `android/` aparece en `RUTAS_RETIRADAS`; la prueba de “legítimo” solo verifica cadenas sin esa ruta. | La verificación anti-regresión bloquearía la futura estructura Android autorizada sin una nueva corrección de esta guarda. | Ajustar la guarda y sus pruebas para detectar específicamente los artefactos/identidad de las aplicaciones retiradas, permitiendo una estructura Android futura de Capacitor; mantener la prohibición de restaurar la app Kotlin retirada. | abierto |
| A-03 | P2 | `comprobar.py:291-317`; `ui/comprobar_coherencia.js`; `ui/plan.js`; `specs/0095-eliminar-aplicaciones-antiguas/matriz-trazabilidad.md` (revisión final) | `comprobar.py coherencia` sigue ejecutando `ui/comprobar_coherencia.js`, que evalúa la lógica conservada en `ui/plan.js` sobre un plan operativo. No es una prueba de equivalencia del cálculo Python: el backend ya tiene `backend/app/domain/calculations/coherencia.py`. La matriz registra que no hay sustituto, pese a que el criterio de esta auditoría pide que los `ui/*.js` conservados solo sean referencias de pruebas de equivalencia. | `comprobar.py ci` incluye `coherencia` como comprobación obligatoria y ejecuta ese modo con `ci/plan_ficticio.json`; el código del modo invoca Node y el archivo de `ui/`. | Se conserva una vía de validación operativa basada en lógica JavaScript legacy, en vez de proteger únicamente equivalencia con fixtures/golden tests. | Sustituir `comprobar.py coherencia` por la implementación de dominio Python y pruebas sintéticas equivalentes; reservar `ui/plan.js` y su harness para las pruebas golden/de equivalencia, o documentar una excepción y obtener aprobación del propietario. | abierto |

## Veredicto

`BLOQUEADA`: hay tres hallazgos P2 sin aceptar. La CI obligatoria y las suites indicadas pasan, y se conservaron el contrato OpenAPI, `/api/v1/vistas`, Garmin Connect, FastAPI/PostgreSQL, Swagger local, React conectado, las diez secciones, los cálculos del backend, TanStack Query y ETag. Sin embargo, la documentación vigente todavía prescribe productos retirados, la guarda no permite la futura estructura Android prevista por FR-011 y un comprobador operativo sigue usando JavaScript legacy fuera de las pruebas de equivalencia. Claude debe corregir estos puntos y preparar un nuevo handoff para reauditoría. La auditoría no autoriza publicación, PR ni merge.
