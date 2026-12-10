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

## Inventario verificado (T002, 2026-12-10)

Contrastado con `docs/openapi-v1.json`, `backend/app/api/v1/` y `frontend/src/app/tabs.ts`. Lectura de código; sin acceso a datos.

### Operaciones de la API (23 en OpenAPI, bajo `/api/v1`)

| Método y ruta | Fase que ejerce | Fuente | Escenario |
|---|---|---|---|
| GET /health | Solo FastAPI y defensas | v1/dashboard.py | Arranque y caliente |
| GET /dashboard | Huella SQL + escaneo de código; en fallo, `leer_todo` + plan + cálculo + serialización | v1/dashboard.py, services/dashboard_cache.py | Frío, 200 caliente, 304, `fresco`, invalidación, fecha |
| GET /vistas | Misma caché; compone vistas una vez por versión; no responde 304 | v1/vistas.py, services/vistas_service.py | Frío, caliente, invalidación |
| GET /comparacion?a&b | Usa el dashboard cacheado | v1/vistas.py | Válida, iguales (422), inexistente (404) |
| GET /notas, /comidas, /peso, /bascula | Una conexión nueva y un SELECT | repositories/ | Con datos y vacío |
| GET /plan | Lee el plan, lo resuelve y calcula su versión | services/plan_service.py | Con plan |
| POST/PATCH/DELETE /notas y /comidas | Escritura simple | repositories/notas.py, comidas.py | Crear, cambiar, borrar |
| PUT/DELETE /peso/{fecha} y /bascula/{fecha} | Escritura (la báscula, en transacción) | repositories/peso.py | Escribir y borrar |
| PATCH /plan, PUT/DELETE /plan/{seccion}/{clave} | Bloqueo de tabla, validación del plan entero, escritura | repositories/training_plan.py | Cambio válido y versión obsoleta |
| POST /sync | Lanza `garmin_sync.py` y `garmin_details.py` como procesos | services/sync_launcher.py | Solo en la historia 4, con Garmin falso |

### Pestañas (10)

Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso (`#/<ruta>`). Todas piden `/dashboard` y/o `/vistas`; Notas y Nutrición además `/notas` y `/comidas`. El final útil de una carga es: hay un `h2` en `main` y no queda ningún `[role="status"] .sr-only` (el criterio de `tests/lib/navegador.cjs`).

### Límites de observabilidad sin tocar producción

- CPU y memoria de la API: solo desde fuera del proceso (HTTP) o llamando a la aplicación dentro del proceso del harness (ASGI).
- Fases internas: envolviendo funciones desde el harness (`leer_todo`, `huella.leer`, `codigo_en_disco`, `componer`, serialización).
- SQL: envolviendo `pg8000.native.Connection.run`. El tiempo es de ida y vuelta, no de servidor; este se obtiene aparte con EXPLAIN.
- La API solo admite el origen `127.0.0.1:5180`: la medición web conectada necesita ese puerto libre; si está ocupado, se aborta.
- `connection._variable` recurre a `.env` si falta una variable: el harness las define siempre y además bloquea la apertura de `.env`, `.garmin_tokens` y `data/`.

## Instrumentación web: qué se reutiliza (T019)

**Referencia histórica** (`frontend/tests/performance/benchmark.cjs` y `referencia.json`, specs 0093/0094): Edge por CDP, móvil 375×812 con CPU ×4, caché desactivada, 5 ejecuciones y mediana; fixtures guardados con el reloj fijado en el 8/12/2026. Finales: `domContentLoaded` («arranque»), `LISTA` («carga»), y condiciones de DOM para cambio de pestaña, gráfica y filtro.

**Hoy no se puede ejecutar:** `tests/lib/servidor_fixtures.py` termina con `AttributeError` (usa `comprobar._buscar_navegador`, retirada). Queda como pendiente 0096/P10; esta spec no lo corrige. Por eso `referencia.json` no se compara con nada medido aquí.

**Se reutiliza:** el criterio `LISTA`, el cronometraje de acción a pintado, el reloj fijo, y las clases y respuestas del servidor de fixtures (importadas desde `auditoria/fixtures_web.py`). El comando histórico y sus ficheros no se tocan.

**Es distinto:** `auditoria.cjs` usa Playwright con un contexto nuevo por muestra, exige que la pestaña esté marcada como activa (la dirección cambia antes de pintar) y trata la pantalla de error como fallo. Sus tiempos no son comparables con los históricos aunque el perfil móvil ×4 se parezca.
