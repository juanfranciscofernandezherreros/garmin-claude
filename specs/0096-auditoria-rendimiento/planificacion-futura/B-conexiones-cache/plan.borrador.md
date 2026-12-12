# Plan candidato B — Conexiones PostgreSQL y caché

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P12, 0096/P13, 0096/P14. A verificada; preservar invariantes de P5, aunque su bloque se cierre después.

## Diseño técnico

Diseñar adquisición y devolución de conexiones acotadas por ciclo de vida de API y transacción; rollback ante fallo y descarte de conexiones inválidas. Mantener el modo CLI vigente si conviene. Revisar escaneo de código: snapshot con caducidad o mecanismo equivalente con semántica explícita, sin perder aviso de reinicio. Medir P12/P13 por separado cuando sea posible; P14 solo tras perfil residual, no incorporar un nuevo mecanismo de invalidación sin demostrar ventaja.

### P12 — Reutilización de conexiones PostgreSQL (O01)

**Dependencias:** A, P5 para invariantes. **Rutas:** `backend/app/repositories/connection.py`, ciclo de vida API, repositorios.

- P12-A: Inventariar consumidores de conectar(), propiedad de conexiones, transacciones, read-only, aislamiento, excepciones y cierre; seleccionar pool acotado o alternativa mínima, justificar tamaño y dependencia si nueva.
- P12-B: Implementar adquisición/devolución segura, rollback y limpieza de estado en todos los caminos, comprobación de conexión rota y timeout; impedir compartir transacciones entre peticiones/usuarios.
- P12-C: Integrar inicio/cierre en ciclo de vida API y preservar comportamiento CLI; no desactivar TLS, defensas o filtros por usuario. Medir/recontar conexiones mediante harness, sin logs de DSN.
- P12-D: Escribir tests de concurrencia, agotamiento, reconexión, rollback, reutilización, cierre y dos usuarios sintéticos; preservar consistencia de lectura y escritura.

Entregable: gestor y configuración acotados, tests, métricas y docs.

Verificación de aceptación: API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.

### P13 — Evitar escaneo de código por petición (O02)

**Dependencias:** A; coordinar P12. **Rutas:** `backend/app/services/dashboard_cache.py` y helper de código en disco (confirmar).

- P13-A: Identificar cuándo se usa la marca de código y aviso de reinicio; definir semántica de cambios, incluyendo añadir/eliminar fichero y entornos empaquetados.
- P13-B: Diseñar cache de huella, invalidación/evento/intervalo acotado según semántica aprobada; evitar watcher o servicio innecesario. Mantener bloqueo seguro y no ocultar cambios.
- P13-C: Integrar con caché dashboard/vistas y preservar ETag, fresco, fecha y error; documentar latencia máxima de detección si cambia.
- P13-D: Escribir casos de hit repetido, cambio/alta/baja de fichero sintético, concurrencia y reinicio; instrumentar recuento de escaneos.

Entregable: implementación y pruebas, métrica de escaneo y aviso.

Verificación de aceptación: reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.

### P14 — Comprobación eficiente de cambios (O03)

**Dependencias:** P12/P13 verificados. **Rutas:** `backend/app/repositories/huella.py`, caché y escrituras.

- P14-A: Revisar coste residual de huella (antes ~6 ms SQL) tras reutilizar conexiones y separar consulta de conexión; decidir con evidencia si merece modificación.
- P14-B: Si merece, diseñar alternativa mínima que cubra inserciones, cambios, borrados, fechas y todas las escrituras relevantes; estudiar concurrencia y cambios fuera de aplicación sin prometer detectarlos si no son requisito.
- P14-C: Implementar solo opción aprobada; si exige cambios de esquema o política de caché, revisar spec/migración antes. No introducir TTL que permita obsolescencia no aprobada.
- P14-D: Preparar comparación de huella/caché, casos de actualización por tabla y ETag, con matriz de cargas y fallo de BD.

Entregable: estudio residual, decisión aprobada y código/tests solo si justificado.

Verificación de aceptación: huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.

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

Dashboard p95 caliente 228 ms → meta tentativa ≤60 ms conjunta; medir p50, 304, número de conexiones, concurrencia, rollback, usuario sintético, fechas, invalidación y cierre. P14 condicional; no sumar tiempos solapados ni eliminar seguridad.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
