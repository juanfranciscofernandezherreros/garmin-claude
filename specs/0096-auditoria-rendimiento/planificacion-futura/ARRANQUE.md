# Arranque exacto para Codex y Claude Code

Referencia inicial comprobada: rama chore/0096-auditoria-rendimiento, `d02207495770bca457cc5ea44d6e8aba18acdc1e`; [PR #75](https://github.com/juanfranciscofernandezherreros/garmin-claude/pull/75) abierta. Main en 3d083df4e8fcdac34c8d8be8e2a4a665bd6f165d al consultar. Usar SHA remoto vigente, no el histórico.

## Decisiones vigentes

Leer primero [APROBACIONES.md](APROBACIONES.md). Este registro sustituye cualquier indicación histórica de volver a pedir la aprobación del contenido ya aprobado. No cambia las puertas SDD ni el veto de integración de 0096.

## Bloqueos reales y solución

- Los 14 paquetes están fuera de carpetas activas de Spec Kit: check-prerequisites.ps1 exige FEATURE_DIR, plan.md y tasks.md reales en rama del cambio. Reglas exigen spec aprobada y aprobación del plan. No ejecutar speckit-implement sobre planificacion-futura ni copiar sus borradores a 0096/tasks.md.
- Investigación, modelo, quickstart, listas de calidad y diseños de contratos C/D/H están preparados como insumos. Las 14 specs, planes y 224 tareas de contenido ya están aprobadas; ver [APROBACIONES.md](APROBACIONES.md). No se reservan números.
- 0096: [CI remota verde comprobada](../evidencias/ci-remota.md). El propietario acepta fallo histórico local y no desea repetirlo. La auditoría histórica sigue BLOQUEADA; Codex reevalúa evidencia nueva y SHA vigente, sin falsear histórico ni cambiar validador. Validar transferencia y auditoría en copia real. Claude cierra T040–T042 únicamente cuando se cumplen las condiciones. PR abierta no autoriza merge.
- A usa harness aún no presente en main. No implementar A sobre main antiguo ni sobre rama 0096. Preparar revisión de A ahora; materializar su rama cuando 0096 esté integrada conforme a SDD (actualmente NO autorizada por el propietario). No inventar ramas/aprobaciones ni incorporar código de otro cambio a escondidas.

## Recepción local de 0096

En la copia oficial de la rama:

```powershell
git status --short
git branch --show-current
git fetch origin
git log --oneline HEAD..origin/chore/0096-auditoria-rendimiento
git log --oneline origin/chore/0096-auditoria-rendimiento..HEAD
git config --get core.hooksPath
Test-Path .githooks/pre-commit
Test-Path .githooks/commit-msg
Test-Path .githooks/pre-push
```

Si está en esa rama, limpia y solo atrasada, actualizar con git pull --ff-only origin chore/0096-auditoria-rendimiento. Si diverge, informar; no reset, force ni descartar cambios. Confirmar Python real de .venv; no inventar ruta local. Validar transferencia con comprobar.py transferencia. Codex reevalúa audit.md con CI remota, diff y SHA exacto; tras modificaciones de cierre fuera de audit/handoff renovar vigencia. Autorización de integración separada.

## Materializar A

Leer A-medicion-fiable/spec.borrador.md, plan.borrador.md, tasks.borrador.md, analysis.borrador.md y auxiliares. Trasladar la aprobación expresa del contenido de la spec, según APROBACIONES.md: P10 reparar benchmark histórico, P27 procedencia exacta, P28 aislamiento de build, sin cambiar producto ni datos reales. Beneficio: fiabilidad de mediciones futuras, no mejora directa del entrenamiento. Confirmar si 0097 es siguiente número libre en ese momento. Cuando base lista, copia limpia con main actualizado: antes de escribir fichero, seleccionar nombre real según git.md, establecer GIT_BRANCH_NAME, ejecutar /speckit-specify y verificar hook speckit-git-feature y rama exacta. Spec real usa plantilla local: carpeta/fecha/petición/estado, aporte media, historias priorizadas, casos límite, requisitos, datos sensibles, pendientes y registro; sin placeholders. Registrar aprobación real de spec concedida el 2026-12-11 para el contenido del manifest. Solo después /speckit-plan, /speckit-tasks, /speckit-analyze con auxiliares, confirmar rutas, adaptar tareas con [USn] y fase fija de registro y cierre. Registrar aprobación real del plan ya concedida para ese contenido y handoff de planificación en rama real. Si Codex local no está disponible, AGENTS.md permite que Claude haga preparación con mismas aprobaciones. Si se altera sustantivamente el contenido aprobado, solicitar nueva decisión solo para ese cambio.

```powershell
.\.specify\scripts\powershell\check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks
```

Debe resolver specs/NNNN-nombre del cambio, no 0096 ni planificacion-futura. Si falla, corregir materialización antes de editar. Usar plantilla handoff real según AGENTS.md; no se puede precrear handoff válido sin ruta local, SHA y fase reales.

## Ejecución y bloques sucesivos

Claude implementa bloque aprobado, escribe pruebas durante desarrollo, las agrupa al final, conserva hooks/guardas. Cada tarea tiene evidencia antes de marcar [X]. Actualiza Pn solo cuando corresponde. Deja handoff validado, receptor Codex, SHA exacto, estado verificación y «LISTO PARA CODEX: SÍ» si procede. Codex audita cuando las reglas lo exijan; preferencia del propietario por auditoría global cuando sea compatible. Usuario autoriza cada publicación y cada integración por separado. Después siguiente bloque conforme a dependencias. No abrir 14 cambios en misma rama ni dar specs aprobadas por publicación.

## Decisiones que no deben repetirse

No volver a preguntar al propietario si desea repetir CI histórica: ya dijo no y existe CI remota verde. El propietario ya ha aprobado el contenido de las 14 specs y planes/224 tareas; registrar sus aprobaciones al materializar, sin volver a preguntarle por lo mismo. También aprueba cierre de 0096 condicionado a validación. NO autoriza integración de 0096; esperar autorización antes de merge y no iniciar A sobre base incorrecta. Los futuros push/PR/merge requieren permiso específico.
