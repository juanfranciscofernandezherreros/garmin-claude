# Investigación de planificación — 0096

Estado: revisión estática, no benchmark ejecutado. Producto 3d083df; spec ac170db.

| Hallazgo comprobado en código | Hipótesis a medir | Decisión |
|---|---|---|
| backend/app/repositories/garmin_data.py, leer_todo, recupera históricos completos | Coste creciente de SQL, materialización y JSON | Cinco tamaños, filas, bytes, CPU, RSS, planes de consulta. No paginar todavía. |
| backend/app/services/dashboard_cache.py ejecuta codigo_en_disco() y huella incluso en lecturas cacheadas | Coste fijo del hit y contención del cerrojo | Separar huella SQL, escaneo de archivos, hit 200/304 y miss, concurrencia. |
| backend/app/repositories/huella.py usa count/max de tablas | Escaneo con volumen; invalidación incompleta en cambios particulares | Medir y probar actualización/inserción/borrado sintéticos; no modificar algoritmo. |
| /dashboard y /vistas devuelven conjuntos amplios | Payload redundante, serialización y parsing | Medir bytes y fases por ruta y secuencia conjunta; no asumir duplicidad semántica. |
| frontend/tests/performance/benchmark.cjs mide 5 muestras, fixtures y CPU ×4 a 375 px | No representa PostgreSQL ni toda la matriz | Mantener referencia histórica y extender mediante reutilización; no mezclar metodologías. |
| backend/tests/performance/test_local_latency.py usa ASGI con respuesta inventada | Excluye transporte y BD | Mantener smoke, añadir perfil HTTP conectado y perfilado de capas. |
| backend/tests/integration/pg_efimero.py crea clúster temporal y configura variables | Reutilizable, pero requiere comprobar herramientas, identidad y no fallback | Guardas fail-closed y pruebas de aislamiento. No conectar a 5432. |
| backend/tests/integration/test_sync.py sustituye Garmin y sleep | La duración existente excluye pausas | Separar perfil funcional acelerado de medición con pausas y latencias configuradas. |
| backend/app/cli/servidor_local.py usa 5180/5182 y puede abrir instancia existente | Riesgo de medir dashboard del usuario | Comprobar ambos libres, abortar si ocupados, supervisar procesos propios y asegurar configuración sintética. |
| frontend/src/api/etagCache.ts retiene cuerpos por URL | Memoria y navegación dependientes del volumen | Medir memoria, bytes, hit y comportamiento ante invalidación. |

## Referencia histórica no comparable automáticamente

Spec 0094: carga con datos 1192 ms, filtrado 534,5 ms, navegación 28,8 ms, gráfica 22,6 ms; cinco muestras, fixtures y CPU ×4. Repetir perfil equivalente si es posible, documentar cambios 0095 y no tratar esos tiempos como medición actual.

## Alternativas

- Preferir librería estándar Python, pg8000, PostgreSQL, Playwright/CDP ya instalados; no introducir k6, Redis, py-spy ni servicios externos salvo evidencia de necesidad y autorización.
- Instrumentación por wrappers de pruebas y perfiles diagnósticos; no middleware de producción.
- ASGI, HTTP y navegador son complementarios; no inferir uno a partir de otro.
- Medir versión de producción intacta con datos inventados; no optimizar al detectar el primer cuello.
