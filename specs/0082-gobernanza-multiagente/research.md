# Investigación técnica — Spec 0082

**Fecha**: 2026-12-07 | **Estado**: investigación documental; validación local pendiente.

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

### Evidencias a completar

| Comprobación | Resultado |
|---|---|
| Número 0082 y rama disponibles | Pendiente |
| Versiones instaladas | Pendiente |
| Comando de instalación soportado | Pendiente |
| Rutas generadas / diff | Pendiente |
| Plantillas españolas y numeración intactas | Pendiente |
| Hooks Git activos y extensión funcional | Pendiente |
| Sesiones nuevas y transferencia real | Pendiente |

No incluir salidas con secretos, datos de salud o conversaciones completas. Registrar solo resultados necesarios y reproducibles.
