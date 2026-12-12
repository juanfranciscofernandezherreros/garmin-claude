# Arranque activo — programa ampliado 0096

**Vigente 2026-12-11.** Autoridad: [DECISIONES-DEFINITIVAS.md](DECISIONES-DEFINITIVAS.md), [APROBACIONES.md](APROBACIONES.md), constitución 6.0.0 y reglas actualizadas. Las instrucciones anteriores de materializar 14 ramas, esperar merge de 0096 o pedir aprobación repetida quedan sustituidas. La implementación será A–N dentro de `chore/0096-auditoria-rendimiento` y de la spec ampliada, sin tocar main. El usuario aprueba contenido y adaptación SDD. No hay permiso de publicación de implementación ni merge.

## Inicio inmediato

En la copia oficial que contiene la rama, con un solo agente escritor, ejecutar comprobaciones locales (no una suite):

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
````

Si la rama es la indicada, está limpia y solo atrasada, actualizar `git pull --ff-only origin chore/0096-auditoria-rendimiento`. Si diverge, preservar cambios y no reset/force/stash automático. Si hooks no están activos, configurarlos según AGENTS.md y verificar. Confirmar ruta oficial del handoff y Python real de .venv; si cambió, actualizar con dato local real, commit y validación en limpio. No inventar ruta ni resultados. Validar `comprobar.py transferencia specs/0096-auditoria-rendimiento/handoff.md` con intérprete del proyecto. Si falta dependencia local de herramientas, resolver con instalación fijada y segura conforme al plan aprobado, sin secretos; no probar contra base real.

Leer [spec.md](../spec.md), [plan.md](../plan.md), [tasks.md](../tasks.md), [analysis.md](../analysis.md), handoff.md y reglas. **Primera tarea pendiente: T043.** T001–T039 verificadas históricas; T040–T042 se conservan para después de la fase global. No ejecutar nuevo /speckit-specify ni crear otra rama. Comprobar resolución activa de Spec Kit si se necesita (check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks debe resolver 0096); las tareas activas también se pueden ejecutar a mano según sdd.md. No fingir que se ha ejecutado Spec Kit local desde ChatGPT.

## Ejecución

Seguir T043 y bloques A–N en tasks.md. Revisar diseño detallado de cada paquete, confirmar rutas e interfaces, escribir código/tests, dejar commits locales y registro de decisiones/progreso. Mantener tareas sin marcar hasta verificar. No lanzar suites unitarias, integración, frontend/e2e, CI ni benchmarks de aceptación por tarea o bloque. Guardas y hooks obligatorios, diagnóstico previo imprescindible y validación focalizada de dependencias/migraciones seguras no se aplazan. Corregir fallos propios y verificar; no preguntar por adaptaciones técnicas dentro de requisitos. Dependencias compatibles/seguras/justificadas, API y esquema con compatibilidad, migración y recuperación sintética aprobados. No acceder a datos reales, sincronizar, publicar, integrar ni debilitar pruebas/seguridad. Objetivos de rendimiento incumplidos: registrar evidencia y seguir. Nuevos defectos fuera de alcance: P29+ en spec.md. Bloqueo real: resolver autónomamente si está dentro del alcance, si no, registrar y continuar tareas independientes; no simular verificación.

## Final único

Tras A–N, T184–T191: batería global backend/frontend, medición comparativa final, correcciones y comprobaciones necesarias, docs generadas y CI final completa. Mantener la CI automática de GitHub, no repetir la pasada histórica de 0096 ni sus mediciones. Actualizar Pn solo con evidencia. T040: handoff real para Codex independiente, riesgo crítico, SHA exacto y verificación de transferencia; emitir «LISTO PARA CODEX: SÍ» solo si verificación real permite recepción, si no «NO» y motivo. T041/T042: cierre condicionado ya aprobado por propietario, auditoría válida y resumen; renovar vigencia si cierre cambia ficheros. No solicitar de nuevo aprobación del contenido ni cierre condicionado. Si auditoría intermedia es obligatoria, respetarla; en caso contrario, una entrega final. No push de implementación ni merge hasta autorización específica; dejar commits locales para auditor en la misma copia. Si se requiere publicar para revisión remota, pedir permiso de publicación, no asumirlo.

## Evidencia histórica

Los informes y CI remotas verdes previas se conservan en evidencias/ y handoff. No equivalen a CI ni auditoría del producto ampliado. El audit.md histórico no se modifica durante implementación. No usarlo para integrar. Ver [registro de decisiones](DECISIONES-DEFINITIVAS.md).
