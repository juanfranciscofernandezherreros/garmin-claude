# Plan candidato N — Simplificación y auditoría final de madurez

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P1, 0096/P2, 0096/P9. Bloques aplicables verificados; revisar padres y pendientes residuales, no reimplementar hijos.

## Diseño técnico

Consolidar evidencia de los hijos P12–P26 y resultados P8; verificar invariantes backend/frontend de extremo a extremo. Simplificar documentación con una fuente canónica por dato y generación oficial, sin borrar historial ni debilitar gobernanza. Reevaluar arquitectura, pruebas, seguridad, recuperación, UX y rendimiento con evidencia, no con aspiraciones.

### P1 — Backend, SQL, caché y cálculos (padre)

**Dependencias:** P12–P20 y aportaciones backend de P21. **Responsabilidad:** coordinar y verificar, no duplicar código de los hijos.

- P1-A: Inventariar endpoints, dependencias de datos, conexiones, invalidación, fases SQL/JSON y cálculos; conservar referencia 0096 y mapear a hijos.
- P1-B: Definir invariantes: igualdad de resultados deportivos, plan, fechas, usuarios, transacciones, errores, ETag y contratos aprobados; asignar responsabilidad a cada spec.
- P1-C: Consolidar arquitectura resultante, retirar caminos redundantes solo después de comprobar que no tienen consumidores y documentar alcance no resuelto.
- P1-D: Preparar matriz final de comparación API, SQL, CPU/RSS, bytes, escala y caché con evidencias por hijo.

Entregable: mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.

Verificación de aceptación: equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.

### P2 — Frontend, carga y renderizados (padre)

**Dependencias:** P16–P18, P21–P26 y resultados P8.

- P2-A: Inventariar diez pestañas, fuentes de datos, queries, componentes, gráficas, estados vacíos, errores, accesibilidad y flujos de escritura existentes.
- P2-B: Coordinar contratos y caché cliente con P17, y seleccionar acciones representativas con selectores semánticos y datos inventados.
- P2-C: Consolidar las mejoras UI sin rediseñar ni eliminar funcionalidades sin aprobación; documentar compatibilidad de rutas y comportamiento.
- P2-D: Preparar matriz de comparación 10 pestañas × 3 tamaños × 2 temas × 2 modos; identificar perfiles CPU ×1/×4 separados.

Entregable: matriz UI, mapa de datos, resultados de cada hijo.

Verificación de aceptación: navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.

### P9 — Simplificación y auditoría final de madurez

**Dependencias:** resto de bloques aplicables, aceptación de riesgos pendientes.

- P9-A: Revisar duplicación de documentación, reglas, scripts, artefactos generados y referencias históricas; identificar única fuente de verdad y archivos que realmente pueden retirarse.
- P9-B: Simplificar sin destruir historial SDD, evidencias ni trazabilidad; mantener documentación generada a partir de sus fuentes y comandos públicos existentes. No reescribir historia Git.
- P9-C: Consolidar operación diaria, instalación, backup, recuperación, pruebas y arquitectura con procedimientos comprobables; revisar pendientes, riesgos y decisiones explícitas del propietario.
- P9-D: Preparar auditoría final comparando con main de referencia 0095 y resultados 0096, seguridad, calidad, rendimiento, mantenimiento y UX; separar cambios medidos de valoración cualitativa.

Entregable: documentación coherente, informe comparativo y registro de pendientes restantes.

Verificación de aceptación: comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.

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

Comparativa global API, SQL, memoria, bytes, escala y matriz UI; pruebas golden/contratos/CI/docs/arquitectura; auditoría independiente. P1/P2 solo hecho si hijos y alcance restante realmente verificados; P9 con informe honesto de riesgos, sin declarar 10/10 automáticamente.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
