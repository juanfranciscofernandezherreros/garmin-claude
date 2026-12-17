# Handoff de la spec 0106

- **Spec**: 0106-amplify-multiusuario
- **Rama**: feature/0106-amplify-multiusuario
- **Copia oficial**: /workspace/scratch/b0b4b2271e2c/garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Codex (escritor activo; Claude Code también autorizado mediante transferencia)
- **Estado**: implementación
- **Fase completada**: preparación local T001–T006. Evidencias en la carpeta evidencias. Pruebas gestionadas y CI remota pendientes.
- **Siguiente tarea autorizada**: T007, preparar las pruebas de migración antes de SQL.
- **Commit base**: 72bb02840299f3337e21a54059a29d3857cd6ad9
- **Aprobaciones**: spec y plan aprobados expresamente por el propietario el 2026-12-17, según registro de la spec; autorización expresa para implementar Codex y Claude Code exclusivamente en 0106. No se autoriza publicación, integración, migración real, apertura pública ni gasto.
- **Comprobaciones**: setup oficial de tareas y prerrequisitos de análisis de Spec Kit, trazabilidad 28/28, 65 tareas consecutivas pendientes, hooks activos y comprobación de formato del registro de aprobaciones. Transferencia local verificada en Linux. Windows pendiente.
- **Bloqueos**: rol efectivo de Amplify, coste total y revisión de privacidad pendientes para apertura; revisar T038 antes de afectar al comportamiento de la ruta. No acceder a datos reales, secretos, Garmin, OpenAI ni facturación desde el agente; no activar servicios o planes de pago. Si se usa otra copia, actualizar la ruta y validar el handoff antes de editar.
- **Implementadores del candidato**: Codex
- **Fecha**: 2026-12-17

## Instrucciones al receptor

Leer AGENTS.md, constitución, reglas y documentos de esta spec. Verificar rama, estado limpio, las dos aprobaciones, commit base y hooks. Continuar por la primera tarea pendiente. Claude Code puede auditar si no implementa. No modificar 0105 ni main. No ejecutar cambios reales del proveedor ni integrar sin permiso. Tras implementación, entregar candidato exacto con CI y evidencias sintéticas al auditor independiente que no haya participado en la implementación. Si Codex y Claude Code implementan, se requerirá tercero autorizado por el propietario; sin él se bloquea el cierre. Validar autoría y auditor independiente según T006 y evidencias/ci-preparacion.md.
