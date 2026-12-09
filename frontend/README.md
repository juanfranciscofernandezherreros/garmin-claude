# La web del dashboard (spec 0093)

React y TypeScript. Solo pinta lo que calcula el backend: no abre la base, no habla con Garmin ni escribe fuera de `/api/v1/`. La arquitectura está en [ARQUITECTURA.md](../ARQUITECTURA.md) §1.2.

## Qué hace falta

- Node 24 o posterior (`.nvmrc`). Las versiones exactas de los paquetes son las de `package-lock.json`: instala con `npm ci`.
- Python 3.14 del `.venv` para las pruebas en Python y para las pruebas del montaje.

Para usar el dashboard no hay que ejecutar nada de esto a mano: `montaje.py` instala y compila cuando cambia el código (la primera vez necesita internet).

## Órdenes (dentro de `frontend/`)

| Orden | Para qué |
|---|---|
| `npm run dev` | Servidor de desarrollo de Vite |
| `npm run build` | Web conectada, en `dist-react/` |
| `npm run api:types` / `api:check` | Genera o comprueba los tipos desde `docs/openapi-v1.json` |
| `npm run typecheck`, `lint`, `format:check` | Comprobaciones del código |
| `npm run test` | Vitest y React Testing Library |
| `npm run test:e2e` | Playwright y axe, con datos inventados |

Playwright usa el Edge instalado; `PLAYWRIGHT_CHANNEL` cambia el navegador (en CI, `chromium`).

Desde la raíz: `python -m unittest discover -s frontend/tests` y `python comprobar.py topologia`.

## Sin API

Si la API no responde, la web enseña el error conectado y no usa datos de reserva (spec 0095): no hay HTML sin conexión ni datos incrustados.

## Datos de las pruebas

Siempre inventados (`tests/fixtures/`). Ninguna prueba lee `.env`, la base ni Garmin.

## Límites conocidos

- La web anterior (Vanilla) se retiró en la spec 0093. Siguen los `ui/*.js` como referencia de las pruebas de equivalencia del backend y de `comprobar.py`.
- En un móvil modesto es más lenta que la anterior (`specs/0093-modernizacion-frontend/evidencias/rendimiento-final.md`).
