# Modelo de datos

La fuente persistente única es PostgreSQL local, en loopback, con esquema garmin. Los nombres de tabla y columnas existentes se conservan salvo cambios explícitos de organización; no se recrean ni borran tablas durante el traslado. Todas las lecturas/escrituras de entidades de usuario filtran por ContextoUsuario.user_id.

## Configuración de conexión local

| Entidad/campo | Descripción y restricción |
|---|---|
| LocalDatabase.url | GARMIN_DB_URL, secreto local; formato PostgreSQL; obligatorio para operaciones de base. |
| LocalDatabase.host | Debe ser localhost, 127.0.0.1 o ::1. Hosts remotos se rechazan antes de conectar. |
| LocalDatabase.database | Base local configurada (en el entorno de referencia, garmin). |
| LocalDatabase.schema | garmin. |
| ContextoUsuario.username | GARMIN_USUARIO opcional; si no está, se usa el único usuario. Con varios usuarios, se requiere nombre. |
| ContextoUsuario.user_id | Se resuelve en servidor; nunca se acepta del cliente. Toda consulta de datos de usuario filtra por este ID. |

No hay campo de conexión remota, destino alternativo ni fallback.

## Entidades persistidas

### Usuario y roles de aplicación

Tablas: garmin.users, garmin.roles, garmin.users_roles.

- User.id: clave.
- User.username: obligatorio, único, no vacío.
- Role.id y Role.name: nombre único de la forma ROLE_*.
- UserRole.user_id y UserRole.role_id: claves foráneas compuestas.

Los roles se mantienen como datos de aplicación. La conexión local no depende de roles PostgreSQL provistos por un servicio externo.

### Datos importados de Garmin

Tablas: garmin.actividades, garmin.diario, garmin.metricas, garmin.cargas.

- Activity.user_id, id, inicio, tipo, nombre, distancia_m, duracion_s, fc_media, calorias, datos, detalle y actualizado.
- DailyData.user_id, fecha, tipo, datos y actualizado; clave por usuario, fecha y tipo.
- Metric.user_id, nombre, datos y actualizado; clave por usuario y nombre.
- SyncLoad.user_id, id, fecha, filas y segundos.
- Los payloads JSON de Garmin no se convierten en contratos editables desde frontend; el backend adapta los campos usados por las vistas.

### Plan de entrenamiento

Tablas: garmin.plan y garmin.plan_historial.

- PlanEntry.user_id, seccion, clave, datos y actualizado; único por usuario, sección y clave.
- PlanHistory.user_id, id, seccion, clave, datos, actualizado, operacion y cambiado.
- Las escrituras validan el plan completo antes de guardar y registran el valor previo en historial.
- Conflictos de versión se informan sin escritura parcial.

### Notas

Tabla: garmin.notas.

| Campo canónico | Restricción |
|---|---|
| Nota.id | Identificador generado por la base. |
| Nota.user_id | Obligatorio; resuelto en servidor y aplicado a todas las operaciones. |
| Nota.fecha | Fecha ISO válida; no se prohíbe una fecha futura en el flujo actual. |
| Nota.texto | Texto obligatorio después de quitar espacios; longitud de 1 a 2000 caracteres. |
| Nota.creada | Marca de creación generada por la base. |
| Nota.modificada | Marca de modificación actualizada al editar. |

Operaciones: listar ordenado por fecha descendente e ID; crear; cambiar texto; borrar. Recurso inexistente devuelve error de no encontrado. El texto nunca va a logs.

### Comidas

Tabla: garmin.comidas.

| Campo canónico | Restricción |
|---|---|
| Comida.id | Identificador generado por la base. |
| Comida.user_id | Obligatorio; resuelto en servidor. |
| Comida.fecha | Fecha ISO válida; al crear no puede estar en el futuro. |
| Comida.momento | Entero de 1 a 6, según los momentos del día existentes. |
| Comida.texto | Texto obligatorio después de quitar espacios; longitud de 1 a 2000 caracteres. |
| Comida.creada y Comida.modificada | Marcas gestionadas por la base. |

Operaciones CRUD con el repositorio de backend. El texto nunca va a logs.

### Peso y báscula

Tablas: garmin.pesos y garmin.bascula.

- Weight.user_id, fecha, origen, kg y actualizado. origen pertenece a garmin o manual; kg respeta el rango del esquema y fecha no puede ser futura al apuntar peso manual.
- ScaleMeasurement.user_id y fecha identifican la medición. La fecha es local y única por usuario.
- Campos de báscula: ScaleMeasurement.peso, ScaleMeasurement.puntuacion, ScaleMeasurement.grasa, ScaleMeasurement.grasa_perder, ScaleMeasurement.agua, ScaleMeasurement.visceral, ScaleMeasurement.osea, ScaleMeasurement.musculo, ScaleMeasurement.proteina, ScaleMeasurement.basal y ScaleMeasurement.edad; cada valor puede quedar ausente si no se midió.
- Límites actuales de garmin.bascula: peso 30–250; puntuacion 0–100; grasa 2–70; grasa_perder -50–100; agua 20–80; visceral 1–60; osea 0.5–10; musculo 10–150; proteina 5–40; basal 500–5000; edad 10–120.
- El peso de báscula puede generar también el registro manual de peso según la regla existente.
- Las operaciones soportadas actualmente por CLI (listar, apuntar, corregir y quitar) se exponen por API con las mismas validaciones y aislamiento de usuario.

### Snapshots de aplicaciones

Entidades derivadas, no persistencia canónica:

- OfflineSnapshot.version y generated_at identifican la versión y fecha de generación.
- WatchSnapshot.version y generated_at identifican el recorte compatible con Connect IQ.
- Se generan a partir de servicios backend y de PostgreSQL local. No incluyen credenciales.
- Cordova, Android y Connect IQ leen snapshots sin conectarse a PostgreSQL y no alteran sus datos.

## Relaciones y límites

- Cada fila personal se asocia a un User por user_id.
- Todos los repositorios reciben el contexto del usuario; la API nunca acepta user_id arbitrario.
- El frontend recibe DTOs con campos de presentación; no recibe conexiones, SQL, tokens ni payloads que no use.
- El historial del plan no se sustituye por la instantánea offline.
- Los cambios de esquema van en migraciones locales ordenadas en backend/db/migrations; la estructura garmin se conserva.
