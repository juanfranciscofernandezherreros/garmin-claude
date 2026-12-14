# Base de datos local

Todo se guarda en el PostgreSQL de este ordenador (base `garmin`, esquema `garmin`). Solo se admite un host de
loopback (spec 0091). No abras el servidor a la red.

## Instalación nueva

```powershell
psql -h 127.0.0.1 -U postgres -c "CREATE DATABASE garmin"
psql -h 127.0.0.1 -U postgres -d garmin -v ON_ERROR_STOP=1 -f backend/db/schema.sql
psql -h 127.0.0.1 -U postgres -d garmin -c "INSERT INTO garmin.users (username) VALUES ('tu-usuario')"
psql -h 127.0.0.1 -U postgres -d garmin -c "INSERT INTO garmin.users_roles SELECT u.id, r.id FROM garmin.users u CROSS JOIN garmin.roles r WHERE u.username = 'tu-usuario'"
```

Después, `GARMIN_DB_URL` en `.env` (ver `.env.example`).

## Actualizar una base con datos

`schema.sql` es idempotente: se puede volver a aplicar y no borra ni recrea tablas.

```powershell
psql -h 127.0.0.1 -U postgres -d garmin -v ON_ERROR_STOP=1 -f backend/db/schema.sql
```

Spec 0096 (P37): `schema.sql` añade `actividades.detalle_compacto`, su función y su disparador, y rellena las filas
anteriores (puede tardar unos segundos con muchas actividades; no cambia `actualizado`). Hazlo tras una copia verificada. Hasta
entonces el código lee como antes.

Spec 0099: **antes de arrancar el código nuevo** aplica la migración (tras una copia verificada). Crea
`garmin.plan_sesiones` y recoge las publicaciones no fallidas con fecha; sin la tabla el dashboard no puede leer los datos.

```powershell
psql -h 127.0.0.1 -U postgres -d garmin -v ON_ERROR_STOP=1 -f backend/db/migrations/0099_plan_sesiones.sql
```

Spec 0100: PLAN solo tiene el botón «Sincronizar». En una base que ya tenía la comparación anterior, borra sus tablas
(tras una copia verificada):

```powershell
psql -h 127.0.0.1 -U postgres -d garmin -v ON_ERROR_STOP=1 -f backend/db/migrations/0100_un_solo_boton.sql
```
