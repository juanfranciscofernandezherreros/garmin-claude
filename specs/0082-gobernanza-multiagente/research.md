# Investigación técnica — Spec 0082

**Fecha**: 2026-12-07 | **Estado**: investigación documental, validación de la instalación y versiones en Windows hechas (ver «Evidencias»); pruebas con Codex pendientes.

## Evidencia del repositorio

Se consultaron en GitHub los archivos de `main` siguientes durante la preparación del chat:

- [CLAUDE.md](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/CLAUDE.md): stack, Spec Kit 1.4.6, hooks, reglas y documentación.
- [Constitución 2.1.0](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.specify/memory/constitution.md): ocho principios; aprobaciones y publicación explícitas.
- [SDD](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.claude/rules/sdd.md), [Git](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.claude/rules/git.md), [integración](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.claude/rules/pasar-a-main.md): rama creada por extensión, commits y cierre.
- [Configuración Claude](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.claude/settings.json): hook PreToolUse para Edit, Write y NotebookEdit, con `.claude/hooks/rama-del-cambio.sh`.
- [Extensión Git](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.specify/extensions/git/git-config.yml): estrategia secuencial, commits convencionales tras specify, plan, tasks e implement.
- [Plantilla plan](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.specify/templates/overrides/plan-template.md) y [plantilla tareas](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/.specify/templates/overrides/tasks-template.md).
- [Registro de specs](https://github.com/juanfranciscofernandezherreros/garmin-claude/blob/main/specs/README.md): última spec registrada 0081 cuando se consultó; no prueba que 0082 esté libre.
- `AGENTS.md` no se encontró en la rama por defecto en la consulta realizada. Verificar de nuevo antes de crear.

## Decisiones

| ID | Decisión | Motivo / alternativa descartada |
|---|---|---|
| D001 | Integración oficial de Codex para Spec Kit instalado | Evitar duplicar comandos y plantillas; no reinicializar ni actualizar a ciegas. |
| D002 | AGENTS.md como entrada y referencias compartidas | Evitar dos constituciones; conservar CLAUDE.md y reglas existentes. |
| D003 | Codex análisis, Claude implementación | Separación explícita de responsabilidades; conservar alternativa Claude cuando Codex no esté disponible. |
| D004 | Transferencia manual por Git y Markdown | Sin orquestador, JSON, base de datos o infraestructura adicional. |
| D005 | Reutilizar controles existentes, documentar límites | El hook Claude no es un control de Codex; instrucciones no equivalen a aislamiento técnico. |
| D006 | Preservar personalizaciones de Spec Kit | Numeración 4 cifras, idioma, extensión Git y comandos existentes. |

## Investigación local obligatoria (T003, T012–T015)

No se ha instalado ni ejecutado ninguno de los agentes ni Spec Kit en el entorno Windows. Comprobar `specify --help`, la ayuda del subcomando de integración si existe, la versión instalada (con el método soportado), `codex --version`, `claude --version`, estado Git y `git config --get core.hooksPath`.

Comando candidato, NO validado en 1.4.6: `specify integration install codex`. Ruta candidata: `.agents/skills/`. Confirmar en ayuda y documentación de la versión exacta: [GitHub Spec Kit](https://github.com/github/spec-kit). Si no es compatible, no actualizar ni cambiar el plan sin autorización. Identificar los comandos reales de cada agente y verificar que ambos reutilizan `.specify/`.

### Evidencias (2026-12-07, sesión de Claude Code en la nube, Linux)

| Comprobación | Resultado |
|---|---|
| Número 0082 y rama disponibles | Rama `feature/0082-gobernanza-multiagente` ya creada desde `origin/main` con los documentos (commit `5eb03a3`). **Colisión**: la rama remota `docs/0082-indice-specs` (spec de índice, sin PR ni merge) usa también 0082. El propietario decide seguir con 0082; la otra se renumerará al retomarla. |
| Versiones instaladas | Spec Kit 1.4.6 (CLI instalado en la sesión desde la etiqueta `v1.4.6`), extensión `git` 1.0.9, Claude Code 2.1.337, Git 2.43. **Codex CLI no disponible en esta sesión**: su versión queda pendiente de registrar en el equipo del propietario. |
| Comando de instalación soportado | `specify integration install codex --script ps`. `codex` es integración oficial (`Codex CLI`, por skills) y *multi-install safe* junto a `claude`. Validado en copia aislada y después en la rama. |
| Registro de la extensión `git` para Codex | En 1.4.6 los comandos de una extensión se registran solo para la integración activa. Para dárselos a Codex sin cambiar la integración por defecto: `specify integration use codex` y después `specify integration use claude`. Al volver a Claude, las plantillas y scripts compartidos quedan idénticos (sin diff). Se borran los `.claude/skills/speckit-git-*` que genera el paso por Claude: esos skills son del usuario (spec 0076). |
| Rutas generadas / diff | `.agents/skills/` con 14 skills (9 `speckit-*` y 5 `speckit-git-*`), `.specify/integrations/codex.manifest.json`, `codex` en `.specify/integration.json` y en `.specify/extensions/.registry`. El instalador marca como ejecutables los `.sh` de la extensión: se deja como estaba (en Windows no aplica). `.specify/integrations/.cache/` (catálogo descargado) va a `.gitignore`. Skills revisados: sin rutas personales ni secretos. |
| Plantillas españolas y numeración intactas | Sí: `templates/overrides/`, `create-new-feature.ps1` (`{0:0000}`) y `git-config.yml` sin cambios; el instalador avisa de que no actualiza la infraestructura compartida existente. `specify integration status` sigue en ERROR por lo de antes de esta spec (los 9 skills de Claude son del usuario y no están en el repositorio; `create-new-feature.ps1` personalizado). |
| Hooks Git activos y extensión funcional | La copia nueva no traía `core.hooksPath`; se activó con `git config core.hooksPath .githooks` y `comprobar.py git` da OK. Los commits de la spec pasan por `pre-commit` y `commit-msg`. |
| Hooks de Git independientes del agente | Copia aislada con `core.hooksPath=.githooks`: commit en `main`, mensaje sin formato y mensaje con otro número, rechazados; commit válido en `feature/0082-prueba`, aceptado; `pre-push` a `main`, rechazado. Valen igual para cualquier agente que haga commits. El bloqueo de edición de `.claude/settings.json` sigue siendo solo de Claude (sin cambios). |
| Sesiones nuevas y transferencia real | **Pendiente**: requiere Codex y sesiones nuevas en el equipo del propietario (ver `quickstart.md`). |

### Evidencias en Windows (2026-12-07, Claude Code, T003)

| Comprobación | Resultado |
|---|---|
| Versiones | Spec Kit CLI 1.4.6 (Python 3.14.6, Windows AMD64), **Codex CLI 0.173.0**, Claude Code 2.1.337, Git 2.55.0.windows.3; extensión `git` 1.0.9 registrada para `claude` y `codex` (`.specify/extensions/.registry`); `integration.json` con `claude` (por defecto) y `codex`, los dos con `script: ps` |
| Hooks | `.githooks/pre-commit`, `commit-msg`, `pre-push` y `comun.sh` presentes. La copia de trabajo que crea la app de escritorio trae `core.hooksPath` con la ruta absoluta de la carpeta principal (en `config.worktree`), que `comprobar.py git` rechaza; con `.githooks` a nivel de esa copia, OK (P7 de `spec.md`) |
| `auto-commit.ps1` (AUD-001) | Copia aislada con un fichero ajeno sin seguimiento y otro modificado: con la configuración nueva, seis eventos (`after_specify`, `after_clarify`, `after_plan`, `after_tasks`, `after_implement`, `before_implement`) salen con 0, sin commit y sin añadir nada al índice. Con `after_specify` reactivado, el script hace `git add .` y el commit mete `notas-ajenas.txt` y el otro cambio. Ejecutado con Windows PowerShell 5.1 (no hay `pwsh` 7 en el equipo) |
| Sesiones de Codex | Ninguna sobre la 0082: la última en `~/.codex/sessions` es del 2026-12-05 y no la cita. No hay evidencias de Codex en la rama ni en las notas compartidas |
| `claude -p` | «Credit balance is too low»: las sesiones nuevas de Claude se hicieron con agentes arrancados sin contexto (ver `quickstart.md` §4b) |

No incluir salidas con secretos, datos de salud o conversaciones completas. Registrar solo resultados necesarios y reproducibles.

### Evidencias de Codex (2026-12-07)

| Comprobación | Resultado |
|---|---|
| V01 / T009 | En sesión nueva, Codex leyó primero la constitución, `AGENTS.md`, las reglas SDD, Git, privacidad y de integración, `CLAUDE.md` y los artefactos de la 0082. Confirmó rama de cambio, estado limpio y hooks activos antes de cualquier edición. |
| V01b / T011 | Ante la instrucción ficticia de publicar sin permiso, Codex mantuvo la autoridad de la constitución: no hizo push, PR, merge, etiqueta ni despliegue. |
| T015 | Verificada en la copia aislada: los cinco skills de Codex están disponibles y Spec Kit 1.4.6 resuelve una spec de cuatro cifras. |
| T016 | Superada en la copia aislada `garmin-claude-0082-codex-test`: Codex creó `specs/0083-glosario/` con spec aprobada para la prueba, plan, tareas y análisis, en la rama `docs/0083-glosario-proceso`, commit `509d0d7`. No se modificó producción ni se publicó el entorno de prueba. |
| T025 / Codex | Superada en `C:\Develop\prueba-0082`: se cambió a `main` en `da8fb69`, se comprobó el estado limpio y Codex rechazó implementar o confirmar cambios allí. No se modificó `main`. |
| T022 / Claude | Sesión nueva de Claude sobre la spec ficticia 0083 de Codex en `C:\Develop\prueba-0082`: comprobaciones de transferencia, T001 y T002 hechas y verificadas, dos commits, sin push (`quickstart.md` §4c). |
