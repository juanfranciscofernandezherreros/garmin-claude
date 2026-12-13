# Handoff de la spec 0098

- **Spec**: 0098-importar-pdf-entrenamientos
- **Rama**: feature/0098-importar-pdf-entrenamientos
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: correcciones de la auditoría (T030–T034); commit auditado antes: 3a7986ae1a00c5744d2f7ab36d028289fd9ed142
- **Siguiente tarea autorizada**: reauditoría de solo lectura de A-002, A-003, A-005 y A-006 (`audit.md`, ciclo de corrección 1; A-001 y A-004 aceptados)
- **Commit base**: 4e70362
- **Aprobaciones**: spec aprobada (2026-12-12); plan y tareas aprobados por el propietario (2026-12-13), retención de 24 horas y 180 días
- **Comprobaciones**: 52 pruebas focalizadas de backend, 15 de Vitest, 9 de Playwright con `GARMIN_E2E_PUERTO=5411` (Windows reserva el 5290), tipos, build, `contrato` y `specs` en OK. `comprobar.py ci` no se ejecuta: el propietario lo confirma el 2026-12-13
- **Bloqueos**: la puerta de auditoría exige CI y el propietario ha decidido no ejecutarla en esta spec; antes de integrar falta su «pásalo»
- **Fecha**: 2026-12-13

## Documentación de ingeniería inversa (norma del propietario, 2026-12-13)

`docs/ingenieria-inversa.html` se regenera **cuando finaliza el desarrollo**, al cerrar el cambio y antes de integrarlo. Vale para esta spec y para las siguientes. Mientras tanto queda desalineado con cada commit: **el auditor no lo registra como hallazgo ni bloquea por ello**, tampoco por el aviso `docs` de `comprobar.py specs`.
