# Validación del cambio a la web de React (spec 0093)

**Fecha**: 2026-12-09 · Windows 11, Node 26.13, npm 11.20, Edge 158. Solo datos inventados. **La spec no está cerrada.**

## Pruebas de la web (T064)

| Comprobación | Resultado |
|---|---|
| `npm ci` | OK, 0 vulnerabilidades |
| `api:check`, `typecheck`, `lint`, `format:check` | OK |
| `npm run test` | 103 de 103 (15 ficheros), 0 fallos, 0 omitidas |
| `build` y `build:offline` | OK |
| `npm run test:e2e` (con axe en claro y oscuro) | 40 de 40 |
| `npm audit --omit=dev --audit-level=high` | 0 vulnerabilidades |
| `unittest discover -s frontend/tests` | 24 de 24 |

## Comprobaciones del proyecto (T063)

| Comprobación | Resultado |
|---|---|
| `comprobar.py specs`, `docs`, `contrato`, `git`, `topologia` | OK |
| Pruebas del backend | **214 de 215**; falla `golden/test_referencia.py` (depende de la fecha; no lo causa esta rama) |
| `comprobar.py ci` | **17 de 18** obligatorias, por la prueba anterior; las opcionales que usan datos del usuario, omitidas |
| `comprobar.py coherencia` | Con la base: **no ejecutada** (la copia de trabajo no tiene `.env`). Con el plan inventado detecta su contradicción conocida. La rama no cambia la comprobación ni el plan |
| `comprobar.py android` y `connectiq` | OK; ver `nativas.md` |
| Sin conexión (`file://`) | OK; ver `offline-us4.md` |
| `dashboard` y `navegador` sobre páginas generadas con datos inventados | OK (antes de la carga diferida de gráficas y de los dos últimos arreglos de pantalla; después, cubierto por `e2e/`) |

## Revisión en navegador (T066)

- Web conectada (API simulada): diez pestañas y ficha a 375, 768 y 1280 px, claro y oscuro, sin errores de consola ni peticiones ajenas y sin desbordamiento (`e2e/charts.spec.ts`, `e2e/full-regression.spec.ts`). Capturas en `capturas/` (móvil en los dos temas y escritorio en claro).
- Fichero `file://`: diez pestañas a esos tres tamaños y dos temas, sin errores ni peticiones (`e2e/offline-file.spec.ts`).
- Solo en Edge; en Chrome no se ha probado.
- Antes, la web conectada contra la API de verdad con repositorios en memoria: diez pestañas a 375 px, nota creada y sincronización falsa.

## Tras retirar la web anterior (T060)

Misma batería: web 103 de 103 y 40 de 40 en navegador, Python de `frontend/tests` 21 de 21 (se quitaron las de la web anterior), backend 211 con el mismo único fallo por fecha, `specs`, `docs`, `contrato`, `git` y `topologia` en OK, `ci` 17 de 18, y `android` (52 de 61 tarjetas; las 9 pendientes ya lo estaban) y `connectiq` en OK con datos inventados. `comprobar.py android` lee ahora las tarjetas de la web de React y se añadieron cuatro entradas a `android/paridad.json`.

## CI de GitHub

PR 70, ejecución 48254198260: pasa entera en 3 min 28 s (matriz de `comprobar.py ci` y los cinco pasos de la web). La primera ejecución falló por la prueba de referencia del backend, que dependía del día; se corrigió fijando «hoy» y el backend queda en 211 de 211.

## Repaso de Git (T069)

Rama `refactor/0093-modernizacion-frontend`; commits con ficheros añadidos uno a uno. Entre los ficheros cambiados no hay `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, registros ni `datos.json`. `git diff --check` solo marca los dos espacios de salto de línea de `matriz-impacto.md` (intencionados en Markdown). Las capturas son de datos inventados.

## No ejecutado

- La base y los datos reales, `generar_dashboard.py` completo, los `.bat` sobre la instalación, compilar o instalar las apps, la APK en un móvil y el reloj.
- Revisión manual de accesibilidad.

## No cumplido

- **SC-007 (rendimiento)**: excepción aprobada el 2026-12-09; ver `rendimiento-final.md`.
