# Handoff de la spec 0106

- **Spec**: 0106-amplify-multiusuario
- **Rama**: feature/0106-amplify-multiusuario
- **Copia oficial**: .
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code (escritor activo desde el 2026-12-17 por indicación del propietario; Codex no escribe mientras dure)
- **Estado**: implementación
- **Fase completada**: T001–T006 (Codex); T007–T055, T059, T060 y T062 (Claude Code). Evidencias en evidencias/ (base, us1–us5, navegador, ci, privacidad-apertura). Después, a petición del propietario: migración y conexiones sin roles propios en Amplify, RLS forzada al dueño (`migrations/20261217170000_rls_forzada.sql`) y P6 (vistas parciales); despliegue `preview` en verde. Pendientes: P9 (comprobar BYPASSRLS de amplify_admin), T056 (Windows y CI remota), T057 (entorno gestionado autorizado), T058 (coste y privacidad del propietario), T061 (criterios al cierre) y T063–T065 (auditoría por un tercero y cierre).
- **Siguiente tarea autorizada**: T056, ejecución oficial de las comprobaciones en Windows y en la CI remota (requiere al propietario).
- **Commit base**: ddf777b3cb1c8d620302764212be11e023eb137b
- **Aprobaciones**: spec y plan aprobados expresamente por el propietario el 2026-12-17, según registro de la spec; autorización expresa para implementar Codex y Claude Code exclusivamente en 0106. No se autoriza publicación, integración, migración real, apertura pública ni gasto.
- **Comprobaciones**: setup oficial de tareas y prerrequisitos de análisis de Spec Kit, trazabilidad 28/28, 65 tareas consecutivas pendientes, hooks activos y comprobación de formato del registro de aprobaciones. Transferencia local verificada en Linux. Windows pendiente.
- **Bloqueos**: T056 necesita Windows y una PR para la CI remota (no autorizada); T057 necesita autorización para probar en Amplify (aislamiento con RLS forzada y `garmin.aislamiento_base()`, proveedor, alta cerrada, delete-user; amplify_admin no puede crear roles ni hacer SET ROLE); T058 necesita la evidencia de facturación y la aprobación de los textos de privacidad; T038/P5 pregunta abierta sobre POST /recalculo; la auditoría exige un tercer auditor autorizado por el propietario. No acceder a datos reales, secretos, Garmin, OpenAI ni facturación desde el agente; no activar servicios o planes de pago.
- **Implementadores del candidato**: Codex, Claude Code
- **Tercer auditor autorizado**: pendiente de designar por el propietario (ambos agentes han implementado; ninguno puede auditar el candidato)
- **Fecha**: 2026-12-17

## Instrucciones al receptor

Leer AGENTS.md, constitución, reglas y documentos de esta spec. Verificar rama, estado limpio, las dos aprobaciones, commit base y hooks. Continuar por la primera tarea pendiente. Claude Code puede auditar si no implementa. No modificar 0105 ni main. No ejecutar cambios reales del proveedor ni integrar sin permiso. Tras implementación, entregar candidato exacto con CI y evidencias sintéticas al auditor independiente que no haya participado en la implementación. Si Codex y Claude Code implementan, se requerirá tercero autorizado por el propietario; sin él se bloquea el cierre. Validar autoría y auditor independiente según T006 y evidencias/ci-preparacion.md.
