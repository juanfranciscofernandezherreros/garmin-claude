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

Los cambios que `schema.sql` no puede hacer solo van en `migrations/`, en orden de número. `0057_usuarios.sql` es solo
para una base anterior a la spec 0057 (su cabecera dice cómo aplicarla). `0057_deshacer.sql` quita los usuarios y
**borra tablas**: no forma parte de ninguna actualización.
