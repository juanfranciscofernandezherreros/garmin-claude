---
description: "Tareas candidatas A — Infraestructura de medición fiable"
---

# Tareas candidatas A

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P10, 0096/P27, 0096/P28); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P10 — Reparar benchmark histórico

**Dependencias:** A. **Rutas:** `frontend/tests/lib/servidor_fixtures.py`, `frontend/tests/lib/navegador.cjs`, `frontend/tests/performance/benchmark.cjs`.

- [ ] T002 [P10-A] (0096/P10; FR-001) Localizar referencia obsoleta `comprobar._buscar_navegador` y mecanismo actual de descubrimiento de navegador; reproducir de forma estática el flujo y error documentado.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.

- [ ] T003 [P10-B] (0096/P10; FR-001) Reutilizar detector existente o extraer helper de pruebas mínimo; conservar contrato de servidor fixture y puertos propios.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.

- [ ] T004 [P10-C] (0096/P10; FR-001) Mantener CLI histórica, metodología 5 muestras y CPU ×4; separar nueva metodología si no es comparable; añadir casos de navegador ausente/puerto ocupado y limpieza.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.

- [ ] T005 [P10-D] (0096/P10; FR-001) Preparar comando documentado de ejecución y comparación con 0093/0094 solo si las condiciones son equivalentes.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.


### P27 — Procedencia reproducible de mediciones

**Dependencias:** A, antes de nuevas comparaciones. **Rutas:** `backend/tests/performance/auditoria/medidas.py`, supervisor, data-model y guía.

- [ ] T006 [P27-A] (0096/P27; FR-002) Definir identidad de ejecución: SHA completo de producto/medidor, versión del formato, estado de trabajo y hash de archivos permitidos del harness/fixtures; no leer .env, data/ ni paths privados.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.

- [ ] T007 [P27-B] (0096/P27; FR-002) Implementar modo reproducible que exija commit identificable y árbol permitido limpio, o capture huella explícita de cambios autorizados; no presentar dirty run como reproducible desde HEAD.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.

- [ ] T008 [P27-C] (0096/P27; FR-002) Registrar entorno, semilla, fecha, cardinalidades, configuración, comando sanitizado, n y método; actualizar validación/esquema de evidencia compatible o versionado.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.

- [ ] T009 [P27-D] (0096/P27; FR-002) Escribir casos de commit limpio, dirty, hash cambiado, archivo no permitido, sanitización y comparación no equivalente; preparar repetición seleccionada de baseline futura.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.


### P28 — Aislar compilación en frío

**Dependencias:** A, antes de comparar P21. **Rutas:** `backend/tests/performance/auditoria/arranque.py`, `frontend/montaje.py` y harness.

- [ ] T010 [P28-A] (0096/P28; FR-003) Identificar uso de `frontend/dist-react/.huella`, salida real y efecto de build fallido según A-001; definir carpeta temporal de compilación con dependencias existentes de forma segura.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.

- [ ] T011 [P28-B] (0096/P28; FR-003) Adaptar harness para build y marcas exclusivamente en destino propio; si requiere cambio de producción, crear spec explícita y aprobarlo, no cambiarlo encubiertamente.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.

- [ ] T012 [P28-C] (0096/P28; FR-003) Asegurar propiedad de temporales/procesos, limpieza en éxito/fallo y no modificar ni borrar build local preexistente; mantener condiciones de medición realistas y distinguir preparación de cronómetro.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.

- [ ] T013 [P28-D] (0096/P28; FR-003) Escribir tests con build preexistente ficticio, compilación exitosa/fallida, excepción y puertos ocupados; preparar evidencia de integridad y repetición.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.


## Fase 3 — Batería final agrupada

- [ ] T014 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-004)
- [ ] T015 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Benchmark histórico ejecutable; manifest SHA completo, dirty y huella verificable; comparar hashes de artefactos antes/después, incluso en fallo. Pruebas negativas de guardas antes de cualquier ejecución conectada. Una ejecución nueva y repetición equivalente, no repetir la CI de 0096. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T016 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T017 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T018 V09: revisar evidencia de cada tarea T002–T013 y criterios SC-001, SC-002, SC-003; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T019 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-004)
- [ ] T020 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P10 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P27 | FR-002 | SC-002 | T006, T007, T008, T009 |
| 0096/P28 | FR-003 | SC-003 | T010, T011, T012, T013 |
| Transversal | FR-004 | SC-004 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
