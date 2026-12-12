# Handoff de la spec 0096

- **Spec**: 0096-auditoria-rendimiento
- **Rama**: chore/0096-auditoria-rendimiento
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: análisis
- **Fase completada**: auditoría independiente renovada y validada; handoff actualizado. `audit.md` audita `16fe53bdfe2902354173c084aa86b5121297a214` y su renovación está en `149277c7078563feea79068b97d1bb37767a34bd`. La spec está cerrada, T040–T042 completadas y SC-023 figura «Cumple» con la desviación funcional aceptada por el propietario.
- **Siguiente tarea autorizada**: Claude verifica transferencia y auditoría en la copia oficial, deja al propietario el estado final listo para integrar y espera autorización explícita antes de push/merge/etiqueta.
- **Commit base**: 149277c7078563feea79068b97d1bb37767a34bd
- **Aprobaciones**: spec, plan y tareas aprobados; cierre autorizado y desviación de SC-023 aceptada por el propietario el 2026-12-12. La autorización de integración sigue pendiente.
- **Comprobaciones**: la evidencia versionada registra CI 19/19, backend 402 pruebas y frontend completo. La auditoría actual da 9 superadas, 0 fallidas y 0 omitidas. Transferencia y auditoría deben repetirse tras este commit con los comandos indicados abajo; no repetir la batería global.
- **Bloqueos**: ninguno para el cierre documental. La integración espera decisión explícita del propietario.
- **Fecha**: 2026-12-12

El contenido bajo este encabezado conserva instrucciones y estados de transferencias anteriores; no sustituye el estado vigente del handoff de cierre anterior.

## Instrucciones vigentes para Claude Code

La spec y el trabajo técnico ya están cerrados. No reabras tareas ni cambies `backend/`, `frontend/`, `schema.sql`, criterios o evidencias: el delta final revisado es documental. Los únicos compromisos recientes son la renovación de `audit.md` (`149277c`) y este handoff. La rama oficial es `chore/0096-auditoria-rendimiento`; `core.hooksPath` debe seguir en `.githooks`.

1. En `C:\Develop\garmin-claude`, comprueba `git status --short --branch`, `git branch --show-current`, `git log -3 --oneline` y `git config --get core.hooksPath`. Debes estar en esta rama, con hooks `.githooks` y sin cambios rastreados pendientes. Los directorios `android/`, `apk/`, `connectiq/` y `frontend/dist-offline/` son ajenos y se preservan; están excluidos solo en `.git/info/exclude`, que no se versiona. No los borres, muevas ni añadas al commit.
2. Ejecuta desde la copia oficial: ` $env:PYTHONPATH='backend'; & '.\.venv\Scripts\python.exe' comprobar.py transferencia specs/0096-auditoria-rendimiento/handoff.md` y ` $env:PYTHONPATH='backend'; & '.\.venv\Scripts\python.exe' comprobar.py auditoria specs/0096-auditoria-rendimiento/audit.md`. Ambos deben acabar en `OK`; el estado esperado del informe es `APROBADA CON OBSERVACIONES`, con 9 comprobaciones superadas. Si falla algo, no integres: corrige solo documentación/proceso dentro del alcance y vuelve a validar.
3. No repitas backend/frontend/Playwright ni `comprobar.py ci`: sus resultados están registrados en `evidencias/verificacion-global/` y `evidencias/verificacion.md`. La última renovación no tocó código ni pruebas. La desviación de SC-023 es de riesgo funcional, fue aceptada por el propietario y no se debe reclasificar como riesgo crítico. A-001/A-002 siguen aceptadas; A-003 aceptada; A-004/A-005 corregidas.
4. Antes de integrar, presenta el diff y los commits locales respecto al remoto y confirma el resultado de ambos validadores. La rama está por delante del remoto; comprueba el estado de la PR y de CI en GitHub solo después de recibir autorización para publicarla. No hagas push, merge ni etiqueta hasta que el propietario dé autorización explícita de integración; el cierre de la spec y la petición de preparar este handoff no sustituyen ese permiso.
5. Si el propietario autoriza la integración, publica únicamente esta rama, espera los checks requeridos de la PR, intégrala según `.claude/rules/pasar-a-main.md`, actualiza la copia oficial por fast-forward, ejecuta las comprobaciones post-merge y crea la etiqueta anotada que corresponda. Informa los hashes, la PR, la etiqueta y los resultados. Si no hay autorización, entrega el estado listo y detente.

## Qué auditar

Todo el delta frente a `origin/main`, y en particular: (1) mediciones y procedencia (evidencias/ y verificacion.md; las cifras de T201 se corrigieron en T202 por medirse con `tracemalloc`); (2) el esquema nuevo `actividades.detalle_compacto` con su función y disparador en `backend/db/schema.sql`, ya aplicado a la base local tras copia verificada; (3) equivalencia de salidas (golden, `test_lectura_incremental`, `test_detalle_proyectado`, `test_propiedades`); (4) el contrato nuevo `GET /api/v1/estado` y `GET /api/v1/vistas/actividad/{id}` y la copia de seguridad `backend/app/cli/copia.py`; (5) privacidad: ninguna evidencia lleva datos reales; (6) que lo marcado `[X]` por «no necesario» o con flecha a P38–P44 está justificado en verificacion.md; (7) vigencia: tras este commit solo deben cambiar `audit.md` y `handoff.md`.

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
