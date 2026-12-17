# Handoff de la spec 0106

- **Spec**: 0106-amplify-multiusuario
- **Rama**: feature/0106-amplify-multiusuario
- **Copia oficial**: /workspace/scratch/b0b4b2271e2c/garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Codex (primer escritor propuesto; Claude Code también autorizado mediante transferencia)
- **Estado**: tareas preparadas
- **Fase completada**: Spec y plan aprobados, 65 tareas y análisis de coherencia documentados; excepción temporal de roles aprobada (constitución 12.0.0).
- **Siguiente tarea autorizada**: T001, validación de la transferencia y preflight de preparación local.
- **Commit base**: 2104bb9c67899098c0c35107a92281814abd393d
- **Aprobaciones**: spec y plan aprobados expresamente por el propietario el 2026-12-17, según registro de la spec; autorización expresa para implementar Codex y Claude Code exclusivamente en 0106. No se autoriza publicación, integración, migración real, apertura pública ni gasto.
- **Comprobaciones**: setup oficial de tareas y prerrequisitos de análisis de Spec Kit, trazabilidad 28/28, 65 tareas consecutivas pendientes, hooks activos y comprobación de formato del registro de aprobaciones. No se ejecutó el validador Python oficial por falta del entorno Windows; hacerlo en la copia de implementación antes de iniciar T001.
- **Bloqueos**: rol efectivo de Amplify, coste total y revisión de privacidad pendientes para apertura; revisar T038 antes de afectar al comportamiento de la ruta. No acceder a datos reales, secretos, Garmin, OpenAI ni facturación desde el agente; no activar servicios o planes de pago. Si se usa otra copia, actualizar la ruta y validar el handoff antes de editar.
- **Implementadores del candidato**: ninguno todavía; registrar cada implementador real y commits antes de la auditoría.
- **Fecha**: 2026-12-17

## Instrucciones al receptor

Leer AGENTS.md, constitución, reglas y documentos de esta spec. Verificar rama, estado limpio, las dos aprobaciones, commit base y hooks. Empezar por T001; todas las tareas están pendientes. No modificar 0105 ni main. No ejecutar cambios reales del proveedor ni integrar sin permiso. Tras implementación, entregar candidato exacto con CI y evidencias sintéticas al auditor independiente que no haya participado en la implementación. Si Codex y Claude Code implementan, se requerirá tercero autorizado por el propietario; sin él se bloquea el cierre. T006 debe adaptar y verificar el validador específico de 0106 antes de la auditoría.
