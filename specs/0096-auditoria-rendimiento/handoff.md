# Handoff de la spec 0096

- **Spec**: 0096-auditoria-rendimiento
- **Rama**: chore/0096-auditoria-rendimiento
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\cambios-rama-nueva-57fe6c
- **Agente emisor**: ChatGPT — planificación documental autorizada por el propietario
- **Agente receptor**: Claude Code
- **Estado**: tareas preparadas
- **Fase completada**: auditoría histórica T001–T039 y planificación/ampliación A–N aprobada. T040–T042 reservadas al cierre conjunto.
- **Siguiente tarea autorizada**: T043, recepción local y ejecución del programa ampliado A–N en rama 0096 conforme a tasks.md activo.
- **Commit base**: f829e58bec3f146910686620b187dd0891ef05fd
- **Aprobaciones**: propietario aprueba spec y plan ampliados, 14 paquetes/224 tareas y adaptación SDD de la rama 0096 el 2026-12-11. Ver planificacion-futura/APROBACIONES.md y DECISIONES-DEFINITIVAS.md. Autonomía dentro de alcance, pruebas globales al final, cierre condicionado aprobado. No publicación de implementación ni merge sin permiso específico.
- **Comprobaciones**: planificación documental y trazabilidad revisadas estáticamente; T001–T039 históricas y CI remotas previas conservadas. No se ha ejecutado transferencia local, Spec Kit, hooks ni pruebas de la ampliación. T043 verifica recepción, las guardas y precondiciones antes de editar; batería global final T184–T191.
- **Bloqueos**: no hay bloqueo de aprobación ni de integración previa para comenzar T043 en rama 0096; comprobar copia real, estado y hooks. Auditoría histórica bloqueada pendiente de revisión final; no integra. Nuevas tareas no verificadas.
- **Fecha**: 2026-12-11

## INSTRUCCIÓN VIGENTE DE RECEPCIÓN — 2026-12-11

Claude Code: leer [DECISIONES-DEFINITIVAS.md](planificacion-futura/DECISIONES-DEFINITIVAS.md) y [ARRANQUE.md](planificacion-futura/ARRANQUE.md), usar spec/plan/tasks/analysis activos, comenzar T043. La ruta de copia oficial del encabezado es la última registrada por Claude; confirmarla en la sesión real antes de validar transferencia. El commit base es el padre del commit de publicación documental, actualizar/verificar referencia real al recibir según validador. No se declara transferencia validada desde ChatGPT. Los apartados históricos que siguen describen la auditoría anterior y quedan sustituidos donde indiquen receptor Codex inmediato, cierre previo, nuevas ramas, merge necesario o pruebas por bloque. La entrega actual es de planificación a implementación, no una auditoría aprobada. Al final de A–N y verificación global, Claude genera handoff real a Codex con T040, SHA de código, pruebas y estado verificación. Mantener permisos de publicación y merge separados.

## Qué debía revisar Codex en la fase histórica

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

## Recepción definitiva de la evidencia CI — 2026-12-11

**LISTO PARA QUE CODEX REVISE T040: SÍ (documentación y evidencia remota disponibles; no equivale a transferencia local validada ni auditoría aprobada).**

- Head de PR [#75](https://github.com/juanfranciscofernandezherreros/garmin-claude/pull/75) verificado: `dfc5ae96aeb7356e9142cabf1e8509f6c65ed315`.
- [GitHub Actions 48751186659](https://github.com/juanfranciscofernandezherreros/garmin-claude/actions/runs/48751186659) y [job 149867065292](https://github.com/juanfranciscofernandezherreros/garmin-claude/actions/runs/48751186659/job/149867065292): completed/success. Matriz de CI, contrato, tipos, estilo, pruebas, compilación, navegador, accesibilidad y audit de dependencias en success. Evidencia nueva de ejecución completa en Ubuntu; no se ha repetido CI local, ni se afirma que la pasada histórica de 18/19 haya sido verde.
- Desde el SHA del informe anterior 116e21384da33df069497522620b66833514fa63 hasta dfc5ae9, GitHub compare devuelve siete commits y 123 ficheros, todos Markdown en la carpeta de 0096; no cambió código ni pruebas. Los cambios documentales invalidan la referencia anterior según la regla de vigencia; deben incluirse en la revisión de continuidad. Los paquetes futuros no son implementación ni aprobación de futuras specs.

### Acción inmediata, sin repetir pruebas

1. Claude o Codex en la copia oficial verifica rama, estado limpio y hooks y actualiza por fast-forward desde origin. Confirmar que la ruta de copia oficial del encabezado sigue siendo real; si cambió, corregirla localmente con datos verificados. Ejecutar únicamente el validador de transferencia (no es la suite CI): `comprobar.py transferencia specs/0096-auditoria-rendimiento/handoff.md`.
2. Codex en sesión independiente revisa el delta documental, el informe anterior y las evidencias CI citadas; verificar la cabeza actual de PR. Actualizar audit.md con SHA completo real y la comprobación ci como superada **si** la evidencia del commit aplicable es válida; A-001/A-002 continúan aceptadas y se siguen en P28/P27. El resultado que permite el esquema del validador cuando no hay otros bloqueos y quedan observaciones aceptadas es APROBADA CON OBSERVACIONES. Esto es la conclusión esperable a revisar, no un veredicto emitido por este publicador. Validar `comprobar.py auditoria specs/0096-auditoria-rendimiento/audit.md`. No repetir CI histórica ni mediciones.
3. Claude, una vez superada T040 y con aprobación final real del propietario, coordina T041/T042, documentación y vigencia del informe de auditoría sobre el commit de cierre. No declarar cierre ni integrar mientras los validadores no lo acrediten. No repetir suites de 0096 en local: utilizar evidencia CI remota aplicable y ejecutar solo validaciones documentales/de transferencia/auditoría necesarias. Si la cabeza nueva aún no tiene CI, consultar su resultado automático en GitHub, no iniciar otra local. Solicitar autorización expresa de integración solo cuando esté listo; no confundir PR abierta con autorización de merge.
4. Después de integrar 0096, materializar el bloque A mediante Spec Kit desde origin/main, según [ARRANQUE.md](planificacion-futura/ARRANQUE.md). Están disponibles todos los insumos. Aprobar spec y plan reales, generar tareas/analysis y handoff de planificación, y continuar con implementación y pruebas agrupadas. No se requiere otro documento general.

No se han ejecutado hooks, transferencia ni auditoria locales desde ChatGPT. Esta actualización documental se publica mediante API a petición del propietario; no modifica audit.md, el veredicto histórico, los estados de las tareas o main. No volver a preguntar si se repite CI histórica.

## Decisiones expresas del propietario — 2026-12-11

Consultar [APROBACIONES.md](planificacion-futura/APROBACIONES.md), registro completo con 14 specs, planes y 224 tareas aprobadas fijadas por commit y blobs. El propietario aprueba cierre de 0096 cuando se valide y **NO autoriza integrarla en main**. Autonomía de Claude en todos los bloques aprobados respetando dependencias; auditoría global al final solo si las reglas lo permiten; publicación de cada futura implementación y cada merge requieren permiso específico. No volver a preguntar por el mismo contenido aprobado, por cierre condicionado ni por repetición de CI histórica. No inventar aprobaciones de cambios sustantivos nuevos.

CI remota de 5949892 confirmada SUCCESS ([run 48755293289](https://github.com/juanfranciscofernandezherreros/garmin-claude/actions/runs/48755293289)); delta desde dfc5ae9: solo handoff.md. Esta publicación de aprobaciones añade documentos, revisar SHA vigente y evidencia aplicable. Siguiente tarea sigue siendo T040 (Codex independiente, transferencia real y auditoría con evidencias), luego Claude completa T041/T042 con aprobación final ya concedida si se validan. Detenerse antes de merge. Bloque A puede prepararse, no implementarse hasta que 0096 esté válidamente en main. No abrir rama apilada ni copiar código de 0096 a otra rama por atajo. No hay nueva ejecución local de pruebas ni validadores.

## Nueva entrega autorizada a Claude Code

El propietario ha elegido expresamente una rama única 0096, una batería final global, corrección autónoma, registro de metas no alcanzadas y backlog para nuevos defectos; permite adaptaciones técnicas, dependencias y contratos/migraciones compatibles dentro de alcance. Las reglas se adaptaron explícitamente a este programa. Comenzar T043 tras verificar localmente la recepción; continuar por A–N y la verificación final antes de T040–T042. No volver a pedir aprobaciones del mismo contenido ni esperar integración. No declarar «LISTO PARA CODEX: SÍ» de la implementación hasta evidencia real; la presente entrega es de planificación. El informe audit.md histórico sigue sin modificar y no autoriza integración. Sin push de implementación o merge sin autorización específica.
