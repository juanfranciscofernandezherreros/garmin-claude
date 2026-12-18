# Handoff de la spec 0106

- **Spec**: 0106-amplify-multiusuario
- **Rama**: feature/0106-amplify-multiusuario
- **Copia oficial**: .
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex (si el propietario le pide las comprobaciones de T056) y revisión del propietario
- **Estado**: verificación
- **Fase completada**: T001–T006 (Codex); T007–T055, T059–T063 (Claude Code), con lo pedido después por el propietario: migración y conexiones sin roles propios en Amplify, RLS forzada al dueño, P6 (vistas sin plan), registro abierto por defecto, contraseña de 6 caracteres, aviso de cuenta sin Garmin y nuevo diseño de la entrada. T064 retirada (constitución 13.0.0). Despliegue `preview` en verde. Evidencias en evidencias/.
- **Siguiente tarea autorizada**: revisión del propietario del candidato; después T056 (Windows y CI), T057 (prueba en Amplify, incluida P9), T058 (coste y privacidad) y T065 (cierre)
- **Commit base**: ddf777b3cb1c8d620302764212be11e023eb137b
- **Aprobaciones**: spec y plan aprobados expresamente por el propietario el 2026-12-17, según registro de la spec; autorización expresa para implementar Codex y Claude Code exclusivamente en 0106. No se autoriza publicación, integración, migración real, apertura pública ni gasto.
- **Comprobaciones**: candidato `2369af044b234887e2319e6bef3d14576b3d5008` (riesgo crítico): `comprobar.py ci` 17/18 obligatorias (solo `backend`, con los fallos de la línea base), `docs`, `reglas`, `specs` y `transferencia` en OK; 8 pruebas de Amplify sin roles, aislamiento multiusuario, 35 de Node, 129 de Vitest, 65 E2E del panel y 6 de 7 de la entrada (la séptima falla sin base, como antes). Linux; Windows pendiente.
- **Bloqueos**: T056 necesita Windows y una PR para la CI remota (no autorizada); T057 necesita autorización para probar en Amplify (aislamiento con RLS forzada y `garmin.aislamiento_base()`, proveedor, alta cerrada, delete-user; amplify_admin no puede crear roles ni hacer SET ROLE); T058 necesita la evidencia de facturación y la aprobación de los textos de privacidad; T038/P5 pregunta abierta sobre POST /recalculo; No acceder a datos reales, secretos, Garmin, OpenAI ni facturación desde el agente; no activar servicios o planes de pago.
- **Implementadores del candidato**: Codex, Claude Code
- **Candidato**: `2369af044b234887e2319e6bef3d14576b3d5008`
- **Tercer auditor autorizado**: no se requiere (constitución 13.0.0, decisión del propietario del 2026-12-18; T064 retirada)
- **Fecha**: 2026-12-18

## Instrucciones al receptor

Leer AGENTS.md, constitución, reglas y documentos de esta spec. Verificar rama, estado limpio, las dos aprobaciones, commit base y hooks. Continuar por la primera tarea pendiente. Claude Code puede auditar si no implementa. No modificar 0105 ni main. No ejecutar cambios reales del proveedor ni integrar sin permiso. Tras implementación, entregar candidato exacto con CI y evidencias sintéticas al auditor independiente que no haya participado en la implementación. Si Codex y Claude Code implementan, se requerirá tercero autorizado por el propietario; sin él se bloquea el cierre. Validar autoría y auditor independiente según T006 y evidencias/ci-preparacion.md.
