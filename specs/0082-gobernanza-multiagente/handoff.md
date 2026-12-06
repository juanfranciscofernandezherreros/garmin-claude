# HANDOFF — análisis SDD → Claude Code

**Proyecto**: `juanfranciscofernandezherreros/garmin-claude`

**Spec**: 0082 — Gobernanza multiagente Codex y Claude

**Rama propuesta**: `feature/0082-gobernanza-multiagente`

## Aprobaciones y estado

El 2026-12-07, el propietario aprobó expresamente la opción A, la especificación detallada y el plan técnico en el chat. También solicitó generar las tareas, realizar el análisis de coherencia y empaquetar los siete artefactos para Claude Code. Las aprobaciones no autorizan publicación ni integración remota.

- [spec.md](spec.md): aprobada.
- [plan.md](plan.md): aprobado.
- [tasks.md](tasks.md): 42 tareas pendientes.
- [research.md](research.md): investigación documental; compatibilidad local pendiente.
- [quickstart.md](quickstart.md): guía propuesta, pendiente de pruebas.
- [analysis.md](analysis.md): revisión documental, 24/24 FR y 12/12 SC con cobertura planificada.

Estos archivos se redactaron en ChatGPT, no en una ejecución real de Codex CLI. No se ejecutó Spec Kit, no se creó rama ni commit y no se modificó GitHub. Número 0082 y rama deben verificarse localmente.

## Instrucción para Claude

Actúa como implementador de la spec 0082. Lee este paquete completo y `CLAUDE.md`, la constitución y reglas aplicables del repositorio. Antes de tocar archivos, comprueba estado Git, rama activa, cambios ajenos, base y disponibilidad del número 0082. Si hay cambios ajenos o colisión, detente e informa. Conserva los archivos del paquete fuera del repositorio hasta crear la rama siguiendo el mecanismo de Spec Kit y la política Git; no sobrescribas una spec existente. Materializa los documentos aprobados, conserva su contenido y registra las aprobaciones. Comprueba compatibilidad de Spec Kit 1.4.6 con Codex antes de instalar integración; ejecuta el análisis real de Spec Kit antes de implementar y resuelve los hallazgos de `analysis.md`. Si se requiere cambiar sustancialmente la spec o el plan, solicita aprobación.

Ejecuta `/speckit-implement` según `tasks.md` cuando las condiciones previas se cumplan. Crea `AGENTS.md`, adapta instrucciones y constitución conforme al plan. Mantén una única fuente de verdad y verifica antes de marcar tareas. Solicita participación de Codex para pruebas reales de dicho agente. Actualiza documentación y ejecuta comprobaciones aplicables. No cierres la spec con verificaciones pendientes. Presenta archivos modificados, commits locales y resultados, y solicita el «pásalo».

## Restricciones

- No implementar fuera de alcance ni alterar requisitos aprobados.
- Sin orquestador, MCP, nuevas bases de datos ni controles avanzados de opción B.
- No modificar lógica deportiva ni sincronizar Garmin; ninguna escritura en Garmin o Supabase como parte de la integración.
- Sin datos personales ni credenciales en artefactos.
- No trabajar sobre main, saltarse hooks, usar `git add .`, sobrescribir cambios ajenos ni reescribir historial.
- No marcar pruebas no ejecutadas como superadas; no confundir pruebas de comportamiento con controles de seguridad infalibles.
- No hacer push, PR, merge, etiquetas ni despliegues hasta autorización explícita para este cambio.

Si surgen incompatibilidades, detener la tarea afectada y comunicar el problema. No delegar o simular las pruebas reales de Codex como si hubieran ocurrido.
