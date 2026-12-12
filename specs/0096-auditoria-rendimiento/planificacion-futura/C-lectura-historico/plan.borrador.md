# Plan candidato C — Lectura eficiente del histórico y JSON

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P15, 0096/P16, 0096/P19. B verificada; acordar interfaz de detalle con D sin depender de un contrato aún inexistente.

## Diseño técnico

Inventariar campos usados por cada cálculo y distinguir proyección/resumen/detalle. Mantener snapshot consistente y orden. Separar recuperación selectiva de detalle con repositorio dedicado, evitando N+1. Reutilizar conversiones solo con identidad/versionado correcto; mantener equivalencia de números, fechas y plan. Si cambia un contrato público, detener esa parte hasta aprobación explícita en la spec correspondiente.

### P15 — Lectura eficiente del histórico (O04)

**Dependencias:** P12/P13, coordinar P16/P19. **Rutas:** `backend/app/repositories/garmin_data.py`, servicios de dashboard y vistas.

- P15-A: Mapear campos y detalle consumidos por cada cálculo, rango, plan y vista, con tests golden de referencia; distinguir datos imprescindibles de carga innecesaria.
- P15-B: Diseñar consultas/proyecciones selectivas y materialización por necesidad manteniendo consistencia transaccional y orden/fechas; no truncar histórico necesario para carga/forma.
- P15-C: Implementar lectura optimizada y adaptar consumidores internos aprobados; evitar N+1, medir filas/bytes y conservar resultados exactos o tolerancias explícitamente aprobadas.
- P15-D: Escribir pruebas de equivalencia de 100/500/2500/5000/20000 o límite, datos vacíos, métricas opcionales y detalles extensos; instrumentar CPU, RSS y lectura.

Entregable: repositorio/servicios optimizados, mapa de campos y golden tests.

Verificación de aceptación: leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.

### P16 — Detalles de actividad bajo demanda (O05)

**Dependencias:** P15 y coordinación de contrato P17. **Rutas:** repositorio de actividades, API/schemas, cliente y vista Actividad.

- P16-A: Distinguir detalle usado por cálculos, resumen de lista y detalle solicitado; inventariar IDs, datos ausentes y requisitos de autorización local/usuario.
- P16-B: Diseñar lectura por ID y, si procede, endpoint/contrato versionado o adaptación compatible aprobada; no extraer datos imprescindibles del cálculo.
- P16-C: Integrar solicitud bajo demanda con caché por ID/versión, cancelación, loading/error y protección contra respuesta obsoleta al cambiar de actividad.
- P16-D: Escribir pruebas de ID válido/inexistente/otro usuario, datos parciales, cambio rápido, invalidación, detalle y comparación; medir bytes iniciales frente a detalle solicitado.

Entregable: acceso selectivo, cliente y tests de contrato si corresponde.

Verificación de aceptación: equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.

### P19 — Conversiones y serialización JSON (O08)

**Dependencias:** P15, P16; coordinar P17.

- P19-A: Identificar conversiones pg8000/JSON, materializaciones, Pydantic, serialización y parsing duplicados con evidencia de cProfile; separar tiempos solapados.
- P19-B: Diseñar representación única y conversiones mínimas preservando precisión, tipos, nulos, fechas y campos opcionales; no cambiar librerías sin justificación/aprobación.
- P19-C: Implementar eliminación de conversiones redundantes, evitar copias innecesarias y validar que no se filtran estructuras internas ni cambian contratos.
- P19-D: Escribir tests de igualdad semántica, casos límite y estructuras grandes; preparar medición de CPU, heap, RSS, bytes y coste de serialización aislado.

Entregable: cambios selectivos, pruebas y perfil comparativo.

Verificación de aceptación: reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.

## Decisiones, riesgos y alternativas

Confirmar rutas propuestas contra el árbol vigente. Separar hipótesis de decisiones aprobadas. Si una mejora es condicional, medir la causa antes de modificar; si el beneficio no se confirma, proponer descarte y obtener decisión. Evitar nuevas dependencias, cambios de contrato y migraciones no aprobadas. Usar las tareas de preparación para fijar entradas, salidas, errores, compatibilidad y mecanismo de reversión no destructivo. Mantener el comportamiento vigente como referencia.

## Comprobación de la constitución (preliminar)

| Principio | Diseño / condición a verificar |
|---|---|
| I. Media maratón | Conservar resultados, fechas, plan y precisión deportiva. |
| II. Privacidad | Solo datos sintéticos, guardas fail-closed y evidencias sanitizadas. |
| III. Decide el usuario | Aprobaciones pendientes; objetivos y decisiones de alcance sujetos al propietario. |
| IV. Español | Documentos, tareas y commits en español. |
| V. Un solo sitio por dato | No crear fuentes alternativas sin decisión; mantener coherencia. |
| VI. Una interfaz conectada | Conservar interfaz vigente y contratos aprobados. |
| VII. Verificado y documentado | Batería final por spec, evidencia y documentación oficial. |
| VIII. Git | Nueva rama mediante Spec Kit, hooks, commits, sin integración no autorizada. |
| IX. Colaboración | Codex planifica/audita; Claude implementa y entrega handoff. |

## Verificación y metodología

Comparar golden campo a campo, detalles existentes/no existentes, casos vacíos y límites, concurrencia y cinco tamaños o límites reproducibles. Reconstrucción 1–1,4 s → meta tentativa p50 ≤600 ms con 500; leer_todo 680 ms; CPU/RSS/bytes y no degradar detalle.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
