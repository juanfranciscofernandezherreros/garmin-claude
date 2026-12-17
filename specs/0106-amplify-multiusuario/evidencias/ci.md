# T056 · Comprobaciones (pendiente: Windows y CI remota)

2026-12-17 · Claude Code · Linux (Python 3.14.6, PostgreSQL 16, Node 22, Chrome). **No es la ejecución oficial**:
faltan el runtime Windows del propietario y la CI de GitHub (solo corre en una PR, que no está autorizada).

## `comprobar.py ci` (con PostgreSQL desechable y un usuario sin privilegios)

15 de 18 obligatorias en OK, **igual que la rama antes de 0106-implementación** (línea base medida al empezar, commit
`b39f369`). Las tres en rojo ya lo estaban y no son de 0106:

| Comprobación | Fallos | Causa (anterior a esta implementación) |
|---|---|---|
| `servidor` | `test_openapi` (contrato de 0091 sin seguimiento ni recálculo) | El contrato `api-v1.md` de 0091 no recoge rutas de 0102/0103 |
| `backend` | 27 fallos y 9 errores de la línea base | Equivalencias del entrenador y fixtures que dependen de la fecha de hoy; mediciones de `tests/performance/auditoria` que necesitan Edge/Windows y su instancia |
| `frontend` | `test_lanzador` (y `test_arranque_real` fuera del usuario de prueba) | Lanzadores de Windows |

Sin fallos nuevos: la lista de pruebas en rojo del backend es la misma que la de la línea base (comparadas por nombre).
`docs` (opcional) sigue en rojo por el historial de la 0104, también anterior.

## Específicas de 0106

| Orden | Resultado |
|---|---|
| `python specs/0106-amplify-multiusuario/pruebas_aislamiento.py` (puerta de CI, sin omitidas) | 72 OK |
| `node --test app/_lib/*.test.mjs` | 35 OK |
| `npm run typecheck` · `vitest run` | OK · 127 OK (1 fallo previo: `fuentes.test.ts` espera `credentials: 'omit'`) |
| `eslint` y `prettier --check` de los ficheros tocados | OK (2 ficheros con avisos previos sin tocar: `EntrenamientosPage.tsx`, `SemanaActual.tsx`) |
| `npm run build` · `npx playwright test` (panel) · `npm run test:e2e:auth` (entrada) | OK · 64 OK · 7 OK |
| `comprobar.py contrato`, `topologia`, `reglas`, `specs`, `git`, `transferencia` | OK |
| `next build` de la web de Amplify | OK |

Para cerrar T056: ejecutar en Windows con `.venv\Scripts\python.exe comprobar.py ci` y la CI de la PR cuando el
propietario la autorice; corregir antes la línea base en rojo (fuera de 0106) o registrarla como pendiente aceptado.
