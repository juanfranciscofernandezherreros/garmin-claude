---
description: "Tareas candidatas J — Eficacia de pruebas y CI"
---

# Tareas candidatas J

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P4, 0096/P7); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P4 — Eficacia de pruebas

**Dependencias:** A y cambios de producto que deban cubrirse; coordinar P7.

- [ ] T002 [P4-A] (0096/P4; FR-001) Inventariar pruebas y medir cobertura por módulo y rama con herramienta aprobada; localizar casos críticos sin prueba y falsos positivos, no imponer 100% artificial.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.

- [ ] T003 [P4-B] (0096/P4; FR-001) Añadir tests de propiedades para cálculos/plan/fechas/invariantes, datos faltantes, límites y transacciones; conservar fixtures deterministas, sin salud real.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.

- [ ] T004 [P4-C] (0096/P4; FR-001) Añadir contratos runtime y casos de error, concurrencia, invalidación, sincronización falsa, migración/restauración y guardas según cambios aprobados; evitar duplicación de suites.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.

- [ ] T005 [P4-D] (0096/P4; FR-001) Evaluar mutación en módulos críticos con presupuesto de tiempo y herramienta aprobada; revisar mutantes supervivientes y reforzar tests de comportamiento, no de implementación incidental.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.


### P7 — CI y prevención de regresiones

**Dependencias:** P10/P27/P28, P4; vincular pendiente 0085/P1 solo si resuelto.

- [ ] T006 [P7-A] (0096/P7; FR-002) Inspeccionar workflow `.github/workflows/ci.yml`, nombres estables de checks y reglas de protección vigentes; confirmar si hay otros mecanismos antes de afirmar ausencia de protección.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.

- [ ] T007 [P7-B] (0096/P7; FR-002) Preparar checks de regresión deterministas: bytes por escenario, conexiones/consultas, esquema de evidencia, equivalencia funcional, fixtures y ausencia de accesos reales; evitar thresholds absolutos ruidosos de tiempo.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.

- [ ] T008 [P7-C] (0096/P7; FR-002) Diseñar job de performance optativo/reproducible, artefactos agregados sin datos privados y comparaciones por entorno; revisar cache de dependencias, tiempos y permisos mínimos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.

- [ ] T009 [P7-D] (0096/P7; FR-002) Proponer activar checks requeridos de GitHub con autorización administrativa separada; documentar fallo, reejecución y política de excepciones. No alterar rulesets ni permisos por iniciativa propia.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.


## Fase 3 — Batería final agrupada

- [ ] T010 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-003)
- [ ] T011 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Cobertura y mutación antes/después comparables, regresiones deliberadas detectadas, suite final y workflow normal. Confirmar reglas obligatorias con evidencia de configuración y ejecución autorizada; 0085/P1 solo hecho si realmente resuelto. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T012 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T013 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T014 V09: revisar evidencia de cada tarea T002–T009 y criterios SC-001, SC-002; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T015 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-003)
- [ ] T016 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P4 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P7 | FR-002 | SC-002 | T006, T007, T008, T009 |
| Transversal | FR-003 | SC-003 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
