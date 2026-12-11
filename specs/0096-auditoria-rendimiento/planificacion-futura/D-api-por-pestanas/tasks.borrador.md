---
description: "Tareas candidatas D — API por pestañas y redundancias"
---

# Tareas candidatas D

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P17, 0096/P18); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P17 — Datos por pestaña (O06)

**Dependencias:** P15/P16, P18 para campos duplicados confirmados. **Rutas:** routers/schemas API, `docs/openapi-v1.json`, cliente generado y `frontend/src/`.

- [ ] T002 [P17-A] (0096/P17; FR-001) Matriz de los diez consumidores y campos por operación, datos compartidos, dependencias, frecuencia, caché y escrituras; definir contrato aprobado y presupuesto por pestaña.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad.

- [ ] T003 [P17-B] (0096/P17; FR-001) Diseñar respuestas selectivas, agrupación de datos comunes, claves y versiones de caché, compatibilidad o migración explícita de clientes; evitar endpoints por componente sin necesidad.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad.

- [ ] T004 [P17-C] (0096/P17; FR-001) Implementar backend y cliente coordinados, tipos OpenAPI regenerados por mecanismo oficial, carga inicial y navegación sin cascadas innecesarias; conservar invalidación y estados offline/no disponible existentes.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad.

- [ ] T005 [P17-D] (0096/P17; FR-001) Escribir contratos, e2e de diez pestañas, escrituras con invalidación, errores, navegación rápida y compatibilidad acordada; preparar comparación de bytes y peticiones por tamaño.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad.


### P18 — Duplicidades reales entre respuestas (O07)

**Dependencias:** inventario P17, P15. No está demostrada aún la duplicidad semántica.

- [ ] T006 [P18-A] (0096/P18; FR-002) Comparar campos y valores de dashboard/vistas con fixture sintético, esquema, identidad, cardinalidad y propósito; diferenciar coincidencia de contenido de duplicidad semántica.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado.

- [ ] T007 [P18-B] (0096/P18; FR-002) Cuantificar bytes redundantes y consumidores; proponer fuente única o referencia compartida únicamente para duplicación confirmada.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado.

- [ ] T008 [P18-C] (0096/P18; FR-002) Aplicar cambio aprobado junto a contrato de P17, mantener versiones, estados y equivalencia; si no hay ganancia, no eliminar por estética.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado.

- [ ] T009 [P18-D] (0096/P18; FR-002) Escribir comprobaciones campo a campo, compatibilidad y volumen; documentar campos que permanecen duplicados por necesidad.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado.


## Fase 3 — Batería final agrupada

- [ ] T010 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-003)
- [ ] T011 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Carga inicial 7,4 MB con 500 → objetivo tentativo ≤1 MB en escenario comparable; 59 MB con 5000 como referencia de escala. Contratos y API check, diez pestañas, errores, 304 donde aplique, lecturas/escrituras y descarga bajo demanda. P18 se descarta con evidencia si duplicidad no confirmada. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T012 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T013 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T014 V09: revisar evidencia de cada tarea T002–T009 y criterios SC-001, SC-002; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T015 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-003)
- [ ] T016 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P17 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P18 | FR-002 | SC-002 | T006, T007, T008, T009 |
| Transversal | FR-003 | SC-003 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
