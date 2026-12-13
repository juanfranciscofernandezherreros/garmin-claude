# Modelo de datos

## SesionPlan

Nueva tabla garmin.plan_sesiones. Un registro por reserva aceptada. Los campos siguientes son internos salvo lo indicado en el contrato.

| Campo | Regla |
|---|---|
| id | UUID estable, único por usuario |
| user_id | Referencia al usuario actual, aislamiento en cada lectura y escritura |
| clave | UUID de publicación, único por usuario, sin borrado en cascada desde 0098 |
| origen_id | UUID de sesión importada. Una reserva no fallida por usuario y origen |
| fecha | Fecha local confirmada, sin conversión UTC |
| contenido | JSONB con nombre, deporte y pasos validados de la versión final. Nulo solo en históricos incompletos |
| estado | Los cinco valores de FR-006 |
| fase | reservada, creando, creada, programando o resuelta. Distingue interrupción de rechazo confirmado |
| garmin_id | Texto interno, obligatorio tras creación confirmada y para programar |
| creado_en | Instante de ordenación estable, desempate por id |
| actualizado | Instante de cada modificación, usado por la huella |

Índice por usuario, fecha e id. Insertar en la misma transacción que publicaciones_pdf. Sin FK a filas temporales. Las transiciones actualizan ambas representaciones mientras exista la temporal. El registro duradero es la referencia para recuperar operaciones y alimentar PLAN. No alargar la retención del contenido fallido más allá de la limpieza de intentos de 0098. Preservar sesiones creadas y operaciones sin resolver.

## Transiciones

- Reservar como en_progreso. Al confirmar creación guardar garmin_id antes de programar. Éxito final a programado. Rechazo seguro de creación a fallido. Incertidumbre de creación a resultado_desconocido.
- Fallo de programación con creación confirmada a creado_sin_programar. Si la programación pudo completarse, conservar fase programando y avisar de incertidumbre. No ofrecer reintento hasta confirmar que falta programar. Reservar un reintento permitido con actualización condicional y usar el mismo garmin_id.
- Ante fallo de persistencia tras una llamada, conservar la última fase confirmada. No asumir que una operación abandonada no tuvo efecto. No hacer reenvíos al leer.
- Migrar programados con identidad y fecha por usuario y clave, de forma repetible. Conservar fecha e identificador, sin inventar el contenido. Identificar detalles ausentes en la vista. No modificar el plan base ni los datos históricos de origen.

## Reversión

La migración solo añade `garmin.plan_sesiones` y copia filas: no cambia `garmin.plan` ni `garmin.publicaciones_pdf`. Para revertir se detienen las publicaciones nuevas y se vuelve al código anterior, que ignora la tabla. La tabla y sus filas **se conservan** (no se hace `DROP`): son la única copia de las versiones confirmadas. Al volver al código de la 0099 se puede repetir la migración: recoge las publicaciones programadas mientras tanto sin duplicar. Antes de aplicarla, copia verificada (`backend/db/README.md`).

