# Plan candidato D — API por pestañas y redundancias

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P17, 0096/P18. C verificada; inventario P17 primero y análisis P18 antes de decidir eliminación.

## Diseño técnico

Mapear consumidores de los campos, distinguir datos globales y específicos, identificar redundancia semántica mediante comparación. Aprobar diseño de endpoints y migración de cliente generado, schemas runtime y ETags por versión; manejar carga, error, mutaciones e invalidación sin cascadas. Retirar endpoints antiguos solo si su contrato y consumidores lo permiten y está aprobado.

### P17 — Datos por pestaña (O06)

**Dependencias:** P15/P16, P18 para campos duplicados confirmados. **Rutas:** routers/schemas API, `docs/openapi-v1.json`, cliente generado y `frontend/src/`.

- P17-A: Matriz de los diez consumidores y campos por operación, datos compartidos, dependencias, frecuencia, caché y escrituras; definir contrato aprobado y presupuesto por pestaña.
- P17-B: Diseñar respuestas selectivas, agrupación de datos comunes, claves y versiones de caché, compatibilidad o migración explícita de clientes; evitar endpoints por componente sin necesidad.
- P17-C: Implementar backend y cliente coordinados, tipos OpenAPI regenerados por mecanismo oficial, carga inicial y navegación sin cascadas innecesarias; conservar invalidación y estados offline/no disponible existentes.
- P17-D: Escribir contratos, e2e de diez pestañas, escrituras con invalidación, errores, navegación rápida y compatibilidad acordada; preparar comparación de bytes y peticiones por tamaño.

Entregable: contratos aprobados, schemas, cliente, matriz de payloads.

Verificación de aceptación: 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad.

### P18 — Duplicidades reales entre respuestas (O07)

**Dependencias:** inventario P17, P15. No está demostrada aún la duplicidad semántica.

- P18-A: Comparar campos y valores de dashboard/vistas con fixture sintético, esquema, identidad, cardinalidad y propósito; diferenciar coincidencia de contenido de duplicidad semántica.
- P18-B: Cuantificar bytes redundantes y consumidores; proponer fuente única o referencia compartida únicamente para duplicación confirmada.
- P18-C: Aplicar cambio aprobado junto a contrato de P17, mantener versiones, estados y equivalencia; si no hay ganancia, no eliminar por estética.
- P18-D: Escribir comprobaciones campo a campo, compatibilidad y volumen; documentar campos que permanecen duplicados por necesidad.

Entregable: informe cuantitativo y cambio condicional.

Verificación de aceptación: reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado.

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

Carga inicial 7,4 MB con 500 → objetivo tentativo ≤1 MB en escenario comparable; 59 MB con 5000 como referencia de escala. Contratos y API check, diez pestañas, errores, 304 donde aplique, lecturas/escrituras y descarga bajo demanda. P18 se descarta con evidencia si duplicidad no confirmada.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
