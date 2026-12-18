# AGENTS.md — contrato común de los agentes

**Excepción aprobada por el propietario exclusivamente para 0103-migracion-amplify.** Codex puede diseñar, implementar, probar y documentar esta migración a TypeScript sin traspaso obligatorio a Claude Code. La autorización cubre el plan inicial de 0103. Se mantienen los controles de privacidad, auditoría independiente, publicación y merge. Objetivo de 0 €/mes, sin activar servicios de pago. Esta excepción prevalece sobre las reglas de reparto de roles para 0103 y caduca al cerrar el cambio.

**Excepción aprobada, solo 0096:** consultar la sección «Excepción temporal aprobada: programa 0096» de la constitución y `specs/0096-auditoria-rendimiento/planificacion-futura/DECISIONES-DEFINITIVAS.md`. En esa rama se amplía la spec activa y se ejecuta A–N sin crear nuevas ramas ni pedir otra vez las aprobaciones. Pruebas de aceptación agrupadas al final de todas las implementaciones; no se aplazan hooks, seguridad, diagnósticos previos imprescindibles, validaciones focalizadas necesarias ni auditorías obligatorias. Commits locales y registro de decisiones; corrección autónoma dentro de alcance, objetivos de rendimiento no alcanzados se registran, nuevos defectos fuera de alcance al backlog. No se relajan privacidad, equivalencia, verificación ni puerta de auditoría. No push de implementación ni merge sin permiso específico. Las instrucciones ordinarias de abajo se aplican salvo esta excepción expresa, que caduca al cerrar 0096.


Entrada de **Codex** y referencia común de **Claude Code** en garmin-claude (spec 0082). Aquí solo está cómo colaboran los agentes; las reglas de producto no se copian: se leen en su sitio.

**Excepción aprobada, solo 0106:** en `feature/0106-amplify-multiusuario` Codex y Claude Code pueden implementar y verificar las tareas aprobadas, alternándose mediante handoff y sin escribir simultáneamente. Audita el agente que no haya implementado; si ambos han contribuido, no hay tercer auditor (constitución 13.0.0): bastan la verificación de quien implementa y la revisión del propietario (T064 retirada). Ver la excepción temporal 0106 de la constitución. Caduca con el cierre de esa spec; el reparto ordinario y todas las demás garantías se conservan.

## 1. Qué leer y qué manda

Antes de cambiar nada, lee en este orden:

1. `.specify/memory/constitution.md` — **la autoridad**. Si algo de este fichero, de `CLAUDE.md` o de una regla no coincide con ella, manda la constitución: dilo y no sigas con lo que la contradice.
2. Este `AGENTS.md`.
3. Las reglas de `.claude/rules/`, que valen para los dos agentes aunque estén en la carpeta de Claude. Siempre: `sdd.md`, `git.md`, `privacidad.md` y `pasar-a-main.md`; el resto, según lo que toques (`plan.md`, `coherencia.md`, `interfaz.md`, `python.md`, `peso.md`…).
4. `CLAUDE.md`: memoria técnica del proyecto (stack, arranque, comprobaciones). Las indicaciones que solo hablan de Claude Code son para Claude.
5. `specs/README.md` (estado del producto) y la carpeta de la spec en curso.

Todo en español: respuestas, specs, planes, tareas y mensajes de commit.

## 2. Roles

El reparto de la tabla es el ordinario; para 0106 se aplica únicamente la excepción temporal indicada arriba.

| Quién | Hace | No hace |
|---|---|---|
| **Codex** (analista y arquitecto) | Analiza la petición y su impacto, redacta `spec.md`, aclara, prepara `plan.md` con la comprobación de la constitución, `tasks.md` y el análisis de coherencia. | Implementar código de producción (`$speckit-implement` no es de su rol). Si se le pide, lo dice y propone pasarlo a Claude. |
| **Claude Code** (implementador) | Implementa las tareas aprobadas, verifica, documenta, registra y cierra la spec. | Cambiar requisitos aprobados por su cuenta. Con un requisito nuevo o contradictorio, para lo afectado y pide revisar la spec. |
| **Codex** (auditor independiente, spec 0086) | Cuando se le pide, revisa en una sesión nueva una implementación de Claude Code **en modo solo lectura** y emite `audit.md` en la carpeta de la spec, que es el único fichero que escribe. | Modificar código de producción, corregir lo que encuentra, cambiar de rama, `reset`, `push`, PR, merge, etiquetas o leer `.env`, `.garmin_tokens`, `data/` o servicios reales. |
| **Usuario** | Aprueba `spec.md` y `plan.md` y autoriza la integración («pásalo»). | — |

Si Codex no está disponible, Claude Code hace todo el flujo como hasta ahora, con las mismas aprobaciones.

## 3. Proceso SDD

Salvo la ampliación temporal 0096 indicada al inicio, un solo proceso: el de la regla `sdd.md`, con Spec Kit 1.4.6 y la misma carpeta `.specify/` (plantillas en español, 4 cifras, extensión `git`).

- En Codex, los comandos son skills de `.agents/skills/`: `$speckit-specify`, `$speckit-clarify`, `$speckit-plan`, `$speckit-tasks` y `$speckit-analyze` (y los `$speckit-git-*` que lanzan sus *hooks*). Los genera Spec Kit: no se editan a mano.
- En Claude Code, los `/speckit-*` del usuario.
- Sin el sí del usuario a la spec, no hay plan; sin el sí al plan, no hay implementación. Las aprobaciones se registran en la propia spec («Registro de cambios de la spec») y en el estado del plan.
- **Se puede implementar o reanudar** si `spec.md` está `aprobada` o `en curso` **y** su registro recoge la aprobación de la spec y la del plan (el plan, además, como aprobado en `plan.md`). `en curso` es una spec aprobada con la implementación empezada: se sigue por la primera tarea sin `[X]`, sin pedir otra vez las aprobaciones. Con `borrador`, `cerrada`, `descartada` o `sustituida`, o si falta alguna de las dos aprobaciones, no se toca código de producción.
- **Rama al empezar una spec:** `$speckit-specify` (o `/speckit-specify`) solo con `GIT_BRANCH_NAME` definido con el nombre exacto de la política. Después del *hook* obligatorio `speckit-git-feature`, `git branch --show-current` debe ser exactamente ese nombre. Si el *hook* no se ejecuta, falla, no se puede leer `.specify/extensions.yml` o la rama es otra (sin `GIT_BRANCH_NAME` el script crea algo como `083-nombre`, que incumple la política), el agente **se para antes de escribir la spec** y lo dice, aunque Spec Kit sugiera seguir.
- **Commits:** los automáticos de Spec Kit están desactivados (`git-config.yml`, spec 0082) porque sus scripts hacen `git add .`. Al terminar cada fase (spec, plan, tareas, análisis, cada tarea verificada), el agente hace el commit él mismo, fichero a fichero, con `tipo(NNNN): descripción`.
- Pendientes fuera de alcance: en la tabla de su `spec.md`.

## 4. Transferencia entre agentes

Manual y solo con lo versionado, sin copiar conversaciones. Desde la spec 0084, se registra además `handoff.md` y se valida con `comprobar.py transferencia <handoff.md>` antes de escribir:

1. Quien termina deja la fase **commiteada** en la rama del cambio (sin push) y cierra su sesión.
2. El usuario abre al otro agente en la **misma copia de trabajo** y le dice: número de spec, rama, fase terminada y siguiente fase autorizada. Por ejemplo: «Implementa la spec 0083, rama `feature/0083-nombre`; spec y plan aprobados; análisis hecho».
3. Quien recibe, antes de tocar nada: `git status`, `git branch --show-current`, `git log --oneline origin/main..`; lee `spec.md`, `plan.md` y `tasks.md`; comprueba el estado (`aprobada` o `en curso`), las dos aprobaciones en el registro y qué tareas tienen `[X]` (§3).
4. Se para y lo dice si: la rama no es la indicada, hay cambios sin commitear que no son de la tarea, falta una aprobación, el plan contradice la spec o la fase pedida no es la siguiente.

Un solo agente escribe en un cambio y copia de trabajo a la vez.

### Auditoría independiente (spec 0086)

1. **Claude Code implementa**, comprueba, commitea y deja el handoff con `Agente receptor: Codex` y estado `verificación`.
2. **Codex audita** en una sesión nueva y en solo lectura y escribe `audit.md` (plantilla y artefactos a revisar en `specs/0086-auditoria-independiente/audit.md`).
3. `comprobar.py auditoria specs/NNNN-nombre/audit.md` decide: salida 0, se puede seguir; si no, no se integra.
4. Con `BLOQUEADA`, **Claude Code corrige** y prepara un nuevo handoff; **Codex reaudita** el commit nuevo. Como mucho dos correcciones y una verificación final; si sigue bloqueada, decide el usuario.
5. El informe solo vale para el commit auditado: después solo pueden cambiar su `audit.md` y su `handoff.md`.

En 0106, sustituir el reparto fijo de los pasos anteriores por implementador y auditor independiente de su candidato, según la excepción temporal del principio IX; declarar todos los implementadores en el handoff y audit, ejecutar las mismas puertas y mantener los dos ciclos máximos. Si ambos han implementado, ninguno audita el candidato completo y no se pide tercer auditor: bastan la verificación de quien implementa y la revisión del propietario.

Solo hay dos agentes, Codex y Claude Code (decisión del propietario del 2026-12-18): no se exige un tercer auditor. Si uno implementa, audita el otro como siempre; si los dos han implementado el candidato, la auditoría independiente se sustituye por la verificación de quien implementa, con sus pruebas y evidencias, y la revisión del propietario.

Cuándo se exige, según el riesgo: `data-model.md` de esa spec. Una auditoría aprobada **no** autoriza publicar la rama, abrir la PR ni mezclar: son permisos distintos del usuario, y el merge sigue pidiendo su «pásalo».

## 5. Git y privacidad

- Política completa en `git.md`: nunca en `main`, una rama por cambio, Conventional Commits `tipo(NNNN): descripción`, ficheros uno a uno (nunca `git add .`), sin comandos destructivos y **nunca** `--no-verify`.
- Push, PR, merge, etiquetas y despliegues, **solo** con el «pásalo» del usuario para ese cambio (`pasar-a-main.md`).
- Los cambios del usuario no se sobrescriben, ni se guardan aparte ni se descartan.
- `privacidad.md`: ningún dato personal, de salud ni credencial en specs, commits, documentación o servicios externos. No abras `.env`, `.garmin_tokens` ni `data/`, y no leas datos de la base local (spec 0091) si la tarea no lo necesita. Nada se escribe en Garmin Connect sin `--ejecutar` confirmado.

**Antes de modificar ningún fichero**, cada agente comprueba que los hooks están activos: `git config --get core.hooksPath` da `.githooks` y existen `.githooks/pre-commit`, `commit-msg` y `pre-push`. Si `core.hooksPath` no está puesto, lo activa con `git config core.hooksPath .githooks` (como dice `pasar-a-main.md`) y lo vuelve a comprobar. Si aun así no lo puede verificar (no puede ejecutar `git`, faltan los hooks o el valor es otro), **no modifica nada** y lo dice.

**Controles reales:** los hooks de `.githooks/` (activos con `git config core.hooksPath .githooks`) y `comprobar.py git` valen para los dos agentes. El bloqueo de `.claude/hooks/rama-del-cambio.sh` es solo de Claude Code: Codex no lo tiene y debe comprobar la rama por sí mismo. Estas instrucciones no son una barrera técnica.

## 6. Verificar y contar lo verificado

- Python siempre con `.\.venv\Scripts\python.exe` (Windows 11, PowerShell).
- Las comprobaciones de `CLAUDE.md` y de la fase de cierre de `tasks.md` (`comprobar.py ci`, pruebas de `frontend/` y navegador, sin sincronizar Garmin).
- Al terminar, di qué comprobaciones has ejecutado, cuáles no y por qué. Lo no ejecutado queda «pendiente», nunca «superado». Una tarea se marca `[X]` solo después de verificarla.
