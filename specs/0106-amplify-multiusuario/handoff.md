# Handoff de la spec 0106

- **Spec**: 0106-amplify-multiusuario
- **Rama**: feature/0106-amplify-multiusuario
- **Copia oficial**: .
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code (escritor activo desde el 2026-12-17 por indicación del propietario; Codex no escribe mientras dure)
- **Estado**: implementación
- **Fase completada**: T001–T006 (Codex); T007–T054 (Claude Code): base y US1–US5. Evidencias en evidencias/base.md, us1–us5.md y privacidad-apertura.md. Prueba del rol gestionado, proveedor real, coste real, textos de privacidad y CI remota pendientes; T038 con pregunta abierta.
- **Siguiente tarea autorizada**: T055, regenerar contratos y comprobaciones de cierre.
- **Commit base**: ddf777b3cb1c8d620302764212be11e023eb137b
- **Aprobaciones**: spec y plan aprobados expresamente por el propietario el 2026-12-17, según registro de la spec; autorización expresa para implementar Codex y Claude Code exclusivamente en 0106. No se autoriza publicación, integración, migración real, apertura pública ni gasto.
- **Comprobaciones**: setup oficial de tareas y prerrequisitos de análisis de Spec Kit, trazabilidad 28/28, 65 tareas consecutivas pendientes, hooks activos y comprobación de formato del registro de aprobaciones. Transferencia local verificada en Linux. Windows pendiente.
- **Bloqueos**: rol efectivo de Amplify, coste total y revisión de privacidad pendientes para apertura; revisar T038 antes de afectar al comportamiento de la ruta. No acceder a datos reales, secretos, Garmin, OpenAI ni facturación desde el agente; no activar servicios o planes de pago. Ejecutar la validación desde la raíz de la copia de trabajo y comprobar rama, commit y escritor antes de editar.
- **Implementadores del candidato**: Codex, Claude Code
- **Tercer auditor autorizado**: pendiente de designar por el propietario (ambos agentes han implementado; ninguno puede auditar el candidato)
- **Fecha**: 2026-12-17

## Instrucciones al receptor

Leer AGENTS.md, constitución, reglas y documentos de esta spec. Verificar rama, estado limpio, las dos aprobaciones, commit base y hooks. Continuar por la primera tarea pendiente. Claude Code puede auditar si no implementa. No modificar 0105 ni main. No ejecutar cambios reales del proveedor ni integrar sin permiso. Tras implementación, entregar candidato exacto con CI y evidencias sintéticas al auditor independiente que no haya participado en la implementación. Si Codex y Claude Code implementan, se requerirá tercero autorizado por el propietario; sin él se bloquea el cierre. Validar autoría y auditor independiente según T006 y evidencias/ci-preparacion.md.
