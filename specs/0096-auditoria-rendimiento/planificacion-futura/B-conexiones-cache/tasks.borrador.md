---
description: "Tareas candidatas B — Conexiones PostgreSQL y caché"
---

# Tareas candidatas B

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P12, 0096/P13, 0096/P14); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P12 — Reutilización de conexiones PostgreSQL (O01)

**Dependencias:** A, P5 para invariantes. **Rutas:** `backend/app/repositories/connection.py`, ciclo de vida API, repositorios.

- [ ] T002 [P12-A] (0096/P12; FR-001) Inventariar consumidores de conectar(), propiedad de conexiones, transacciones, read-only, aislamiento, excepciones y cierre; seleccionar pool acotado o alternativa mínima, justificar tamaño y dependencia si nueva.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.

- [ ] T003 [P12-B] (0096/P12; FR-001) Implementar adquisición/devolución segura, rollback y limpieza de estado en todos los caminos, comprobación de conexión rota y timeout; impedir compartir transacciones entre peticiones/usuarios.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.

- [ ] T004 [P12-C] (0096/P12; FR-001) Integrar inicio/cierre en ciclo de vida API y preservar comportamiento CLI; no desactivar TLS, defensas o filtros por usuario. Medir/recontar conexiones mediante harness, sin logs de DSN.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.

- [ ] T005 [P12-D] (0096/P12; FR-001) Escribir tests de concurrencia, agotamiento, reconexión, rollback, reutilización, cierre y dos usuarios sintéticos; preservar consistencia de lectura y escritura.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.


### P13 — Evitar escaneo de código por petición (O02)

**Dependencias:** A; coordinar P12. **Rutas:** `backend/app/services/dashboard_cache.py` y helper de código en disco (confirmar).

- [ ] T006 [P13-A] (0096/P13; FR-002) Identificar cuándo se usa la marca de código y aviso de reinicio; definir semántica de cambios, incluyendo añadir/eliminar fichero y entornos empaquetados.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.

- [ ] T007 [P13-B] (0096/P13; FR-002) Diseñar cache de huella, invalidación/evento/intervalo acotado según semántica aprobada; evitar watcher o servicio innecesario. Mantener bloqueo seguro y no ocultar cambios.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.

- [ ] T008 [P13-C] (0096/P13; FR-002) Integrar con caché dashboard/vistas y preservar ETag, fresco, fecha y error; documentar latencia máxima de detección si cambia.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.

- [ ] T009 [P13-D] (0096/P13; FR-002) Escribir casos de hit repetido, cambio/alta/baja de fichero sintético, concurrencia y reinicio; instrumentar recuento de escaneos.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.


### P14 — Comprobación eficiente de cambios (O03)

**Dependencias:** P12/P13 verificados. **Rutas:** `backend/app/repositories/huella.py`, caché y escrituras.

- [ ] T010 [P14-A] (0096/P14; FR-003) Revisar coste residual de huella (antes ~6 ms SQL) tras reutilizar conexiones y separar consulta de conexión; decidir con evidencia si merece modificación.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.

- [ ] T011 [P14-B] (0096/P14; FR-003) Si merece, diseñar alternativa mínima que cubra inserciones, cambios, borrados, fechas y todas las escrituras relevantes; estudiar concurrencia y cambios fuera de aplicación sin prometer detectarlos si no son requisito.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.

- [ ] T012 [P14-C] (0096/P14; FR-003) Implementar solo opción aprobada; si exige cambios de esquema o política de caché, revisar spec/migración antes. No introducir TTL que permita obsolescencia no aprobada.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.

- [ ] T013 [P14-D] (0096/P14; FR-003) Preparar comparación de huella/caché, casos de actualización por tabla y ETag, con matriz de cargas y fallo de BD.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.


## Fase 3 — Batería final agrupada

- [ ] T014 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-004)
- [ ] T015 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Dashboard p95 caliente 228 ms → meta tentativa ≤60 ms conjunta; medir p50, 304, número de conexiones, concurrencia, rollback, usuario sintético, fechas, invalidación y cierre. P14 condicional; no sumar tiempos solapados ni eliminar seguridad. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T016 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T017 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T018 V09: revisar evidencia de cada tarea T002–T013 y criterios SC-001, SC-002, SC-003; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T019 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-004)
- [ ] T020 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P12 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P13 | FR-002 | SC-002 | T006, T007, T008, T009 |
| 0096/P14 | FR-003 | SC-003 | T010, T011, T012, T013 |
| Transversal | FR-004 | SC-004 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
