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

Spec 0100: **antes de arrancar el código nuevo** aplica la migración (tras una copia verificada). Añade
`plan_sesiones.cancelada_en` y las tablas `plan_garmin_*`; sin ella el dashboard no puede leer los datos.

```powershell
psql -h 127.0.0.1 -U postgres -d garmin -v ON_ERROR_STOP=1 -f backend/db/migrations/0100_plan_garmin.sql
```

Spec 0100 (FR-008): borra definitivamente las sesiones que quedaron marcadas como canceladas (tras una copia verificada).

```powershell
psql -h 127.0.0.1 -U postgres -d garmin -v ON_ERROR_STOP=1 -f backend/db/migrations/0100_plan_garmin_borrar_canceladas.sql
```

Los cambios que `schema.sql` no puede hacer solo van en `migrations/`, en orden de número. `0057_usuarios.sql` es solo
para una base anterior a la spec 0057 (su cabecera dice cómo aplicarla). `0057_deshacer.sql` quita los usuarios y
**borra tablas**: no forma parte de ninguna actualización.

## Copia de seguridad y restauración (spec 0096, P6)

La copia lleva datos de salud: se guarda **fuera** de la carpeta del proyecto (la orden lo exige), nunca en git y nunca
en un servicio externo. Hacerla, probarla y guardarla es decisión tuya: el programa no copia nada solo.

```powershell
.\.venv\Scripts\python.exe backend\app\cli\copia.py crear D:\copias
.\.venv\Scripts\python.exe backend\app\cli\copia.py verificar D:\copias\garmin-AAAAMMDD-HHMMSS.dump
```

**Antes de una migración**: crea y verifica una copia. Para ensayar la restauración sin tocar la base activa, crea una
base vacía y restaura ahí (la orden se niega a restaurar sobre la activa o sobre una base con datos):

```powershell
psql -h 127.0.0.1 -U postgres -c "CREATE DATABASE garmin_prueba"
.\.venv\Scripts\python.exe backend\app\cli\copia.py restaurar D:\copias\garmin-AAAAMMDD-HHMMSS.dump garmin_prueba
```

**Si la API o la base no responden**: comprueba que el servicio de PostgreSQL está en marcha, reinicia `Abrir dashboard.bat`
y mira `/api/v1/health`. Si la base está dañada: restaura la última copia verificada en una base nueva, apunta
`GARMIN_DB_URL` a ella y vuelve a sincronizar (`Actualizar dashboard.bat`); un fallo de la lista de actividades se
ve como error, no como éxito (P11). Después de restaurar, comprueba que hay usuarios y que el dashboard abre.

**Migraciones** (diseño, aún sin registro en la base): `schema.sql` es idempotente; las de `migrations/` van en orden
de número, cada una en una transacción (`-v ON_ERROR_STOP=1`), solo tras una copia verificada, y `0057_deshacer.sql`
nunca forma parte de una actualización. Pendiente de tu aprobación: una tabla `garmin.migraciones` con el número
aplicado y una comprobación previa que se niegue a arrancar con un esquema más nuevo que el código.
