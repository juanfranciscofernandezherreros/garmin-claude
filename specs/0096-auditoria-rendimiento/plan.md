# Plan de implementación: Auditoría integral de rendimiento

**Carpeta**: `specs/0096-auditoria-rendimiento/` | **Fecha**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Estado**: aprobado — por el propietario el 2026-12-10.

**Entrada**: spec aprobada, commit ac170db6bf8438bdb0a42406a2fbdf1795965913; producto de referencia 3d083df4e8fcdac34c8d8be8e2a4a665bd6f165d.

## Resumen

Medir antes de optimizar. Crear una batería reproducible de mediciones aisladas, ejecutar una línea base de extremo a extremo y producir un informe priorizado. No modificar código de producción, cálculos, contrato, esquema, sincronización, UI ni caché. Los cambios se limitan a infraestructura de pruebas y documentación; si la instrumentación exige tocar producción, detener esa parte y solicitar revisión de alcance. No introducir nuevos servicios ni dependencias sin justificación.

## Contexto técnico

- Python 3.14 del .venv, FastAPI, Pydantic, pg8000 y garminconnect. PostgreSQL efímero, nunca la base del usuario.
- React, TypeScript, Vite, TanStack Query, ECharts; Node 24, Playwright y CDP existentes.
- Entorno principal Windows 11 / PowerShell. CI Linux solo para verificaciones y smoke sintético; no comparar directamente tiempos de Windows y Linux.
- API y web de prueba en loopback, puertos libres comprobados, perfil de navegador temporal. Para medir el lanzador real usar 5180/5182 exclusivamente si ambos están libres y se ha garantizado la base sintética; si ocupados, abortar, nunca cerrar ni reutilizar procesos del usuario.
- Sincronización exclusivamente con Garmin simulado. No leer .env, .garmin_tokens, data/, base real ni servicios externos. No cambiar las pausas existentes.
- Reutilizar backend/tests/performance/test_local_latency.py (ASGI, siete muestras sin base), backend/tests/integration/pg_efimero.py, frontend/tests/performance/benchmark.cjs (cinco repeticiones, fixtures, viewport móvil y CPU ×4) y backend/tests/integration/test_sync.py (Garmin falso, parchea sleep). Separar las nuevas mediciones de las verificaciones rápidas existentes.

## Comprobación de la constitución (fases 0 y 1)

| Principio | Investigación / diseño |
|---|---|
| I. La media maratón manda | Cumple: fluidez del uso diario sin modificar el plan ni sus recomendaciones. |
| II. Privacidad de los datos de salud | Cumple en diseño: generación sintética, aislamiento fail-closed, sin Garmin real ni datos privados en evidencias. |
| III. Decide el usuario | Spec y plan aprobados por el propietario; presupuestos futuros sujetos a aceptación. |
| IV. En español | Cumple. |
| V. Un solo sitio para cada dato | Base efímera exclusiva de pruebas, no almacenamiento alternativo de producto. |
| VI. Una interfaz conectada | Frontend existente conectado a API de prueba, sin interfaz nueva. |
| VII. Verificado y documentado | Diseño de regresión, evidencias, auditoría y cierre; ejecución pendiente. |
| VIII. Git | Rama remota verificada; publicación documental solicitada por propietario tras explicitar la limitación de hooks. Hooks locales y flujo efectivo de Spec Kit pendientes antes de implementar. |
| IX. Colaboración | Planificación aprobada; implementación por Claude Code según AGENTS.md tras las comprobaciones locales pendientes; auditoría independiente por Codex en sesión nueva. |

## Fase 0 — investigación y decisiones

Ver [research.md](research.md). Confirmar inventario de operaciones OpenAPI, claves de caché y rutas de renderizado contra el commit de referencia. No dar por demostrado un cuello a partir del código. Probar primero si los harness existentes permiten aislar todas las fases sin cambios productivos.

## Fase 1 — diseño de medición

### Aislamiento y datos (FR-004, 007, 008, 013, 014)

Reutilizar BaseEfimera: crear clúster temporal, puerto no productivo (distinto de 5432), usuario de prueba y marcador inequívoco de instancia. El supervisor genera y transmite explícitamente variables sintéticas antes de importar módulos de aplicación; verifica host, puerto, identidad de instancia y base antes de cualquier operación. Nunca heredar una URL de producción ni permitir fallback a .env; comprobar que configuración ausente, marcador incorrecto o puerto ocupado abortan antes de acceder a la BD. Rechazar conexiones no loopback del harness; sustituir Garmin antes de importar sus CLI y registrar solo nombres de operación y contadores. Bloquear salida de red de los procesos de medición del producto; preparar herramientas y dependencias por separado. Cerrar solo procesos propios y limpiar temporales al finalizar o fallar. No registrar URL de conexión ni rutas privadas. Ver data-model.md.

Generar conjuntos deterministas de 100, 500, 2.500, 5.000 y 20.000 actividades con diarios, plan, métricas, notas, comidas, peso y detalle realista inventado. Fecha de referencia explícita para escenarios controlados; en arranque real, registrar fecha local sin modificar el reloj de producción. Registrar cardinalidades, semilla, distribución de tipos y tamaños, hash de fixtures y estadísticas PostgreSQL tras ANALYZE fuera de la medición. Comparar escenarios sin mezclar tamaño con otro cambio de configuración.

### Matriz de escenarios y métricas

| Capa | Escenario y medición |
|---|---|
| Arranque | Instalación/compilación previa separada; reapertura sin cambios, procesos fríos; disponibilidad HTTP con respuesta válida, primer dashboard y contenido visible. No confundir DCL con datos pintados. |
| SQL | Consultas por operación, tiempo de ejecución y transferencia, filas/bytes aproximados con método declarado; EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) solo en SELECT sintéticos relevantes. Planes fuera de medición base; no guardar valores sensibles. |
| API ASGI | Separar cálculo/serialización del transporte; inventario completo de endpoints de lectura y escrituras representativas en base aislada; estado y cuerpo esperado. |
| API HTTP | /health, /dashboard, /vistas, /comparacion, plan, notas, comidas, peso, báscula; comprobar inventario OpenAPI. Frío, caliente 200, dashboard 304, invalidación tras cambio, cambio de fecha, fresco y concurrencia representativa. No exigir 304 en rutas que no lo implementan. |
| Cálculos | Lectura, huella de BD, exploración de ficheros, composición dashboard, proyección de vistas, codificación JSON; distinguir tiempos inclusive/exclusive y no sumar fases anidadas. CPU, pico RSS, heap Python (diagnóstico separado). |
| Frontend | Fixture y API real sintética por separado. Diez pestañas × escritorio 1440×900, tableta 768×1024, móvil 375×812 × claro/oscuro. Carga visible por ruta, navegación desde Hoy, interacciones representativas, gráficas cuando existan, filtrado y detalle de Actividad, errores y estados vacíos. |
| Recursos web | Bytes transferidos y tamaño de bundle (bruto/comprimido, método declarado), peticiones, LCP/CLS en navegación inicial, latencia sintética de interacción (no INP de campo), DOM y memoria. CPU ×1 y ×4 en perfiles separados, no comparar emulación con dispositivo físico. |
| Escala | Cinco tamaños con operaciones clave: dashboard frío/caliente/304, vistas, comparación, listado/filtrado/detalle y carga visible; tiempo, tamaño, CPU y memoria, límites reproducibles. |
| Sync | Primera carga, incremental, repetición sin duplicar, fallo transitorio con recuperación existente o fallo declarado, timeout simulado y concurrencia. Llamadas, fases, escrituras, pausas, tiempo externo programado y local; conservar pausas reales en medición representativa. Simulación acelerada separada, nunca presentarla como duración real. |

### Metodología estadística (FR-001, 009, 011)

- Identificar commit de producto y harness, versiones runtime/BD/navegador, sistema, CPU/RAM, tipo de ejecución, fecha, energía/carga del equipo sin identificar persona, viewport/tema, configuración de throttling y datos. No versionar hostname ni usuario.
- Reloj monotónico de alta resolución; medir pared y CPU por separado. Calentamiento explícito (3 iteraciones de partida), caché fría mediante nueva instancia controlada, no borrar cachés del sistema ni datos del usuario. Mantener el mismo orden o rotación determinista en comparaciones.
- Operaciones rápidas: 50 muestras por escenario clave tras calentamiento; p50 y p95 nearest-rank y tamaño de muestra visible. p99 solo con al menos 200 muestras, preferiblemente 1.000, marcando incertidumbre; no publicar p95 con menos de 20. Matriz amplia: 10 muestras iniciales por combinación, ampliar casos lentos/variables a 30–50. Arranque/sync costosos: 5–10 repeticiones, p50, min/max y dispersión, sin percentiles altos insuficientes.
- Registrar todas las iteraciones, incluidos fallos y timeouts (separados de latencias exitosas), IQR y proporción de fallos. No eliminar outliers sin motivo y registro. Repetir selección en segunda sesión equivalente. Declarar no comparable si el entorno o ruido lo impide.
- Línea base sin perfilador y diagnóstico por separado con wrappers de prueba, cProfile, tracemalloc, RSS del SO y CDP; marcar métricas no disponibles y razón. Medir sobrecoste del perfilado. No añadir telemetría productiva.
- Presupuestos posteriores: proponer umbrales por perfil y percentil con margen basado en variación, incluyendo recursos; 50/500/800/50/100 ms son aspiraciones, no gates. CI únicamente smoke determinista y estructura del informe, no bloquear por milisegundos de hardware variable.

### Estructura propuesta

- backend/tests/performance/auditoria/: supervisor, guardas, generador, mediciones y tests del harness.
- frontend/tests/performance/benchmark.cjs: conservar compatibilidad histórica; auditoria.cjs: matriz UI y modos fixture/conectado.
- specs/0096-auditoria-rendimiento/: documentos SDD, evidencias/ (JSON agregado, matriz y comparaciones), informe-final.md; handoff.md y audit.md cuando corresponda.

Ubicación del harness sujeta a topología. Evitar duplicar generadores y servidores; extraer helpers de pruebas solo si facilita reutilización sin alterar verificaciones. No se necesitan cambios OpenAPI ni migraciones. Perfiles crudos temporales, evidencias versionadas solo sintéticas y sanitizadas.

## Fase 2 — ejecución, análisis y cierre

Seguir tasks.md, probar cada historia de manera independiente, registrar FR/SC y comandos. Informe por hallazgo: escenario, medición, contribución y variabilidad, hipótesis descartadas, propuesta, beneficio estimado (no medido), esfuerzo/riesgo, dependencia y verificación futura. No aplicar optimizaciones; pendientes P1–P9 se conservan. Auditoría independiente y aprobación del propietario antes de cerrar. Documentación de cierre según SDD, incluyendo criterios y documentación generada; no marcar pruebas pendientes como superadas.

## Seguimiento de complejidad

No se justifican nuevas infraestructuras ni cambios productivos. La matriz extendida es optativa para ejecuciones ordinarias y obligatoria para línea base; puede dividirse en sesiones comparables. Si surge nueva dependencia o acceso al entorno real, solicitar decisión antes de adoptarla.

## Aprobación

2026-12-10 — Aprobado expresamente por el propietario (ver registro de spec.md). Plan redactado y revisado estáticamente desde la conexión remota a petición del usuario, no resultado de ejecución local de $speckit-plan. La siguiente fase es implementación por Claude Code tras comprobar localmente los hooks, el flujo de Spec Kit y los requisitos de recepción (T001). No se han ejecutado tareas ni se autoriza PR o merge.
