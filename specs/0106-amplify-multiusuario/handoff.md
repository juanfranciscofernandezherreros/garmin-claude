# Handoff de la spec 0106

- **Spec**: 0106-amplify-multiusuario
- **Rama**: feature/0106-amplify-multiusuario
- **Copia oficial**: /workspace/scratch/b0b4b2271e2c/garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: tareas preparadas
- **Fase completada**: Spec y plan aprobados, 65 tareas y análisis de coherencia documentados.
- **Siguiente tarea autorizada**: T001, validación de la transferencia y preflight de preparación local.
- **Commit base**: 935f57a1a4f053e6be8aef37b28c5f6c5ad40a78
- **Aprobaciones**: spec y plan aprobados expresamente por el propietario el 2026-12-17, según registro de la spec. No se autoriza publicación, integración, migración real, apertura pública ni gasto.
- **Comprobaciones**: setup oficial de tareas y prerrequisitos de análisis de Spec Kit, trazabilidad 28/28, 65 tareas consecutivas pendientes, hooks activos y comprobación de formato del registro de aprobaciones. No se ejecutó el validador Python oficial por falta del entorno Windows; hacerlo en la copia de implementación antes de iniciar T001.
- **Bloqueos**: rol efectivo de Amplify, coste total y revisión de privacidad pendientes para apertura; revisar T038 antes de afectar al comportamiento de la ruta. No acceder a datos reales, secretos, Garmin, OpenAI ni facturación desde el agente; no activar servicios o planes de pago. Si se usa otra copia, actualizar la ruta y validar el handoff antes de editar.
- **Fecha**: 2026-12-17

## Instrucciones al receptor

Leer AGENTS.md, constitución, reglas y documentos de esta spec. Verificar rama, estado limpio, las dos aprobaciones, commit base y hooks. Empezar por T001; todas las tareas están pendientes. No modificar 0105 ni main. No ejecutar cambios reales del proveedor ni integrar sin permiso. Tras implementación, entregar candidato exacto con CI y evidencias sintéticas a Codex para auditoría independiente.
