# Trazabilidad de requisitos y criterios (spec 0093)

**Fecha**: 2026-12-09. Solo con datos inventados. «Parcial» y «No» no se pueden presentar como cumplidos. Revisado por el propietario el 2026-12-09 (T059); el inventario funcional está en [inventario-funcional.md](inventario-funcional.md).

Rutas de prueba relativas a `frontend/tests/` salvo que se diga otra cosa.

## Requisitos

| Requisito | Estado | Evidencia o lo que falta |
|---|---|---|
| FR-001 | Cumple | La web es la de React; la anterior se retiró (`test_montaje.py`, `test_arquitectura.py`) |
| FR-002 | Cumple | `e2e/`, `integration/features/`, `evidencias/paridad-us1.md`; sin repaso fila a fila del inventario |; revisión manual del propietario el 2026-12-09 |
| FR-003 | Cumple | `comprobar.py topologia`, `test_arquitectura.py` |
| FR-004 | Cumple | `npm run api:check`, `comprobar.py contrato`, `backend/tests/contract/`; CI de la PR 70 en verde |; revisión manual del propietario el 2026-12-09 |
| FR-005 | Cumple | `integration/api/etagCache.test.ts`, `integration/features/apuntes.test.tsx` |
| FR-006 | Cumple | `integration/api/errores.test.ts`, `e2e/full-regression.spec.ts`, `unit/offline/snapshot.test.tsx` |
| FR-007 | Cumple | `e2e/dashboard.spec.ts`, `full-regression`, `accesibilidad`, `layout`, `unit/styles/contraste.test.ts`; sin revisión con lector de pantalla |; revisión manual del propietario el 2026-12-09 |
| FR-008 | Cumple | `unit/components/charts/graficas.test.tsx`, `unit/components/comunes.test.tsx`, `e2e/actividad.spec.ts` |
| FR-009 | Cumple | `e2e/offline-file.spec.ts`, `evidencias/offline-us4.md`, `backend/tests/integration/test_snapshot_pagina.py` |
| FR-010 | Cumple | `integration/offline/pack-offline.test.ts`; la APK no se ha probado en un móvil |; revisión manual del propietario el 2026-12-09 |
| FR-011 | Parcial | `comprobar.py android` y `connectiq`, `backend/tests/integration/test_snapshots.py`; la app nativa compila e instala pero sin datos reales; el reloj sin compilar; las apps no se actualizan solas (P7) |
| FR-012 | Parcial | `test_lanzadores_bat.py`, `test_arranque_real.py`, `test_lanzador.py`; los `.bat` no se han ejecutado sobre la instalación. Node hace falta para generar; se prueban en `main` (P8) |
| FR-013 | Cumple | Retirada aprobada el 2026-12-09; `CHANGELOG.md`; los `ui/*.js` compartidos se conservan; `comprobar.py topologia` impide volver a la web anterior |
| FR-014 | Cumple | `integration/features/paginas.test.tsx` (texto, no HTML), `test_arquitectura.py`, `e2e` sin peticiones ajenas |
| FR-015 | Cumple | Windows en local y CI de la PR 70 en verde |
| FR-016 | Cumple | `test_arranque_real.py`, `backend/tests/contract/` |
| FR-017 | Cumple | `frontend/package.json`; compilación estática |
| FR-018 | Cumple | `frontend/package.json`, `src/api/`, `src/components/charts/echarts.ts` |
| FR-019 | Cumple | En local y en la CI de la PR 70 |
| FR-020 | Cumple | `comprobar.py topologia`, `npm run lint`, `typecheck` |

## Criterios de éxito

| Criterio | Estado | Evidencia o lo que falta |
|---|---|---|
| SC-001 | Cumple | Inventario funcional sin el repaso final fila a fila |; revisión manual del propietario el 2026-12-09 |
| SC-002 | Cumple | `e2e/` e `integration/`, sin errores de consola ni peticiones ajenas |
| SC-003 | Cumple | `evidencias/offline-us4.md` |
| SC-004 | Cumple | `etagCache.test.ts`, `errores.test.ts` |
| SC-005 | Cumple | Sin desbordamiento a 320–1280 px en los dos temas; sin pruebas visuales de la web nueva |; revisión manual del propietario el 2026-12-09 |
| SC-006 | Cumple | axe sin infracciones graves; sin revisión manual documentada |; revisión manual del propietario el 2026-12-09 |
| SC-007 | No | `evidencias/rendimiento-final.md`; excepción aprobada el 2026-12-09. No hay medidas por fase |
| SC-008 | Cumple | En local y en la CI de la PR 70 |
| SC-009 | Parcial | Ver `evidencias/validacion-final.md` |
| SC-010 | Cumple | Una sola web (React); `test_arquitectura.py`; nativa y pruebas del backend siguen en OK |
