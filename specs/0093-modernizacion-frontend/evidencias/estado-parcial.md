# Estado a 2026-12-08 tras implementar las pestañas

## Comprobaciones ejecutadas

| Comprobación | Resultado |
|---|---|
| `npm run typecheck`, `lint`, `format:check`, `api:check` | OK |
| `npm audit` | 0 vulnerabilidades |
| `npm run test` (Vitest) | 59 de 59 |
| Playwright con axe, Edge | 19 pruebas; las tres últimas corregidas se repitieron aparte (3 de 3) |
| `npm run build` y `build:offline` | OK |
| Pruebas del backend | 213 de 213 |
| `comprobar.py topologia` y `contrato` | OK |
| `tests/http-client.test.js` (web anterior) | 9 de 9 |
| `comprobar.py docs` | **Falla (121)**: faltan las descripciones de los ficheros nuevos (T067) |
| Node 24, `npm ci` en limpio, CI | **No ejecutado** (local: Node 26) |
| Rendimiento (T030, T058) | **No medido** |

## Rutas distintas de las que nombra `tasks.md`

- El proveedor sin conexión está en `src/data/snapshot.ts` y `src/app/config.ts`, no en `src/offline/` (T044).
- Varias pruebas están agrupadas en `tests/integration/features/` y `tests/e2e/`, no en el fichero que nombra cada tarea.

## Pendiente de decisión

La web nueva solo existe en `frontend/dist-react/` y `dist-offline/`. El generador, los lanzadores, la APK y
`dashboard.html` siguen usando la web anterior. Cambiarlos (T046–T049) y retirar la anterior (T060) requiere que el
usuario haya visto la nueva (T028).
