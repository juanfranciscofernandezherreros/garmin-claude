# Handoff de la spec 0098

- **Spec**: 0098-importar-pdf-entrenamientos
- **Rama**: feature/0098-importar-pdf-entrenamientos
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: corrección de A-006 (T035) y commit de la regla de CI escrita por Codex; commit auditado antes: 31bd9f13f6a06b390343e37ec680b67999338f2d
- **Siguiente tarea autorizada**: reauditoría de solo lectura de A-006 y del commit 887ad3f (`audit.md`, ciclo de corrección 2; el resto, corregido o aceptado)
- **Commit base**: 6d07429
- **Aprobaciones**: spec aprobada (2026-12-12); plan y tareas aprobados por el propietario (2026-12-13), retención de 24 horas y 180 días
- **Comprobaciones**: 53 pruebas focalizadas de backend y `pruebas_auditoria.py` de la 0086 en OK. La web no cambia desde la auditoría anterior (15 de Vitest y 9 de Playwright). `comprobar.py ci` no se ejecuta, por decisión del propietario. Sin probar con Garmin real el envío sin duración
- **Bloqueos**: ninguno para auditar; antes de integrar falta el «pásalo» del propietario
- **Fecha**: 2026-12-13

## Documentación de ingeniería inversa (norma del propietario, 2026-12-13)

`docs/ingenieria-inversa.html` se regenera **cuando finaliza el desarrollo**, al cerrar el cambio y antes de integrarlo. Vale para esta spec y para las siguientes. Mientras tanto queda desalineado con cada commit: **el auditor no lo registra como hallazgo ni bloquea por ello**, tampoco por el aviso `docs` de `comprobar.py specs`.
