# AGENTS.md — contrato común de los agentes

Entrada de **Codex** y referencia común de **Claude Code** en garmin-claude (spec 0082). Aquí solo está cómo colaboran los agentes; las reglas de producto no se copian: se leen en su sitio.

## 1. Qué leer y qué manda

Antes de cambiar nada, lee en este orden:

1. `.specify/memory/constitution.md` — **la autoridad**. Si algo de este fichero, de `CLAUDE.md` o de una regla no coincide con ella, manda la constitución: dilo y no sigas con lo que la contradice.
2. Este `AGENTS.md`.
3. Las reglas de `.claude/rules/`, que valen para los dos agentes aunque estén en la carpeta de Claude. Siempre: `sdd.md`, `git.md`, `privacidad.md` y `pasar-a-main.md`; el resto, según lo que toques (`plan.md`, `coherencia.md`, `interfaz.md`, `python.md`, `peso.md`…).
4. `CLAUDE.md`: memoria técnica del proyecto (stack, arranque, comprobaciones). Las indicaciones que solo hablan de Claude Code son para Claude.
5. `specs/README.md` (estado del producto) y la carpeta de la spec en curso.

Todo en español: respuestas, specs, planes, tareas y mensajes de commit.

## 2. Roles

| Quién | Hace | No hace |
|---|---|---|
| **Codex** (analista y arquitecto) | Analiza la petición y su impacto, redacta `spec.md`, aclara, prepara `plan.md` con la comprobación de la constitución, `tasks.md` y el análisis de coherencia. | Implementar código de producción (`$speckit-implement` no es de su rol). Si se le pide, lo dice y propone pasarlo a Claude. |
| **Claude Code** (implementador) | Implementa las tareas aprobadas, verifica, documenta, registra y cierra la spec. | Cambiar requisitos aprobados por su cuenta. Con un requisito nuevo o contradictorio, para lo afectado y pide revisar la spec. |
| **Usuario** | Aprueba `spec.md` y `plan.md` y autoriza la integración («pásalo»). | — |

Si Codex no está disponible, Claude Code hace todo el flujo como hasta ahora, con las mismas aprobaciones.

## 3. Proceso SDD

Un solo proceso: el de la regla `sdd.md`, con Spec Kit 1.4.6 y la misma carpeta `.specify/` (plantillas en español, 4 cifras, extensión `git`).

- En Codex, los comandos son skills de `.agents/skills/`: `$speckit-specify`, `$speckit-clarify`, `$speckit-plan`, `$speckit-tasks` y `$speckit-analyze` (y los `$speckit-git-*` que lanzan sus *hooks*). Los genera Spec Kit: no se editan a mano.
- En Claude Code, los `/speckit-*` del usuario.
- Sin el sí del usuario a la spec, no hay plan; sin el sí al plan, no hay implementación. Las aprobaciones se registran en la propia spec («Registro de cambios de la spec») y en el estado del plan.
- Pendientes fuera de alcance: en la tabla de su `spec.md`.

## 4. Transferencia entre agentes

Manual y solo con lo versionado, sin copiar conversaciones:

1. Quien termina deja la fase **commiteada** en la rama del cambio (sin push) y cierra su sesión.
2. El usuario abre al otro agente en la **misma copia de trabajo** y le dice: número de spec, rama, fase terminada y siguiente fase autorizada. Por ejemplo: «Implementa la spec 0083, rama `feature/0083-nombre`; spec y plan aprobados; análisis hecho».
3. Quien recibe, antes de tocar nada: `git status`, `git branch --show-current`, `git log --oneline origin/main..`; lee `spec.md`, `plan.md` y `tasks.md`; comprueba los estados (`aprobada`, plan aprobado) y qué tareas tienen `[X]`.
4. Se para y lo dice si: la rama no es la indicada, hay cambios sin commitear que no son de la tarea, falta una aprobación, el plan contradice la spec o la fase pedida no es la siguiente.

Un solo agente escribe en un cambio y copia de trabajo a la vez.

## 5. Git y privacidad

- Política completa en `git.md`: nunca en `main`, una rama por cambio, Conventional Commits `tipo(NNNN): descripción`, ficheros uno a uno (nunca `git add .`), sin comandos destructivos y **nunca** `--no-verify`.
- Push, PR, merge, etiquetas y despliegues, **solo** con el «pásalo» del usuario para ese cambio (`pasar-a-main.md`).
- Los cambios del usuario no se sobrescriben, ni se guardan aparte ni se descartan.
- `privacidad.md`: ningún dato personal, de salud ni credencial en specs, commits, documentación o servicios externos. No abras `.env`, `.garmin_tokens` ni `data/`, y no leas datos de Supabase si la tarea no lo necesita. Nada se escribe en Garmin Connect sin `--ejecutar` confirmado.

**Controles reales:** los hooks de `.githooks/` (activos con `git config core.hooksPath .githooks`) y `comprobar.py git` valen para los dos agentes. El bloqueo de `.claude/hooks/rama-del-cambio.sh` es solo de Claude Code: Codex no lo tiene y debe comprobar la rama por sí mismo. Estas instrucciones no son una barrera técnica.

## 6. Verificar y contar lo verificado

- Python siempre con `.\.venv\Scripts\python.exe` (Windows 11, PowerShell).
- Las comprobaciones de `CLAUDE.md` y de la fase de cierre de `tasks.md` (`comprobar.py`, `build_dashboard.py` sin sincronizar, navegador).
- Al terminar, di qué comprobaciones has ejecutado, cuáles no y por qué. Lo no ejecutado queda «pendiente», nunca «superado». Una tarea se marca `[X]` solo después de verificarla.
