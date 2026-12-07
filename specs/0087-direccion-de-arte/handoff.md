# Handoff de la spec 0087

- **Spec**: 0087-direccion-de-arte
- **Rama**: feature/0087-direccion-de-arte
- **Copia oficial**: C:\\Develop\\garmin-claude\\.claude\\worktrees\\angry-fermat-f44195
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: análisis
- **Fase completada**: análisis de diseño de las 10 pestañas (escritorio y 375 px, claro y oscuro) y spec aprobada por el propietario
- **Siguiente tarea autorizada**: plan técnico con `$speckit-plan` (plan.md, research.md, quickstart.md), para la aprobación del propietario; después `$speckit-tasks` y `$speckit-analyze`. No implementar.
- **Commit base**: 71fbb78075dd4ab3b0e7ec3b9a5e8032583ad5b5
- **Aprobaciones**: spec aprobada por el propietario el 2026-12-07 con las decisiones por defecto de «Supuestos» (fuentes del sistema, barra inferior móvil con Hoy, Agenda, Plan y Resumen, entrega en fases P1/P2/P3, app nativa como pendiente P1); plan pendiente
- **Comprobaciones**: `git status` limpio; rama `feature/0087-direccion-de-arte` sin seguimiento de `main` y sin subir; `git log --oneline origin/main..` con 3 commits `docs(0087)`; `comprobar.py specs` con specs, reglas y docs en OK; `comprobar.py git` con un error de configuración (ver bloqueos)
- **Bloqueos**: `core.hooksPath` del repositorio vale la ruta absoluta `C:\Develop\garmin-claude\.githooks` en lugar de `.githooks`, así que `comprobar.py git` y `comprobar.py transferencia` lo marcan como error. Los hooks se ejecutan, pero es configuración compartida con la carpeta principal (ahora en la rama de la spec 0086): que el propietario decida si se ejecuta `git config core.hooksPath .githooks` antes de seguir.
- **Fecha**: 2026-12-07
