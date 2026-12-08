# Pruebas del frontend (spec 0089)

Pruebas de presentación del frontend. No calculan nada de negocio y no abren la base ni Garmin.

| Prueba | Tarea | Qué comprueba |
|---|---|---|
| `http-client.test.js` | T018 | Cliente HTTP: rutas de `/api/v1/`, cabecera local, errores en español. `node --test frontend/tests/http-client.test.js` |
| `test_ensamblar.py` | T019–T020 | La página conectada se monta sin datos dentro, con todos sus ficheros, y solo admite una API del propio ordenador. `python -m unittest discover -s frontend/tests` |
| `test_lanzador.py` | T021 | Con `GARMIN_LEGACY_DASHBOARD=0` arrancan la API y el frontend y se cierran los dos; sin la variable, el programa de siempre |
| `dashboard-regression.js` | T023 | Con datos inventados: diez pestañas en escritorio y 375 px, claro y oscuro, consola y scroll; mismos textos que la página de siempre; notas y comidas; API caída. `node frontend/tests/dashboard-regression.js` (puertos 5180–5182 libres) |
| `offline-regression.js` | T039 | Lectura del snapshot sin red y sin llamadas a la API |

Datos de entrada: inventados (`backend/tests/`), servidos por la API de prueba de `servidor_prueba.py`. Referencia de salida (SC-004): la página con los datos dentro, generada por `build_dashboard.pagina()` con los mismos datos.

## De la web de React (spec 0093)

| Prueba | Qué comprueba |
|---|---|
| `unit/`, `integration/` | Componentes, pestañas, fuentes de datos, errores y empaquetado. `npm run test` |
| `e2e/` | Navegador: diez pestañas, temas, tamaños, escrituras, errores, accesibilidad y fichero sin conexión. `npm run test:e2e` |
| `test_montaje.py`, `test_arquitectura.py` | Compilación solo cuando cambia el código y reglas de `comprobar.py topologia` |
| `test_lanzadores_bat.py` | Los `.bat`, con órdenes de mentira en una carpeta temporal (solo Windows) |
| `test_arranque_real.py` | Arranque con procesos reales en puertos libres: Swagger, defensas, puertos ocupados y cierre |
