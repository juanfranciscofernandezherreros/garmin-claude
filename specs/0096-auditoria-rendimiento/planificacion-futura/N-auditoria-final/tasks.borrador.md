---
description: "Tareas candidatas N — Simplificación y auditoría final de madurez"
---

# Tareas candidatas N

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P1, 0096/P2, 0096/P9); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P1 — Backend, SQL, caché y cálculos (padre)

**Dependencias:** P12–P20 y aportaciones backend de P21. **Responsabilidad:** coordinar y verificar, no duplicar código de los hijos.

- [ ] T002 [P1-A] (0096/P1; FR-001) Inventariar endpoints, dependencias de datos, conexiones, invalidación, fases SQL/JSON y cálculos; conservar referencia 0096 y mapear a hijos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.

- [ ] T003 [P1-B] (0096/P1; FR-001) Definir invariantes: igualdad de resultados deportivos, plan, fechas, usuarios, transacciones, errores, ETag y contratos aprobados; asignar responsabilidad a cada spec.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.

- [ ] T004 [P1-C] (0096/P1; FR-001) Consolidar arquitectura resultante, retirar caminos redundantes solo después de comprobar que no tienen consumidores y documentar alcance no resuelto.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.

- [ ] T005 [P1-D] (0096/P1; FR-001) Preparar matriz final de comparación API, SQL, CPU/RSS, bytes, escala y caché con evidencias por hijo.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.


### P2 — Frontend, carga y renderizados (padre)

**Dependencias:** P16–P18, P21–P26 y resultados P8.

- [ ] T006 [P2-A] (0096/P2; FR-002) Inventariar diez pestañas, fuentes de datos, queries, componentes, gráficas, estados vacíos, errores, accesibilidad y flujos de escritura existentes.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.

- [ ] T007 [P2-B] (0096/P2; FR-002) Coordinar contratos y caché cliente con P17, y seleccionar acciones representativas con selectores semánticos y datos inventados.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.

- [ ] T008 [P2-C] (0096/P2; FR-002) Consolidar las mejoras UI sin rediseñar ni eliminar funcionalidades sin aprobación; documentar compatibilidad de rutas y comportamiento.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.

- [ ] T009 [P2-D] (0096/P2; FR-002) Preparar matriz de comparación 10 pestañas × 3 tamaños × 2 temas × 2 modos; identificar perfiles CPU ×1/×4 separados.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.


### P9 — Simplificación y auditoría final de madurez

**Dependencias:** resto de bloques aplicables, aceptación de riesgos pendientes.

- [ ] T010 [P9-A] (0096/P9; FR-003) Revisar duplicación de documentación, reglas, scripts, artefactos generados y referencias históricas; identificar única fuente de verdad y archivos que realmente pueden retirarse.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.

- [ ] T011 [P9-B] (0096/P9; FR-003) Simplificar sin destruir historial SDD, evidencias ni trazabilidad; mantener documentación generada a partir de sus fuentes y comandos públicos existentes. No reescribir historia Git.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.

- [ ] T012 [P9-C] (0096/P9; FR-003) Consolidar operación diaria, instalación, backup, recuperación, pruebas y arquitectura con procedimientos comprobables; revisar pendientes, riesgos y decisiones explícitas del propietario.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.

- [ ] T013 [P9-D] (0096/P9; FR-003) Preparar auditoría final comparando con main de referencia 0095 y resultados 0096, seguridad, calidad, rendimiento, mantenimiento y UX; separar cambios medidos de valoración cualitativa.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.


## Fase 3 — Batería final agrupada

- [ ] T014 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-004)
- [ ] T015 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Comparativa global API, SQL, memoria, bytes, escala y matriz UI; pruebas golden/contratos/CI/docs/arquitectura; auditoría independiente. P1/P2 solo hecho si hijos y alcance restante realmente verificados; P9 con informe honesto de riesgos, sin declarar 10/10 automáticamente. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T016 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T017 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T018 V09: revisar evidencia de cada tarea T002–T013 y criterios SC-001, SC-002, SC-003; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T019 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-004)
- [ ] T020 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P1 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P2 | FR-002 | SC-002 | T006, T007, T008, T009 |
| 0096/P9 | FR-003 | SC-003 | T010, T011, T012, T013 |
| Transversal | FR-004 | SC-004 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
