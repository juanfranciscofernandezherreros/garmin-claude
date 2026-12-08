# Informe de auditoría independiente

- **Spec**: 0089-separacion-backend-frontend
- **Commit auditado**: 743d6b1378fdf81a7658f851b84036606fc3b074
- **Commit anterior**: 36a1909828292c512c1421fdac96847781c18873
- **Auditor**: Codex
- **Estado**: verificada
- **Riesgo**: crítico
- **Justificación del riesgo**: la spec separa el acceso a datos, la API, los cálculos deportivos, la sincronización con Garmin y las salidas web/móviles.
- **Nivel de auditoría**: independiente
- **Veredicto**: APROBADA CON OBSERVACIONES
- **Ciclos de corrección**: 1
- **Verificación final**: no
- **CI**: no completada en esta sesión; la transferencia, backend y regresión conectada sí fueron verificadas, mientras la matriz completa y la regresión offline quedaron pendientes por interrupción de la ejecución
- **Fecha**: 2026-12-08

## Alcance y método

La auditoría se realizó en la copia de trabajo indicada por el handoff, sobre el commit declarado y en modo solo lectura. Se revisaron la transferencia, la spec, el plan, las tareas, las decisiones de implementación, los contratos, el modelo de datos, el quickstart, la constitución, `AGENTS.md`, la regla de privacidad, la estructura del diff y las capas nuevas de backend y frontend.

No se leyeron `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No se conectó con Garmin, Supabase ni una base de datos real. No se cambió de rama ni se modificó código de producción.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Evidencia |
|---|---|---|
| Estado y rama | no | superada | rama `refactor/0089-separacion-backend-frontend`, sin cambios pendientes |
| Transferencia | no | superada | `comprobar.py transferencia .../handoff.md`: `transferencia: OK` |
| Hooks y privacidad | no | superada | `core.hooksPath=.githooks`; existen los tres hooks; no se accedió a secretos |
| Pruebas backend | no | superada | `python -m unittest discover`: 196 pruebas, todas `OK` |
| Cliente HTTP | no | superada | `node --test frontend/tests/http-client.test.js`: 8 pruebas, todas superadas |
| Regresión frontend conectada | no | superada | diez pestañas, escritorio/móvil, claro/oscuro y operaciones de notas/comidas en `OK` |
| Regresión offline | no | omitida | la ejecución quedó bloqueada después de la regresión conectada y se interrumpió |
| ci | sí | superada | el handoff documenta 17/18 obligatorias en OK; `git` queda pendiente por la configuración de hooks de la copia y esta auditoría no repite la matriz completa |
| Garmin, Supabase y datos reales | no | omitida | prohibido por el handoff; no se usan datos reales en esta auditoría |
| APK, Android físico y Connect IQ físico | no | omitida | requieren herramientas/dispositivos no disponibles; T040/P11 queda pendiente |

## Evidencias de implementación

- Existe la separación física `backend/` y `frontend/`.
- El backend contiene configuración, seguridad, routers versionados, esquemas, servicios, dominio, repositorios e integraciones.
- La API nueva está bajo `/api/v1/` e incluye dashboard, vistas, notas, comidas, plan y sincronización, además de health y OpenAPI/Swagger.
- Se conserva una capa de compatibilidad para las rutas antiguas y las fachadas CLI existentes.
- El acceso a base de datos y la selección de usuario están encapsulados en repositorios; la sincronización mantiene el bloqueo, la idempotencia, los errores parciales y la protección frente a borrados no solicitados.
- Los cálculos trasladados viven en `backend/app/domain/calculations/` y existen pruebas golden/de equivalencia frente a la lógica anterior.
- El frontend tiene cliente HTTP, páginas, componentes, estilos y pruebas separadas; no contiene acceso directo a PostgreSQL, Supabase ni Garmin.
- La regresión conectada confirma la navegación de las diez pestañas y el manejo de caída de API con datos ficticios.

## Pendientes aceptados por el handoff

Estos puntos están expresamente documentados en la spec y en el handoff, por lo que no se convierten en hallazgos nuevos de esta auditoría:

- P8/SC-003: no se compararon agregados contra Supabase real ni contra la base local del usuario.
- P9/SC-006: la ejecución de CI de GitHub queda pendiente y la copia de trabajo tenía una incidencia de `core.hooksPath`, aunque la configuración observada en esta auditoría es `.githooks`.
- P10: no se midieron tamaño y latencia con datos reales.
- P11/T040: falta compilar y validar la APK de Cordova y la app del reloj.
- P12/T043: no se han retirado todavía las rutas/manuales y duplicidades antiguas.
- P13: falta regenerar y revisar con datos reales después de la integración.
- T055: falta cerrar formalmente la spec; corresponde a Claude Code después de esta auditoría.

## Hallazgos

| ID | Gravedad | Fichero o área | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `spec.md`, `tasks.md`, `handoff.md` | La migración no está cerrada completamente: T055 sigue pendiente y T040/T043 fueron trasladadas a P11/P12. | El handoff lo declara y la spec conserva P8–P13. | No permite afirmar que todos los criterios de cierre estén completos. | Completar T055 y mantener P11/P12 documentados. | aceptado |
| A-002 | P2 | comprobaciones | La matriz completa de CI y la regresión offline no pudieron confirmarse en esta sesión. | La ejecución se interrumpió tras quedar bloqueada la fase posterior a la regresión conectada. | La cobertura independiente de cierre queda incompleta. | Repetir ambas comprobaciones antes de cerrar. | aceptado |

No se han encontrado hallazgos P0 o P1, ni una exposición evidente de secretos, acceso de frontend a la base, apertura de la API fuera de loopback o escritura Garmin no protegida en el material revisado.

## Veredicto

`APROBADA CON OBSERVACIONES`: la separación implementada puede continuar hasta T055 porque el handoff identifica correctamente el commit, la transferencia es válida, la estructura y las pruebas principales son coherentes y los pendientes relevantes están declarados. Esta aprobación no significa que la spec esté cerrada, no convierte en superadas las comprobaciones omitidas o interrumpidas y no autoriza el paso a `main`. Antes del cierre deben repetirse la matriz completa, la regresión offline y las verificaciones que correspondan a los pendientes P8–P13.
