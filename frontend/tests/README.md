# Pruebas del frontend (spec 0089)

Pruebas de presentación del frontend. No calculan nada de negocio y no abren PostgreSQL, Supabase ni Garmin.

| Prueba | Tarea | Qué comprueba |
|---|---|---|
| `http-client.test.js` | T018 | Cliente HTTP: rutas de `/api/v1/`, cabecera local, errores en español. `node --test frontend/tests/http-client.test.js` |
| `test_ensamblar.py` | T019–T020 | La página conectada se monta sin datos dentro, con todos sus ficheros, y solo admite una API del propio ordenador. `python -m unittest discover -s frontend/tests` |
| `test_lanzador.py` | T021 | Con `GARMIN_LEGACY_DASHBOARD=0` arrancan la API y el frontend y se cierran los dos; sin la variable, el programa de siempre |
| `dashboard-regression.js` | T023 | Con datos inventados: diez pestañas en escritorio y 375 px, claro y oscuro, consola y scroll; mismos textos que la página de siempre; notas y comidas; API caída. `node frontend/tests/dashboard-regression.js` (puertos 5180–5182 libres) |
| `offline-regression.js` (se crea en T039) | T039 | Lectura del snapshot sin red y sin llamadas a la API |

Datos de entrada: los fixtures de `backend/tests/fixtures/`, servidos por la API de prueba. Referencia de salida: la de la versión anterior (fachada `GARMIN_LEGACY_DASHBOARD=1`), para comparar la regresión (SC-004).
