# 0031 — Base de datos PostgreSQL en Docker, arrancada al actualizar (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** ficheros nuevos `docker-compose.yml`, `.env.example`, `db/esquema.sql`, `cargar_bd.py`; `Actualizar dashboard.bat`, `run_sync.bat`, `.gitignore`, skill `actualizar-dashboard`, reglas `python.md` y `lanzadores.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los datos de Garmin solo existen como cientos de ficheros JSON sueltos en `data/` (un fichero por día y tipo). No se pueden consultar ni cruzar con SQL, y no hay un almacén ordenado del histórico.

## Objetivo

Tener una base de datos PostgreSQL propia del proyecto, en un contenedor Docker, que se levanta sola al actualizar el dashboard y se rellena con todo lo descargado de Garmin, sin duplicados y sin que el dashboard deje de funcionar si Docker no está disponible.

## Alcance

**Incluye:**
- **Contenedor:** `docker-compose.yml` con un servicio `bd` (imagen oficial `postgres:17-alpine`), nombre de proyecto `garmin-claude`, volumen con nombre `garmin_pgdata` para que los datos sobrevivan a reinicios, puerto publicado **solo en `127.0.0.1:5432`** y `healthcheck` con `pg_isready`.
- **Credenciales:** en `.env` (no se sube a git; se añade a `.gitignore`). Se sube `.env.example` con nombres de variable y valores de ejemplo: `POSTGRES_DB=garmin`, `POSTGRES_USER=garmin`, `POSTGRES_PASSWORD=cambia-esto`, `POSTGRES_PORT=5432`. La primera vez, si no existe `.env`, el lanzador lo crea a partir de `.env.example` con una contraseña aleatoria.
- **Esquema** (`db/esquema.sql`, idempotente con `CREATE TABLE IF NOT EXISTS`):
  - `actividades`: `id` (clave), `inicio`, `tipo`, `nombre`, `distancia_m`, `duracion_s`, `fc_media`, `calorias`, `datos` (JSON completo) y `detalle` (vueltas, zonas, series, clima).
  - `diario`: una fila por fecha y tipo (`stats`, `sleep`, `hrv`, `heart_rate`, `stress`, `body_battery`, `spo2`, `respiration`, `steps`, `training_readiness`), con el JSON del día. Clave (`fecha`, `tipo`).
  - `pesos`: `fecha`, `kg` y `origen` (`garmin` o `manual`), uniendo la báscula de Garmin y `data/weight/manual.json`.
  - `metricas`: una fila por nombre (`lactato`, `vo2max`, `predicciones`, `perfil`, `dispositivos`) con su JSON y la fecha de carga.
  - `cargas`: registro de cada carga (fecha, filas por tabla, duración).
- **Carga:** `cargar_bd.py` lee `data/` y hace *upsert* (`INSERT … ON CONFLICT DO UPDATE`): repetirlo no duplica nada. Aplica el esquema antes de cargar. Conexión con `pg8000` (se instala en `.venv`) y datos de `.env`.
- **Arranque con todo:** `Actualizar dashboard.bat` y `run_sync.bat` empiezan con `docker compose up -d --wait` y, tras sincronizar y bajar detalles, ejecutan `cargar_bd.py`. Si Docker no está instalado o no está arrancado, avisan (en el `.bat` del usuario, con un mensaje claro; en `run_sync.bat`, en el log) y siguen: el dashboard se genera igual desde `data/`.
- **Documentación y reglas:** skill `actualizar-dashboard` con el paso nuevo y cómo consultar la base de datos (`docker compose exec bd psql -U garmin garmin`); `cargar_bd.py` en la regla `python.md`; ARQUITECTURA, README e ingeniería inversa al día.

**No incluye:**
- Que el dashboard lea de PostgreSQL: sigue generándose desde los JSON de `data/` (backlog B1).
- Guardar `plan.json` en la base de datos (backlog B2).
- Exponer la base de datos fuera del equipo, copias de seguridad automáticas o un panel de administración.

## Criterios de aceptación

- [x] CA1 — `docker compose up -d --wait` levanta el contenedor sano, escuchando solo en `127.0.0.1:5432`.
- [x] CA2 — Tras `cargar_bd.py`, las tablas tienen tantas filas como ficheros hay en `data/`: actividades = actividades descargadas, `diario` = ficheros diarios, `pesos` = pesajes de Garmin + manuales.
- [x] CA3 — Ejecutar `cargar_bd.py` dos veces seguidas deja el mismo número de filas.
- [x] CA4 — Doble clic en `Actualizar dashboard.bat`: levanta la base de datos, sincroniza, carga y genera el dashboard; la salida dice cuántas filas se han cargado.
- [x] CA5 — Con Docker parado, `Actualizar dashboard.bat` avisa de que la base de datos no está disponible y aun así genera el dashboard.
- [x] CA6 — `.env` no aparece en `git status` (ignorado) y ningún fichero subido contiene la contraseña real.
- [x] CA7 — Los datos siguen ahí después de `docker compose down` y `up` (volumen con nombre).
- [x] CA8 — `comprobar.py reglas`, `specs` y `docs` dan OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `docker-compose.yml` en la raíz; `db/esquema.sql` también se monta en `/docker-entrypoint-initdb.d/` para el primer arranque, y `cargar_bd.py` lo vuelve a aplicar (idempotente) en cada carga.
- `cargar_bd.py`: funciones `conectar()`, `aplicar_esquema()`, `cargar_actividades()`, `cargar_diario()`, `cargar_pesos()`, `cargar_metricas()`; inserciones por lotes (`executemany`); `logging` a `sync.log` como el resto; código de salida 0 aunque falle un fichero suelto (se registra y sigue), 2 si no hay conexión.
- Lanzadores: un paso «[0/4] Base de datos» con `docker compose up -d --wait`; si falla, se marca `BD=0` y se salta la carga.
- Alternativa descartada: SQLite (no necesita Docker), porque pides PostgreSQL con Docker.

## Riesgos y datos sensibles

- Son **datos de salud**: la base de datos solo escucha en `127.0.0.1`, la contraseña vive en `.env` (ignorado por git) y el volumen queda fuera del repositorio.
- Docker Desktop tiene que estar arrancado; si no, el flujo sigue sin base de datos (CA5).
- Una dependencia nueva (`pg8000`) en `.venv`.
- Sin datos personales en la spec.

## Verificación

- CA1: `docker compose ps` y `docker port`.
- CA2–CA3: recuentos con `psql` frente a recuentos de ficheros, dos cargas seguidas.
- CA4–CA5: ejecutar `Actualizar dashboard.bat` con Docker arrancado y con el contenedor parado (simulado).
- CA6: `git status`, `git check-ignore .env` y búsqueda de la contraseña en los ficheros a subir.
- CA7: `down`/`up` y recuentos.
- CA8: `comprobar.py`.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — aprobada por el usuario; en curso.
- 2026-11-25 — `psycopg` sustituido por `pg8000`: el Control de aplicaciones de Windows bloquea la DLL de `psycopg[binary]`. Mismo comportamiento, sin DLL.
- 2026-11-25 — los `.bat` se guardan con CRLF: con LF y acentos, `cmd` partía los comandos.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
