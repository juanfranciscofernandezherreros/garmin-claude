# Plan candidato A — Infraestructura de medición fiable

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P10, 0096/P27, 0096/P28. 0096 incorporada o referencia disponible mediante proceso autorizado. P4/P7 quedan abiertos.

## Diseño técnico

Reutilizar el harness de 0096; recuperar el helper de navegador vigente sin duplicarlo, definir identidad reproducible del medidor y separar el build frío del artefacto local. La procedencia se fija antes de medir. Usar clúster/puertos/perfiles temporales propios. No modificar evidencias históricas ni reabrir A-001/A-002 como si fueran nuevas incidencias.

### P10 — Reparar benchmark histórico

**Dependencias:** A. **Rutas:** `frontend/tests/lib/servidor_fixtures.py`, `frontend/tests/lib/navegador.cjs`, `frontend/tests/performance/benchmark.cjs`.

- P10-A: Localizar referencia obsoleta `comprobar._buscar_navegador` y mecanismo actual de descubrimiento de navegador; reproducir de forma estática el flujo y error documentado.
- P10-B: Reutilizar detector existente o extraer helper de pruebas mínimo; conservar contrato de servidor fixture y puertos propios.
- P10-C: Mantener CLI histórica, metodología 5 muestras y CPU ×4; separar nueva metodología si no es comparable; añadir casos de navegador ausente/puerto ocupado y limpieza.
- P10-D: Preparar comando documentado de ejecución y comparación con 0093/0094 solo si las condiciones son equivalentes.

Entregable: benchmark reparado, pruebas y guía.

Verificación de aceptación: ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.

### P27 — Procedencia reproducible de mediciones

**Dependencias:** A, antes de nuevas comparaciones. **Rutas:** `backend/tests/performance/auditoria/medidas.py`, supervisor, data-model y guía.

- P27-A: Definir identidad de ejecución: SHA completo de producto/medidor, versión del formato, estado de trabajo y hash de archivos permitidos del harness/fixtures; no leer .env, data/ ni paths privados.
- P27-B: Implementar modo reproducible que exija commit identificable y árbol permitido limpio, o capture huella explícita de cambios autorizados; no presentar dirty run como reproducible desde HEAD.
- P27-C: Registrar entorno, semilla, fecha, cardinalidades, configuración, comando sanitizado, n y método; actualizar validación/esquema de evidencia compatible o versionado.
- P27-D: Escribir casos de commit limpio, dirty, hash cambiado, archivo no permitido, sanitización y comparación no equivalente; preparar repetición seleccionada de baseline futura.

Entregable: metadatos verificables, tests, guía y evidencias nuevas identificables.

Verificación de aceptación: reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.

### P28 — Aislar compilación en frío

**Dependencias:** A, antes de comparar P21. **Rutas:** `backend/tests/performance/auditoria/arranque.py`, `frontend/montaje.py` y harness.

- P28-A: Identificar uso de `frontend/dist-react/.huella`, salida real y efecto de build fallido según A-001; definir carpeta temporal de compilación con dependencias existentes de forma segura.
- P28-B: Adaptar harness para build y marcas exclusivamente en destino propio; si requiere cambio de producción, crear spec explícita y aprobarlo, no cambiarlo encubiertamente.
- P28-C: Asegurar propiedad de temporales/procesos, limpieza en éxito/fallo y no modificar ni borrar build local preexistente; mantener condiciones de medición realistas y distinguir preparación de cronómetro.
- P28-D: Escribir tests con build preexistente ficticio, compilación exitosa/fallida, excepción y puertos ocupados; preparar evidencia de integridad y repetición.

Entregable: compilación aislada, tests y guía.

Verificación de aceptación: hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.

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

Benchmark histórico ejecutable; manifest SHA completo, dirty y huella verificable; comparar hashes de artefactos antes/después, incluso en fallo. Pruebas negativas de guardas antes de cualquier ejecución conectada. Una ejecución nueva y repetición equivalente, no repetir la CI de 0096.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
