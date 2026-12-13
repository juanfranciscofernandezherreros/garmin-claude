# Contrato de PLAN

GET /api/v1/vistas mantiene agenda y hechas. Añade views.planPestana.diasPorFecha, mapa de fecha ISO local a un día con sesiones, pendientes y actividadesIds. Incluir la unión de fechas del plan base, publicaciones visibles y actividades. Extender mesDesde y mesHasta para navegar hasta ellas. Mantener vacías las listas sin elementos.

Cada sesión expone id opaco, origen (base o publicación), título, deporte, fecha, estado visible, pasos ordenados, detalleDisponible, cumplimiento y actividadId opcional. Para la base usar identidad estable por fecha con prefijo propio. Para publicaciones usar id persistente. Conservar grupos y objetivos estructurados. Sin detalle mostrar «Detalle original no disponible». No incluir claves internas, tokens o identificadores remotos. actividadesIds referencia hechas de la misma fecha. Orden por hora conocida y luego creación e id.

POST /api/v1/entrenamientos-pdf/publicaciones y POST /api/v1/entrenamientos-pdf/publicaciones/{idempotencyKey}/programar conservan confirmación, autorización y campos existentes. Añadir idSesionPlan opcional, puedeReprogramar y aviso de incertidumbre. Misma clave con otra revisión devuelve conflicto sin sobrescritura. Una respuesta incierta nunca se presenta como éxito. Recuperar el estado pendiente tras recargar en Entrenamientos mediante lectura local por usuario. El reintento se inicia allí.

Tras cada resultado invalidar la consulta de vistas y renovar su ETag. Si falla el refresco, ofrecer recargar datos sin repetir publicación. Mantener ?sesion=fecha para el día y añadir un parámetro de selección individual. Una ficha inexistente vuelve al día sin elegir otro elemento.

## Cambios tras la auditoría

- `estado` de una sesión de PLAN: `prevista`, `programada`, `creada_sin_programar`, `programacion_incierta` o `resultado_desconocido`; las tres últimas van en `pendientes`. Las publicadas de Agenda añaden `incierta`.
- El resultado de publicar añade `duplicada`: con `true` no se ha enviado nada, `estado` e `idSesionPlan` son los de la sesión existente (puede ser `en_progreso`) y no se devuelve su clave ni su huella.
- El resultado de publicar y cada pendiente añaden `incierta` (no se sabe si se creó o si quedó programada). Con dos publicaciones iguales, `puedeReprogramar` es `false`.
- Cumplimiento individual `hecho` solo con una sesión y una actividad compatibles; en otro caso `sin_asignar`.
