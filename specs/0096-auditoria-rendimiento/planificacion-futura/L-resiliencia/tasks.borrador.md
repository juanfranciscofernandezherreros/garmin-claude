---
description: "Tareas candidatas L — Backups, restauración y migraciones"
---

# Tareas candidatas L

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P6); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P6 — Resiliencia, backups y migraciones

**Dependencias:** P5 para roles; sin usar base real sin autorización separada. **Rutas:** `backend/db/`, repositorios y CLI, documentación de instalación/operación.

- [ ] T002 [P6-A] (0096/P6; FR-001) Inventariar esquema, migraciones, estrategia existente y dependencias; establecer RPO/RTO y almacenamiento de copias como propuestas del propietario; identificar migraciones destructivas y prerequisitos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.

- [ ] T003 [P6-B] (0096/P6; FR-001) Diseñar backup/restauración local explícitos, validación de integridad, protección de datos y retención; probar solo clúster efímero con credenciales inventadas. No versionar dumps ni incluirlos en servicios externos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.

- [ ] T004 [P6-C] (0096/P6; FR-001) Diseñar registro/orden de migraciones, preflight, transacciones y rollback o restauración según tipo; validar idempotencia donde aplique y detectar versión incompatible. No ejecutar migraciones destructivas reales.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.

- [ ] T005 [P6-D] (0096/P6; FR-001) Preparar recuperación de caída de API/BD, mensajes útiles, runbook, tiempos de restauración y chequeos post-restauración; coordinar sync P11 sin ocultar fallos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.


## Fase 3 — Batería final agrupada

- [ ] T006 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-002)
- [ ] T007 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Backup de fixture → restaurar en otra instancia → checksums, recuentos y API; migrar versiones soportadas, fallo simulado y recuperación. Sin datos reales, sin volcar datos privados, limpieza de temporales. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T008 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T009 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T010 V09: revisar evidencia de cada tarea T002–T005 y criterios SC-001; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T011 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-002)
- [ ] T012 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P6 | FR-001 | SC-001 | T002, T003, T004, T005 |
| Transversal | FR-002 | SC-002 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
