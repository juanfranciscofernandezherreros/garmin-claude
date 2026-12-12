---
description: "Tareas candidatas C — Lectura eficiente del histórico y JSON"
---

# Tareas candidatas C

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P15, 0096/P16, 0096/P19); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P15 — Lectura eficiente del histórico (O04)

**Dependencias:** P12/P13, coordinar P16/P19. **Rutas:** `backend/app/repositories/garmin_data.py`, servicios de dashboard y vistas.

- [ ] T002 [P15-A] (0096/P15; FR-001) Mapear campos y detalle consumidos por cada cálculo, rango, plan y vista, con tests golden de referencia; distinguir datos imprescindibles de carga innecesaria.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.

- [ ] T003 [P15-B] (0096/P15; FR-001) Diseñar consultas/proyecciones selectivas y materialización por necesidad manteniendo consistencia transaccional y orden/fechas; no truncar histórico necesario para carga/forma.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.

- [ ] T004 [P15-C] (0096/P15; FR-001) Implementar lectura optimizada y adaptar consumidores internos aprobados; evitar N+1, medir filas/bytes y conservar resultados exactos o tolerancias explícitamente aprobadas.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.

- [ ] T005 [P15-D] (0096/P15; FR-001) Escribir pruebas de equivalencia de 100/500/2500/5000/20000 o límite, datos vacíos, métricas opcionales y detalles extensos; instrumentar CPU, RSS y lectura.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.


### P16 — Detalles de actividad bajo demanda (O05)

**Dependencias:** P15 y coordinación de contrato P17. **Rutas:** repositorio de actividades, API/schemas, cliente y vista Actividad.

- [ ] T006 [P16-A] (0096/P16; FR-002) Distinguir detalle usado por cálculos, resumen de lista y detalle solicitado; inventariar IDs, datos ausentes y requisitos de autorización local/usuario.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.

- [ ] T007 [P16-B] (0096/P16; FR-002) Diseñar lectura por ID y, si procede, endpoint/contrato versionado o adaptación compatible aprobada; no extraer datos imprescindibles del cálculo.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.

- [ ] T008 [P16-C] (0096/P16; FR-002) Integrar solicitud bajo demanda con caché por ID/versión, cancelación, loading/error y protección contra respuesta obsoleta al cambiar de actividad.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.

- [ ] T009 [P16-D] (0096/P16; FR-002) Escribir pruebas de ID válido/inexistente/otro usuario, datos parciales, cambio rápido, invalidación, detalle y comparación; medir bytes iniciales frente a detalle solicitado.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.


### P19 — Conversiones y serialización JSON (O08)

**Dependencias:** P15, P16; coordinar P17.

- [ ] T010 [P19-A] (0096/P19; FR-003) Identificar conversiones pg8000/JSON, materializaciones, Pydantic, serialización y parsing duplicados con evidencia de cProfile; separar tiempos solapados.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.

- [ ] T011 [P19-B] (0096/P19; FR-003) Diseñar representación única y conversiones mínimas preservando precisión, tipos, nulos, fechas y campos opcionales; no cambiar librerías sin justificación/aprobación.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.

- [ ] T012 [P19-C] (0096/P19; FR-003) Implementar eliminación de conversiones redundantes, evitar copias innecesarias y validar que no se filtran estructuras internas ni cambian contratos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.

- [ ] T013 [P19-D] (0096/P19; FR-003) Escribir tests de igualdad semántica, casos límite y estructuras grandes; preparar medición de CPU, heap, RSS, bytes y coste de serialización aislado.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.


## Fase 3 — Batería final agrupada

- [ ] T014 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-004)
- [ ] T015 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Comparar golden campo a campo, detalles existentes/no existentes, casos vacíos y límites, concurrencia y cinco tamaños o límites reproducibles. Reconstrucción 1–1,4 s → meta tentativa p50 ≤600 ms con 500; leer_todo 680 ms; CPU/RSS/bytes y no degradar detalle. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T016 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T017 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T018 V09: revisar evidencia de cada tarea T002–T013 y criterios SC-001, SC-002, SC-003; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T019 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-004)
- [ ] T020 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P15 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P16 | FR-002 | SC-002 | T006, T007, T008, T009 |
| 0096/P19 | FR-003 | SC-003 | T010, T011, T012, T013 |
| Transversal | FR-004 | SC-004 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
