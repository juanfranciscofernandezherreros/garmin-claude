# Transferencia de la spec 0099 a Claude Code

- **Spec**: 0099-plan-multisesion
- **Rama**: feature/0099-plan-multisesion
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: tareas preparadas
- **Fase completada**: especificación, plan, tareas y revisión documental de cobertura de FR-001 a FR-013.
- **Siguiente tarea autorizada**: comenzar por T001 y continuar en orden con la implementación de la 0099 sin volver a pedir las aprobaciones.
- **Commit base**: 5a2a3cbd09d915ce325ba32bbfae172222d97319
- **Aprobaciones**: el propietario aprobó la spec, el plan técnico y las 20 tareas T001–T020 el 2026-12-13.
- **Comprobaciones**: solo lectura documental. Sin pruebas, CI ni validadores. Verificación pendiente.
- **Bloqueos**: ninguno para iniciar el desarrollo.
- **Fecha**: 2026-12-13

## Instrucción expresa del propietario para todo el proyecto

Solo desarrollo. Hasta que el propietario lo pida expresamente, no crear ni ejecutar tests, pruebas focalizadas o generales, comprobaciones manuales, validadores, comandos de comprobar.py (incluidos transferencia y auditoria), lint, comprobación de tipos, builds de verificación, navegador ni CI. Esta orden prevalece sobre las rutinas de verificación de Spec Kit y del repositorio. No ejecutar los escenarios de quickstart.md. No desactivar los hooks de Git.

No presentar trabajo sin verificar como probado. Registrar por separado lo implementado y lo pendiente de verificación. Continuar con la siguiente tarea de desarrollo sin detenerse a pedir permiso para probar. No regenerar ingeniería inversa salvo orden expresa, tampoco al cerrar la spec. Sin Garmin real, sincronización, cambios en datos reales, push, PR ni merge.

## Orden de trabajo

Leer spec.md, plan.md, tasks.md, data-model.md y contracts/vistas.md. Al empezar, pasar la spec a en curso. Usar la rama actual y commits locales por cambio coherente.

1. **T001–T004.** Preparar el esquema y la migración de garmin.plan_sesiones. Mantener el plan base y separar la duración de los registros del ciclo de limpieza del PDF. No ejecutar la migración contra la base real. Para históricos incompletos, indicar que falta el detalle sin reconstruirlo del borrador.
2. **T005–T008.** Guardar la revisión definitiva y reservar la publicación en una única transacción antes de cualquier envío. Usar esa versión para crear y programar. Sin reserva confirmada no debe haber envío. Propagar los datos a la instantánea e incluir la nueva tabla en la huella de caché.
3. **T009–T015.** Combinar por fecha el plan base, las sesiones adicionales y las actividades realizadas en GET /api/v1/vistas. Conservar todas las entradas y abrir cada ficha por identidad. Actualizar PLAN, Hoy, Agenda, cumplimiento y la consulta del frontend. Si no se sabe qué actividad corresponde a cada sesión, dejar el cumplimiento individual sin asignar.
4. **T016–T018.** Recuperar la operación por usuario y clave. Si solo falló la programación y se conoce el identificador, reutilizarlo. Si el resultado es incierto, avisar sin reenviar. Refrescar la vista tras ambas operaciones sin repetir la publicación.
5. **T019–T020.** Documentar cambios y límites con la evidencia disponible. Separar cierre documental e integración. No declarar superados los escenarios pendientes.

Quedan fuera la importación de cambios hechos directamente en Garmin Connect y la deduplicación entre importaciones independientes de un PDF.
