# Informe de auditoría 0099

- **Spec**: 0099-plan-multisesion
- **Commit auditado**: 16dcc5dc4939026dc75f22a3314244bb98384387
- **Commit anterior**: ninguno
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: crítico
- **Justificación del riesgo**: persistencia de sesiones y escrituras externas que pueden duplicarse.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: pendiente por instrucción expresa del propietario
- **Fecha**: 2026-12-13

## Qué revisa el auditor

Revisión estática de la rama `feature/0099-plan-multisesion` desde la base del traspaso `5a2a3cb`. Se contrastaron el traspaso, las aprobaciones, los requisitos, el plan, las tareas, el modelo y el contrato de vistas con la migración, la reserva, el adaptador de Garmin, la recuperación, el cumplimiento y la presentación. Los escenarios siguientes se deducen del código. No se reprodujeron en ejecución.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | omitida | El propietario pidió solo lectura. Queda pendiente. |
| transferencia y auditoría automáticas | sí | omitida | Sin ejecutar validadores por petición expresa. |
| SC-001 a SC-008 | sí | omitida | Sin migración, pruebas, navegador ni acceso a servicios en esta auditoría. La demostración previa con respuestas simuladas no valida el flujo completo. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| H01 | P1 | backend/app/integrations/garmin_entrenamientos.py:81-87,107-123 y backend/app/services/publicacion_entrenamiento.py:141-166 | Un error al interpretar la respuesta se considera rechazo seguro. | Si la subida devuelve nulo, acceder a `workoutId` lanza TypeError. También un error de decodificación JSON es ValueError. Ambos pasan por `_rechazo` aunque la escritura se haya realizado. | La creación queda fallida y admite otra clave. En programación se habilita un reintento que puede duplicar la cita. FR-006/007 y SC-003. | Separar los errores locales previos al envío. Tras enviar, exigir evidencia de rechazo y conservar la incertidumbre ante respuestas ilegibles. | abierto |
| H02 | P1 | backend/app/services/publicacion_entrenamiento.py:47-52,91-114 y backend/app/repositories/entrenamientos_pdf.py:188-198,214-236 | El cierre de una operación abandonada puede sobrescribir un intento nuevo. | Dos peticiones leen la misma fila caducada en fase creada. A la cierra, vuelve a reservar y pasa a programando. B cierra con su lectura antigua porque solo se exige en_progreso. La devuelve a creada y puede reservar otra vez mientras A espera respuesta. | Dos programaciones del mismo identificador. El cierre tampoco comprueba si la actualización tuvo efecto. FR-005/007 y SC-003. | Condicionar el cierre a la versión leída, fase y caducidad en la misma transacción. Si pierde la carrera, releer y detener el reintento. Vincular las transiciones al intento que las inició. | abierto |
| H03 | P1 | backend/app/domain/calculations/publicacion.py:8-14, backend/app/services/publicacion_entrenamiento.py:68-86,116-123 y backend/db/migrations/0099_plan_sesiones.sql:22-23 | Una reserva interrumpida antes de subir puede quedar bloqueada tras recargar. | Al caducar en reservada, la lectura calcula fallido y omite la operación de pendientes. La fila sigue en_progreso en las dos tablas. Otra clave para el mismo origen choca con los índices únicos y se informa de que ya se envió. | El usuario que perdió la clave anterior no puede repetir esa sesión importada aunque conste que nunca salió. FR-006. | Al recibir una nueva confirmación explícita, resolver atómicamente la reserva caducada del mismo usuario y origen solo si sigue en reservada. Mantener las consultas sin escrituras. | abierto |
| H04 | P2 | backend/app/repositories/training_plan.py:45-53, backend/app/services/proyeccion_vistas.py:36,149-150 y frontend/src/features/entrenamientos/RevisionSesion.tsx:52-53 | PLAN presenta una programación incierta como ausente. | La lectura descarta la fase devuelta por situacion. PLAN usa siempre «sin programar» y el aviso previo a otra creación excluye todo creado_sin_programar, incluida la fase programando. | Tras una desconexión, Entrenamientos puede advertir incertidumbre mientras PLAN afirma que falta programar. FR-007/012. | Propagar la incertidumbre a las vistas y al aviso de confirmación, diferenciándola del rechazo confirmado. | abierto |
| H05 | P2 | backend/app/domain/calculations/plan_semana.py:59-70 | Una sesión con varias actividades compatibles recibe cumplimiento individual. | Con una carrera prevista y dos realizadas se asigna hecho con actividadId nulo. La rama sin_asignar solo se aplica cuando hay varias sesiones. | Se afirma una correspondencia individual ambigua en la ficha. FR-011. | Separar el total diario de la atribución individual. Exigir una única candidata en ambos sentidos para marcar la ficha como hecha. | abierto |

## Discrepancia documental

FR-001 exige identidad independiente de la fecha. El contrato de vistas prescribe identidad por fecha para la base y `backend/app/services/proyeccion_vistas.py:140-141` construye `base-<fecha>`. Si se sustituye la previsión de ese día, el enlace identifica otra sesión. Aclarar si la identidad corresponde al día o a la sesión y alinear requisito y contrato antes de cerrar SC-001.

## Encargo posterior del propietario para Claude Code

**Prioridad máxima junto a H01–H03. Impedir que se publique o programe dos veces la misma sesión.** El propietario pidió esta ampliación después de la auditoría. La detección entre importaciones independientes figuraba como pendiente P2 en la spec. Registrar el cambio de alcance y actualizar FR-005, SC-003, el modelo, el contrato y las tareas antes de implementarlo. El identificador de origen y la clave de operación actuales dejan pasar dos copias con UUID distintos. Mantener ambas protecciones.

### Qué se considera igual

Interpretación propuesta para concretar la petición. Comparar por usuario, fecha local elegida, deporte y contenido deportivo definitivo. El nombre es descriptivo. Cambiar solo el nombre, el PDF, la fila de origen o la clave no habilita otra subida. Conservar el nombre original confirmado. Dos sesiones con el mismo título el mismo día se permiten si sus pasos difieren. El mismo entrenamiento en otra fecha se permite con otra sesión de origen.

- En el servidor, partir de `EntrenamientoPdf` validado tras la edición. Comparar en orden cada tipo de paso, condición de fin, valor en unidades canónicas, límites del ritmo, grupos, número de repeticiones y pasos internos. Distinguir tiempo, distancia y botón de vuelta. Normalizar números equivalentes y campos opcionales ausentes o nulos. Evitar redondeos que confundan objetivos distintos.
- Para una misma clave mantener el contrato de revisión completa, incluido el nombre. Si cambia la revisión, devolver conflicto. Si coincide, recuperar el resultado o indicar que sigue en curso, sin escribir otra vez en Garmin.
- La previsión base puede describir el mismo trabajo en texto libre. No inferir igualdad por título, kilómetros o deporte. Cuando exista una equivalencia estructurada demostrable, proponer vincular la publicación a la previsión para que cuente una sola vez, conservando el plan original. Esta vinculación requiere resolver expresamente la regla aditiva de FR-004. Un histórico sin pasos tampoco permite deducir igualdad. Mostrar esta limitación sin reconstruir datos.

### Orden de implementación y recuperación

1. En `backend/app/repositories/entrenamientos_pdf.py` y la migración, proteger la reserva duradera con una restricción única parcial por usuario, fecha y huella del contenido deportivo normalizado, incluido el deporte. Calcularla en el servidor. Mantenerla mientras el estado sea distinto de fallido. No exponer la huella ni registrar pasos o datos personales. Aplicar también en `schema.sql`.
2. Reservar las dos filas en la misma transacción antes de cualquier envío. Una consulta previa por sí sola permite carreras. Ante conflicto, revertir toda reserva parcial, identificar la causa dentro del usuario actual y devolver la entrada existente o un conflicto específico. No revelar claves ajenas. Solo el ganador puede subir. No ofrecer una opción para forzar el duplicado.
3. En `backend/app/services/publicacion_entrenamiento.py`, bloquear otra creación si ya está programada, en curso, creada sin programar o con resultado desconocido. Si consta rechazo de programación, permitir únicamente programar el identificador existente. Con fase programando incierta, impedir también ese reintento. Solo liberar la reserva ante fallo seguro de creación o abandono previo al envío resuelto según H03. Aplicar H02 también al cierre y a la escritura del resultado de cada intento.
4. En `RevisionSesion.tsx` y `Pendientes.tsx`, mostrar el motivo y la acción disponible. Por ejemplo, «Ya tienes esta sesión en esa fecha. Ver en PLAN» o «Hay un envío sin confirmar. Revisa Garmin Connect antes de continuar». Si dos pestañas confirman a la vez, la segunda debe recuperar el estado del servidor. Actualizar vistas y pendientes sin repetir la petición de escritura.
5. Migrar las filas con contenido recuperable usando la misma normalización. Detectar colisiones existentes antes de crear el índice. Conservar todas las filas e identificadores, bloquear nuevas copias del grupo y documentar los conflictos que requieran conciliación. No borrar, fusionar ni reenviar históricos automáticamente. La protección debe sobrevivir a la limpieza de 0098 y al reinicio.

### Casos de aceptación para la fase de verificación autorizada

Usar PostgreSQL aislado, datos sintéticos y un cliente simulado que cuente subidas y programaciones. Comprobar filas duraderas y temporales, respuestas de ambas peticiones y fichas visibles. No basta con ocultar una tarjeta en React.

| Caso | Resultado exigido |
|---|---|
| Doble clic, dos pestañas o dos importaciones con claves y orígenes diferentes, mismo contenido y día | Una subida, una programación en el caso exitoso y una sola sesión publicada. Ninguna reserva huérfana. |
| Cambiar solo nombre, formato numérico o procedencia y repetir tras reinicio y limpieza | Cero envíos adicionales. Acceso a la misma entrada. |
| Mismo nombre, fecha y deporte, pero 6 frente a 8 repeticiones, otro ritmo o distinto orden | Ambas sesiones se pueden publicar y abrir por separado. |
| Mismos pasos en otra fecha o con otro usuario y origen independiente | Se admiten por separado. Ningún dato de otro usuario aparece en la respuesta. |
| Dos borradores distintos editados hasta quedar iguales, o iguales editados hasta diferir | Decide la revisión final. Bloquear solo el primer par por contenido. |
| Respuesta ilegible tras creación o programación, seguida de otra importación idéntica | Cero escrituras adicionales. PLAN y Entrenamientos muestran la incertidumbre correspondiente. |
| Rechazo seguro de programación y dos reintentos concurrentes | Una única programación adicional con el mismo identificador y ninguna subida nueva. |
| Interrupción en reservada antes de enviar y pérdida de la clave | Tras caducar, una nueva confirmación explícita puede continuar una sola vez. Una lectura nunca envía. |
| Una sesión y dos actividades compatibles, o dos sesiones y una actividad compatible | Sin atribución individual ambigua. Actividades accesibles y kilómetros contados una vez. |

## Veredicto

`BLOQUEADA`. Corregir primero H01–H03 y cubrir la respuesta malformada tras una escritura, dos recuperaciones simultáneas y el reinicio antes de subir. Resolver H04–H05 y la discrepancia documental. Quedan pendientes las verificaciones autorizadas en una fase posterior y la reauditoría del nuevo commit. Este informe no habilita la integración.
