# Handoff de la spec 0096

- **Spec**: 0096-auditoria-rendimiento
- **Rama**: chore/0096-auditoria-rendimiento
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\cambios-rama-nueva-57fe6c
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: implementación y verificación (T001–T039). Informe en `informe-final.md`.
- **Siguiente tarea autorizada**: T040, solo la auditoría independiente en solo lectura; Codex escribe `audit.md`.
- **Commit base**: 01f7aaa
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de `spec.md`); implementación encargada a Claude Code y corrección de `core.hooksPath` autorizada. Sin push, PR, merge ni etiquetas sin permiso.
- **Comprobaciones**: `comprobar.py ci` 18/19 obligatorias en OK antes de regenerar la documentación (backend, 276 pruebas); después `specs`, `docs` y `git` en OK. Frontend: `typecheck`, `lint`, Vitest 91 y `build` en OK; `api:check` y `format:check` fallan solo por CRLF en esta copia; Playwright y axe 43/43 en el puerto 5390 (5290 ocupado por otro programa). Detalle en `evidencias/verificacion.md`.
- **Bloqueos**: ninguno. Límite declarado: 20000 actividades sin medir por memoria.
- **Fecha**: 2026-12-10

## Qué debe revisar Codex

La lista M4 de `tasks.md`. En particular:

- Guardas de aislamiento (`aislamiento.py`) y que no hay cambios en `backend/app`, `frontend/src`, contrato ni dependencias.
- Que cada cifra de `informe-final.md` sale de la evidencia que cita, y que la variabilidad de `evidencias/indice.md` no se queda corta.
- Huecos declarados: 20000 actividades (SC-004), interacciones sin medir (SC-003), SQL, perfiles y sincronización con una sola sesión (SC-001).
- El «commit anotado» en las evidencias es anterior al commit que incluyó el código de cada medición.

Sin leer `.env`, `.garmin_tokens`, `data/` ni servicios reales. No corregir: solo informar.

## Instrucciones para Codex

1. Trabaja en la carpeta de «Copia oficial», en esta rama. La carpeta principal está en `main` y no tiene la spec.
2. El Python es `C:\Develop\garmin-claude\.venv\Scripts\python.exe` (esta copia no tiene `.venv`).
3. Valida este traspaso: `comprobar.py transferencia specs/0096-auditoria-rendimiento/handoff.md`.
4. Audita en solo lectura (lista M4 de `tasks.md` y el apartado anterior).
5. Escribe **solo** `specs/0096-auditoria-rendimiento/audit.md`, con la plantilla de `specs/0086-auditoria-independiente/audit.md`, y guárdalo en disco: no basta con contestar en el chat.
6. Valídalo: `comprobar.py auditoria specs/0096-auditoria-rendimiento/audit.md`.

Las pruebas ya están ejecutadas y registradas en `evidencias/verificacion.md`; las que quieras repetir, en esta copia y sin la base real.

## Decisión del propietario sobre la auditoría de 2a7bd8b (2026-12-10)

Preguntado en el chat tras el veredicto `BLOQUEADA`:

- **A-001 y A-002**: «Aceptarlos sin arreglar». No se cambia código ni se repiten mediciones.
- **Pasada completa de `comprobar.py ci`**: «No». No se ejecuta.

Para Codex: refleja la aceptación en `audit.md` y emite el veredicto que corresponda. La comprobación obligatoria `ci` sigue sin una ejecución final completa. Desde 2a7bd8b solo cambian este handoff y `audit.md`.

## Sobre la comprobación `ci` (2026-12-10)

El propietario indica que las pruebas ya se pasaron y no quiere repetirlas. Lo que consta:

- `comprobar.py ci` se ejecutó completo con `HEAD` en ab1a0da: 18 de 19 obligatorias en OK, backend 276 pruebas incluidas. Falló solo `docs`, porque la documentación generada aún no se había regenerado.
- Tras regenerarla (e80a95c), `comprobar.py docs`, `specs` y `git`: OK.
- `git diff --name-only ab1a0da HEAD`: solo cambian documentación y ficheros de la spec. Ningún fichero de código ni de pruebas.

No hay una pasada única con las 19 en OK. Codex decide si esta evidencia basta para la fila `ci`.

## DECISIÓN FINAL DEL PROPIETARIO (2026-12-10): `ci` aceptada con una prueba sin pasar

**Ha pasado todo menos una comprobación, y el propietario acepta expresamente que no pase.** Sus palabras en el chat: «se ha pasado todo menos una prueba; igualmente está bien que no pase».

- `comprobar.py ci`: 18 de 19 obligatorias en OK (backend, 276 pruebas).
- La única que no pasó: `docs`, por documentación generada sin regenerar. Se regeneró después y `comprobar.py docs` dio OK por separado.
- No se repite `ci`. Una repetición posterior se interrumpió a petición del propietario y no dejó resultado.
- A-001 y A-002: aceptados por el propietario.

Para Codex: toma la fila `ci` como excepción aceptada por el propietario (`AGENTS.md` §4: si sigue bloqueada, decide el usuario) y refléjalo en `audit.md`. No pidas repetir pruebas.

## Continuación del backlog — decisión del propietario 2026-12-11

El propietario ordena subir el plan maestro y avanzar, reiterando que acepta la comprobación de CI que falló y que no desea repetir la batería de 0096. Se conserva el registro 18/19 y docs OK por separado, sin declarar una nueva pasada. A-001 y A-002 siguen aceptadas. El plan completo está en [plan-ejecucion-backlog.md](plan-ejecucion-backlog.md): 112 unidades de trabajo, 14 bloques, verificaciones al final de cada bloque aprobado y protocolo de entrega a Codex. P1–P28 siguen pendientes, en spec.md.

**Siguiente fase autorizada:** Codex revisa el cierre de 0096 con las evidencias existentes y puede continuar la planificación de las futuras specs sin volver a ejecutar CI de 0096. Verificar rama, estado y SHA remoto actualizado y validar la transferencia en la copia real; este añadido documental modifica la referencia anterior y no constituye una nueva auditoría. No declarar superada una comprobación no verificada; si la puerta automática continúa bloqueada, mantener el estado real y no integrar por cuenta propia. No se ha modificado el validador ni el informe de auditoría. Para cada futuro bloque, Claude implementará la spec y plan aprobados, agrupará las pruebas al final y entregará handoff validado con receptor Codex, SHA exacto y resultado real de verificaciones. La presente publicación no equivale a «LISTO PARA CODEX: SÍ» para una implementación futura aún no realizada.

## Preparación completa de bloques futuros — 2026-12-11

Disponible [índice de paquetes candidatos](planificacion-futura/README.md), con los 14 bloques, sus specs, planes, tareas y análisis preparados como borradores. La siguiente preparación recomendada es A (P10/P27/P28), con B y los demás listos para revisión sucesiva. La planificación puede avanzar sin repetir CI histórica de 0096; esta publicación no resuelve automáticamente su puerta de auditoría. Verificar la referencia remota nueva y validar transferencia real. No hay implementación de bloques futuros ni aprobaciones inventadas. Tras cada bloque aprobado, Claude agrupa verificaciones al final y deja handoff real con «LISTO PARA CODEX: SÍ» solo cuando corresponda.

## Prerrequisitos de arranque y nueva evidencia de CI — 2026-12-11

La PR #75 existe y GitHub Actions 48745163378 del head d022074 consta success, con Matriz de CI y todos los pasos web en success. Ver [evidencia remota](evidencias/ci-remota.md). No se repite CI local de 0096. Codex puede reevaluar comprobación obligatoria usando esta evidencia y check del head vigente; la auditoría histórica no se altera por este añadido. Auxiliares de 14 paquetes completos y [guía de arranque](planificacion-futura/ARRANQUE.md), detalle técnico A. Las specs candidatas no son ramas materializadas: quedan aprobación real, generación en rama propia desde main y transferencia. No inventar aprobaciones ni declarar T040–T042 ejecutadas. El usuario ya decidió aceptar fallo histórico y avanzar, no volver a preguntarle por repetir CI.
