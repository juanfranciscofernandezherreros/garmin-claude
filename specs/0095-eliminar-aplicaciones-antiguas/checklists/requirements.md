# Lista de comprobación de calidad de requisitos: Retirada definitiva de aplicaciones antiguas

**Objetivo**: revisar integridad, trazabilidad y claridad de la especificación antes de planificar
**Creada**: 2026-12-09
**Cambio**: [spec.md](../spec.md)

## Calidad del contenido

- [x] El objetivo expresa el resultado del producto solicitado por el propietario.
- [x] Las historias distinguen el frontend conectado, la sincronización Garmin y la limpieza transversal.
- [x] Se identifican los componentes que deben conservarse junto con los que se retiran.
- [x] Se han documentado limitaciones de privacidad y no se accede a datos personales.

## Completitud de requisitos

- [x] No quedan marcadores `[NEEDS CLARIFICATION]`.
- [x] Los requisitos identifican explícitamente Cordova, Kotlin/Compose, Connect IQ y distribución offline.
- [x] Se preservan Garmin Connect, la API conectada, los cálculos y funcionalidades React.
- [x] Se distinguen artefactos de distribución de fixtures y proyecciones usadas por la API.
- [x] La modificación constitucional necesaria queda identificada y versionada como propuesta mayor.
- [x] Se define que las especificaciones históricas no se borran ni reescriben.
- [x] Criterios de éxito comprobables y estados límite incluidos.
- [x] Aprobación del propietario de esta especificación (registrada en `spec.md`, 2026-12-09).

## Alcance y dependencias

- [x] Se excluyen Capacitor, Tailscale, cambios de esquema, algoritmos y escrituras Garmin.
- [x] Se explicita que no se modifica código durante análisis/planificación.
- [x] La implementación queda condicionada a la aprobación del plan.
- [x] El plan y T001 exigen una matriz archivo por archivo antes de borrar; su ejecución queda pendiente de implementación.

## Notas

- Borrador basado en `main` 4fda04c. No se ha eliminado ni editado código de producto.
- Esta checklist evalúa la calidad de los requisitos, no significa que la limpieza esté implementada.
- No generar plan ni tareas hasta que el propietario apruebe `spec.md`.
