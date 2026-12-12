# Metodología de medición — 0096 (T003)

## Entorno de referencia

Windows 11 Pro Education (10.0.26300), AMD Ryzen AI 7 350 (8 núcleos, 16 lógicos), 31,3 GB de RAM, con alimentación de red. Python 3.14.6, PostgreSQL 19.0, Node 26, Edge sin ventana. Es el equipo de uso diario, no uno dedicado: al empezar quedaban unos 2 GB de RAM libre. Cada ejecución anota la memoria libre; no se comparan tiempos de otros equipos.

## Reglas comunes

- Reloj: `time.perf_counter` (pared) y `time.process_time` (CPU del propio proceso); en el navegador, `performance.now`.
- Unidades: ms y bytes. Una métrica no observable es `null` con su motivo, nunca 0.
- Percentiles por rango más cercano (*nearest-rank*). p95 solo con n ≥ 20; p99 solo con n ≥ 200. Siempre n intentado y exitoso, mínimo, máximo e IQR.
- Fallos y *timeouts* se cuentan aparte y no entran en los percentiles. No se descartan muestras lentas.
- Calentamiento: 3 iteraciones que no cuentan en escenarios calientes. «Frío» es una caché de la aplicación nueva; no se vacían las cachés del sistema.
- La preparación de datos (carga y `ANALYZE`) queda fuera del cronómetro.
- Datos inventados, semilla 96, fecha de referencia = el día de la ejecución (los cálculos miran el reloj); se registra.
- Dos ejecuciones solo son comparables si coinciden perfil, tamaño, semilla, método y entorno.

## Escenarios

| `scenario_id` | Capa | Condición de fin | n | Timeout |
|---|---|---|---|---|
| `arranque.frio` / `arranque.reapertura` | Procesos web y API propios | API: 200 con cuerpo esperado; navegador: contenido visible | 5 | 120 s |
| `api.asgi.<operación>` | Aplicación dentro del proceso, base sintética | Estado y cuerpo esperados | 50 calientes, 5 fríos | 60 s |
| `api.http.<operación>` | Uvicorn propio en loopback | Igual | 50 calientes, 5 fríos | 60 s |
| `sql.<operación>` | Consultas envueltas y EXPLAIN aparte | Recuento de consultas y filas | 5 | 60 s |
| `perfil.<fase>` | Fases internas, diagnóstico | Resultado de la fase | 5 | 120 s |
| `web.<modo>.<perfil>.<pestaña>.<acción>` | Navegador, modo `fixtures` o `conectado` | Selector con contenido válido y pintado | 10 | 30 s |
| `escala.<n>.<operación>` | Cinco tamaños | La del escenario base | 20 rápidas, 5 frías | 600 s |
| `sync.<perfil>.<caso>` | Garmin falso; `representativo` conserva pausas y `acelerado` no | Recuentos esperados | 5 | 600 s |

Cardinalidad base: 500 actividades. Tamaños de escala: 100, 500, 2.500, 5.000 y 20.000.

## Orden

Arranque, API y SQL, perfiles, web, escala, sincronización. Una sola medición a la vez. Los perfiles de diagnóstico (cProfile, tracemalloc, EXPLAIN) no se mezclan con la línea base.
