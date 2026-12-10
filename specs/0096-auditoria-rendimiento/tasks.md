---
description: "Tareas propuestas — auditoría integral de rendimiento 0096"
---

# Tareas: Auditoría integral de rendimiento

**Entrada**: spec.md, plan.md, research.md, data-model.md y quickstart.md de esta carpeta.

**Estado**: plan aprobado por el propietario el 2026-12-10; pendiente iniciar implementación tras las comprobaciones locales de T001. Ninguna tarea ejecutada. [X] solo tras verificación. No cambiar producción, datos reales, contratos ni optimizar.

## Fase 1: Preparación

- [ ] T001 Confirmar copia limpia, rama, HEAD, hooks, spec y plan aprobados; completar flujo local de Spec Kit y validar handoff si corresponde (AGENTS.md).
- [ ] T002 Inventariar operaciones y puntos de medición de backend/app/api/, backend/app/services/, backend/app/repositories/, frontend/src/ y harness existentes; documentar en research.md. (FR-002, FR-010)
- [ ] T003 Definir matriz, entorno, fecha, escenarios, método de percentiles, timeouts, orden y repetición en plan.md/evidencias/metodologia.md; no comparar entornos distintos. (FR-001, FR-009)

## Fase 2: Base común (bloquea historias)

- [ ] T004 Implementar guardas fail-closed y supervisor de BD efímera en backend/tests/performance/auditoria/aislamiento.py, reutilizando backend/tests/integration/pg_efimero.py; verificar identidad, puerto, credenciales sintéticas explícitas y sin fallback. (FR-004, FR-013)
- [ ] T005 Probar guardas con configuración ausente, real simulada, host externo, marcador incorrecto, puertos ocupados y errores de limpieza en backend/tests/performance/auditoria/test_aislamiento.py; no leer ni usar configuración real. (FR-013, FR-014)
- [ ] T006 Construir generador determinista y cardinalidades de cinco escenarios en backend/tests/performance/auditoria/fixtures.py; reutilizar fixtures existentes, semilla y fecha explícitas. (FR-007)
- [ ] T007 Verificar coherencia, determinismo, hash y tamaños en backend/tests/performance/auditoria/test_fixtures.py. (FR-007)
- [ ] T008 Crear formato JSON, recogida monotónica/CPU, estadísticas y comparabilidad en backend/tests/performance/auditoria/medidas.py; no almacenar datos privados. (FR-001, FR-009)
- [ ] T009 Probar estadística y esquema: muestras insuficientes, fallo/timeout, unidades, cero, resultados no comparables y sanitización en backend/tests/performance/auditoria/test_medidas.py. (FR-009, FR-014)
- [ ] T010 Implementar CLI/supervisor de perfiles smoke, base y completo en backend/tests/performance/auditoria/__main__.py, selección de capa, escenario y salida, registro de versiones y limpieza. (FR-001, FR-002, FR-013)

**Punto de control**: smoke y guardas verificados antes de cualquier medición conectada.

## Fase 3: Historia 1 — Línea base reproducible (P1)

- [ ] T011 [US1] Instrumentar externamente arranque del lanzador real o sus fases verificables en backend/tests/performance/auditoria/arranque.py; abortar si 5180/5182 ocupados, separar montaje, servicios, HTTP válido y primer contenido visible. (FR-003)
- [ ] T012 [US1] Medir ejecución en frío y reapertura caliente con datos sintéticos, sin modificar caché del SO; repetir selección equivalente; guardar evidencias/arranque.json. (FR-001, FR-003, FR-009; SC-001)
- [ ] T013 [US1] Documentar comandos, versiones y reproducción en quickstart.md y evidencias/metodologia.md, incluyendo exclusiones. (FR-001, FR-009; SC-001)

**Prueba independiente**: dos ejecuciones equivalentes de arranque con evidencia comparable y fases separadas.

## Fase 4: Historia 2 — PostgreSQL y backend (P1)

- [ ] T014 [US2] Medir ASGI y HTTP conectado de inventario de lecturas OpenAPI y escrituras aisladas representativas en backend/tests/performance/auditoria/api.py; estados, tamaños, tiempos y recursos. Reutilizar test_local_latency.py. (FR-005)
- [ ] T015 [US2] Instrumentar consultas, filas, volumen y planes SELECT EXPLAIN ANALYZE BUFFERS en backend/tests/performance/auditoria/sql.py sobre instancia sintética; no confundir tiempo de servidor con ida/vuelta. (FR-004)
- [ ] T016 [US2] Medir leer_todo, huella SQL, escaneo de código, caché, proyección de vistas, serialización, CPU y RSS en backend/tests/performance/auditoria/perfiles.py; perfilado separado de base. (FR-005, FR-010)
- [ ] T017 [US2] Verificar frío/caliente 200/304, fresco, invalidación, cambio de fecha, cambios sintéticos y concurrencia en backend/tests/performance/auditoria/test_cache.py; defectos documentados sin corregir en esta spec. (FR-005, FR-010, FR-013)
- [ ] T018 [US2] Ejecutar matriz normal de backend y SQL, incluyendo base vacía y no disponible simuladas; escribir evidencias/backend.json, evidencias/sql.json y planes sintéticos sanitizados. (FR-004, FR-005, FR-009; SC-002)

**Prueba independiente**: ejecutar solo perfil API/SQL y comprobar desglose y semántica de caché.

## Fase 5: Historia 3 — Frontend (P1)

- [ ] T019 [US3] Revisar frontend/tests/performance/benchmark.cjs y frontend/tests/lib/navegador.cjs, reutilizar instrumentación y conservar compatibilidad de referencia. (FR-002)
- [ ] T020 [US3] Preparar modo fixture/conectado a instancia sintética verificada y perfil temporal sin red externa en frontend/tests/performance/auditoria.cjs y supervisor de prueba; no apuntar al dashboard abierto. (FR-006, FR-013)
- [ ] T021 [US3] Medir diez pestañas, tres viewports y dos temas, carga útil, navegación e interacciones; condiciones de fin por UI, no sleeps fijos; gráficas, filtro y detalle donde apliquen. (FR-006)
- [ ] T022 [US3] Añadir mediciones de bundle/bytes, peticiones, LCP/CLS, latencia sintética, DOM y memoria, con CPU ×1/×4 separados; registrar métricas no disponibles. (FR-006, FR-009)
- [ ] T023 [US3] Validar harness con fixtures, errores, ausencia de datos y desconexión simulada; probar consistencia de resultados y que el producto no cambia. (FR-006, FR-013)
- [ ] T024 [US3] Ejecutar matriz frontend, repetir escenarios clave y guardar evidencias/frontend-fixtures.json, evidencias/frontend-conectado.json; comparar perfil histórico equivalente o justificar no comparabilidad. (FR-006, FR-009; SC-003)

**Prueba independiente**: perfil web en ambos modos con resultados o no aplicabilidad por combinación.

## Fase 6: Historia 4 — Escala y sincronización (P2)

- [ ] T025 [US4] Orquestar cinco tamaños en backend/tests/performance/auditoria/escala.py, reutilizando mediciones API/SQL y web representativas, reset aislado por tamaño y ANALYZE fuera de muestra. (FR-007)
- [ ] T026 [US4] Ejecutar matriz de escala y conservar evidencias/escala.json, incluidos límites reproducibles, tiempo, tamaño, CPU y memoria. (FR-007, FR-009; SC-004)
- [ ] T027 [US4] Reutilizar Garmin falso de backend/tests/integration/test_sync.py en backend/tests/performance/auditoria/sync.py; bloquear red y módulos reales antes de importación; modelar latencias/fallos, conservar pausas para perfil representativo. (FR-008, FR-013)
- [ ] T028 [US4] Verificar primera carga, incremental, repetición, fallo transitorio, timeout y concurrencia; separar perfil acelerado; comprobar conteos y estado sin tocar política sync. (FR-008, FR-013)
- [ ] T029 [US4] Medir y publicar evidencias/sync.json, separando tiempos externos simulados y procesamiento local. (FR-008, FR-009; SC-005)

**Prueba independiente**: perfil escala y sincronización por separado con BD y Garmin sintéticos.

## Fase 7: Historia 5 — Informe y prioridades (P2)

- [ ] T030 [US5] Consolidar línea base y matriz; comprobar integridad, comparabilidad, muestras y exclusiones; repetir selección si no se ha hecho. (FR-001, FR-009; SC-001)
- [ ] T031 [US5] Contrastar cada hipótesis de research.md y FR-010, distinguir confirmadas, descartadas y no concluyentes en informe-final.md. (FR-010, FR-012; SC-006)
- [ ] T032 [US5] Proponer presupuestos por escenario, perfil, estadístico y margen basado en variación; justificar objetivos no alcanzados y evitar gates absolutos en CI. (FR-011; SC-006)
- [ ] T033 [US5] Priorizar cambios futuros por impacto medido, esfuerzo, riesgo, dependencia y verificación; mantener P1–P9 abiertos y declarar qué no se midió. (FR-012, FR-014; SC-006)

**Prueba independiente**: reproducir selección desde informe y verificar correspondencia con evidencia.

## Fase 8: Registro y cierre (fija)

- [ ] T034 Ejecutar comprobar.py coherencia con fixtures y comprobaciones aplicables (topologia, contrato, reglas, retirado, git, etc.); registrar resultados, exclusiones y motivo; sin base real. (FR-014; SC-007)
- [ ] T035 Ejecutar comprobar.py ci y frontend api:check, tipos, lint, formato, Vitest, build y Playwright/axe; comprobar PostgreSQL efímero disponible, no considerar skip como éxito de integración. (FR-014; SC-007)
- [ ] T036 Revisar diez pestañas en navegador sintético, escritorio y 375 px, ambos temas, consola y scroll horizontal; documentar que no se abrió dashboard real. (FR-013, FR-014; SC-007)
- [ ] T037 Verificar diff sin cambios productivos, OpenAPI intacto, evidencias sintéticas sin secretos, ausencia de red y cierre de procesos propios. (FR-013, FR-014; SC-007, SC-008)
- [ ] T038 Actualizar ARQUITECTURA.md y README si cambia uso de pruebas; CHANGELOG.md con spec, ficheros y resultados; actualizar docs/criterios.md (FR y SC con evidencias), docs/fuente/historial.json y regenerar docs/ingenieria-inversa.html con docs/generar.py. (FR-014)
- [ ] T039 Revisar pendientes; no marcar resueltos P1–P9 ni 0085/P1. Validar comprobar.py specs, docs y git conforme al estado real. (FR-014)
- [ ] T040 Preparar handoff.md y commit de verificación; comprobar transferencia; Codex independiente audita metodología, evidencias, privacidad y equivalencia en audit.md. Corregir y reauditar si procede. (FR-014; SC-008)
- [ ] T041 Obtener aprobación del propietario y cerrar spec.md con registro; registrar verificación y actualizar specs/README.md si corresponde, regenerar documentación y comprobar cierre. Si cierre modifica artefactos fuera de audit/handoff, solicitar validación final del commit resultante según procedimiento vigente antes de integrar. (FR-014; SC-008)
- [ ] T042 Resumen de ficheros, commits y pruebas; no push, PR, merge ni etiquetas sin autorización específica. (FR-014)

## Dependencias y orden

Preparación → guardas y base común → US1/US2/US3 (medibles por separado tras base, compartiendo supervisor sin ediciones concurrentes) → US4 → US5 → verificación, auditoría y cierre. US4 reutiliza US2/US3. Un solo agente escritor. Cada tarea [X] solo tras comprobar, commits de fase tipo(0096): descripción y sin git add .
