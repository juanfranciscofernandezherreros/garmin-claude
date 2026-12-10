# Índice de evidencias — 0096 (T030)

Todas las mediciones son del 10/12/2026, en un mismo equipo (ver [metodologia.md](metodologia.md)), con datos inventados y semilla 96.

| Fichero | Qué mide | Commit anotado | Escenarios | Fallos | CPU ocupada al empezar |
|---|---|---|---|---|---|
| `arranque.json` | Arranque en frío y reapertura, n=5 | af3e36f | 2 | 0 | 48 % |
| `arranque-repeticion.json` | Repetición | af3e36f | 2 | 0 | 66 % |
| `backend.json` | API dentro del proceso y por HTTP | 5efb5ec | 72 | 0 | 51 % |
| `backend-repeticion.json` | Repetición (sin el caso «escasa») | 5efb5ec | 70 | 0 | 47 % |
| `sql.json` | Consultas y planes | 5efb5ec | 8 | 0 | 66 % |
| `perfiles.json` | Fases internas, conexión, cProfile | 5efb5ec | 21 | 0 | 65 % |
| `frontend-fixtures.json` | Web con respuestas guardadas | f6b186b | 175 | 0 | 34 % |
| `frontend-conectado.json` | Web conectada, 500 actividades | f6b186b | 175 | 0 | 33 % |
| `frontend-repeticion.json` | Repetición de Hoy, Forma y Actividad | f6b186b | 8 | 0 | 17 % |
| `sync.json` | Sincronización con Garmin falso | 2a014bc | 6 | 0 | 15 % |
| `escala.json` | 100 a 5000 actividades | 021c7eb | 56 | 0 | 33 % |
| `escala-repeticion.json` | Repetición de 500 y 2500 | 021c7eb | 28 | 0 | 16 % |
| `fixtures-manifiesto.json` | Cardinalidad y huella de los datos inventados | — | — | — | — |

El «commit anotado» es el `HEAD` al medir; en varias capas el código de la propia medición aún no estaba confirmado y entró en el commit siguiente. El código de producción no cambia en toda la rama.

Sin identificadores de escenario repetidos dentro de un fichero.

## Variabilidad entre sesiones (p50)

| Selección | Diferencia |
|---|---|
| Arranque en frío | menos del 1 % |
| Reapertura | 14 % |
| API, escenarios con n=50 | casi siempre menos del 35 %; sin cambios de código entre sesiones |
| Reconstruir el dashboard (n=5) | hasta un 33 % |
| Carga web con fixtures (n=10) | menos del 6 % |
| API por tamaño (500 y 2500) | menos del 6 % |
| Carga web por tamaño (n=3) | hasta un 49 % |

La variación depende sobre todo de los otros programas que usaban el equipo. **Una diferencia menor del 30 % entre dos sesiones no demuestra nada.** `sql.json`, `perfiles.json` y `sync.json` tienen una sola sesión guardada.

## Cobertura

| Matriz | Cubierto | Falta |
|---|---|---|
| M1 (API) | Todas las lecturas, escrituras representativas, 304, invalidación, cambio de fecha, vacío, base apagada, 409/422/404 | Plan en estado límite; `POST /sync` por HTTP (se probó su servicio con un ejecutor falso) |
| M2 (web) | 10 pestañas × 3 tamaños × 2 temas × 2 modos; CPU ×4 en móvil claro; interacciones de Agenda, Actividad, Plan y Nutrición | Cambiar rango en Forma, consultar una nota, detalle en Peso: no medidos |
| Escala | 100, 500, 2500, 5000 | **20000**: no ejecutado por memoria |
| Sincronización | Primera, incremental, repetición, fallo, tiempo agotado, concurrencia | Garmin real (prohibido) |
