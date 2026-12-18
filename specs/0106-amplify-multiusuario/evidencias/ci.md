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

## Revalidación tras corregir la línea base (2026-12-17 · Codex)

La evidencia anterior se conserva como registro histórico; ya no describe el último candidato. El propietario autorizó la PR #109 y la subida de las correcciones. No se ha autorizado merge, despliegue ni apertura de registro.

- GitHub Actions, ejecución 50076157448, commit `a8029c747fcb6fe68ed39f7471e52f56416d9933`: `comprobar.py ci` 17/18 obligatorias en OK; documentación OK. El único bloque obligatorio en ERROR es `git`, por ausencia de etiquetas anotadas de dos merges históricos de `main` (`ea19c3e` y `6cb0f06`).
- PostgreSQL desechable y aislamiento obligatorio: 72 pruebas OK. BFF/MCP: 35 OK. Backend: 488 pruebas descubiertas, 46 omitidas según sus requisitos; sin fallos. Contrato, tipos, lint, formato, Vitest (129), compilación, Playwright (64) y auditoría npm: OK. No se han desactivado controles para estas correcciones.
- Repetición local del comando completo con Python 3.14.11 y Node 24, dependencias fijadas y temporales fuera del repositorio: salida 0, `ci: OK (18/18 obligatorias en OK)`. Documentación OK; dos comprobaciones opcionales (regresión de navegador y plan real) omitidas por diseño de la matriz. Árbol idéntico al candidato remoto, con las etiquetas históricas anotadas `v2026.12.15-1` y `v2026.12.15-2` creadas solo en la copia de prueba.
- Sigue pendiente publicar ambas etiquetas y repetir CI de GitHub. El push de etiquetas ha fallado por autenticación de la terminal; la conexión GitHub disponible permite actualizar ramas, no publicar etiquetas. Pendiente asimismo la comprobación en el runtime Windows oficial y las demás puertas de la spec. T056 no se marca completada.

## Actualización 2026-12-18 (Claude Code, Linux; tampoco es la ejecución oficial)

`comprobar.py ci`: **17 de 18** obligatorias en OK. Solo `backend` sigue en rojo, con la misma lista de pruebas que la
línea base (comparadas por nombre); además salen en rojo las mediciones de navegador de
`tests/performance/auditoria`, que en la línea base se saltaban por no tener instalada la web y aquí no arrancan. Sin
fallos nuevos achacables a 0106. `docs` en OK.

| Orden | Resultado |
|---|---|
| `test_amplify_sin_roles_0106.py` (dueño sin CREATEROLE, como `amplify_admin`) | 8 OK |
| `test_aislamiento_multiusuario.py` (incluye vistas parciales, P6) | OK |
| `node --test app/_lib/*.test.mjs` | 35 OK |
| Vitest | 129 OK |
| Playwright del panel (escritorio y 375 px) | 65 OK |
| Playwright de la entrada | 6 OK; «credenciales malas» falla sin base (el límite de intentos se cierra por seguridad), también antes del rediseño |
| Despliegue `preview` de Amplify | en verde desde `2499630` |

Sigue pendiente la ejecución oficial en Windows y la CI de GitHub (T056).

## Decisión del propietario (2026-12-18)

T056 se da por hecha con la ejecución en Linux («Basta con Linux»): no se ejecuta en Windows ni en la CI de GitHub.
