# La web del dashboard (spec 0093)

React y TypeScript. Solo pinta lo que calcula el backend: no abre la base, no habla con Garmin ni escribe fuera de `/api/v1/`. La arquitectura está en [ARQUITECTURA.md](../ARQUITECTURA.md) §1.2.

## Qué hace falta

- Node 24 o posterior (`.nvmrc`). Las versiones exactas de los paquetes son las de `package-lock.json`: instala con `npm ci`.
- Python 3.14 del `.venv` para las pruebas en Python y para generar.

Para usar el dashboard no hay que ejecutar nada de esto a mano: `montaje.py` instala y compila cuando cambia el código (la primera vez necesita internet).

## Órdenes (dentro de `frontend/`)

| Orden | Para qué |
|---|---|
| `npm run dev` | Servidor de desarrollo de Vite |
| `npm run build` | Web conectada, en `dist-react/` |
| `npm run build:offline` | Web sin conexión, en `dist-offline/` |
| `npm run pack:offline` | Un solo HTML con los datos dentro |
| `npm run api:types` / `api:check` | Genera o comprueba los tipos desde `docs/openapi-v1.json` |
| `npm run typecheck`, `lint`, `format:check` | Comprobaciones del código |
| `npm run test` | Vitest y React Testing Library |
| `npm run test:e2e` | Playwright y axe; necesita antes las dos compilaciones |

Playwright usa el Edge instalado; `PLAYWRIGHT_CHANNEL` cambia el navegador (en CI, `chromium`). `GARMIN_EVIDENCIA=<carpeta>` hace que la prueba sin conexión guarde su captura.

Desde la raíz: `python -m unittest discover -s frontend/tests` y `python comprobar.py topologia`.

## Sin conexión

La página que se genera para abrir como fichero y para la APK lleva los datos dentro, no hace peticiones y no permite escribir, sincronizar ni comparar actividades («Requiere conexión»).

## Datos de las pruebas

Siempre inventados (`tests/fixtures/`). Ninguna prueba lee `.env`, la base ni Garmin.

## Límites conocidos

- La web anterior (Vanilla) se retiró en esta spec. Siguen los `ui/*.js` que usan la app nativa, las pruebas del backend y `comprobar.py`.
- En un móvil modesto es más lenta que la anterior (`specs/0093-modernizacion-frontend/evidencias/rendimiento-final.md`).
