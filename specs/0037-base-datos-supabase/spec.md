# 0037 — Base de datos en Supabase (SDD)

- **Estado:** descartada
- **Motivo del descarte:** el alcance de esta spec ya no aplica; la selección de Supabase y PostgreSQL local queda resuelta por la spec 0088.
- **Fecha:** 2026-11-28
- **Tipo:** funcionalidad
- **Afecta a:** esquema nuevo `garmin` en el proyecto Supabase existente; `cargar_bd.py`; `.env.example`; `.gitignore` (sin cambios si `.env` ya está); `ARQUITECTURA.md`, README
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La spec 0031 deja los datos de Garmin en una PostgreSQL local (Docker), accesible solo desde este equipo. El usuario quiere también una base de datos en Supabase, en la nube, para poder consultar esos datos desde fuera del equipo sin depender de Docker.

## Objetivo

Tener, en el proyecto Supabase que ya existe en la cuenta del usuario, un esquema `garmin` con las mismas tablas que la base local (`actividades`, `diario`, `pesos`, `metricas`, `cargas`), y que `cargar_bd.py` pueda cargar en ella con el mismo comportamiento idempotente (repetir la carga no duplica filas).

## Alcance

**Incluye:**
- Proyecto de destino: el proyecto Supabase existente de la cuenta (`juanfranciscofernandezherreros's Project`, región `eu-central-2`). No se crea un proyecto nuevo.
- Esquema `garmin` dentro de ese proyecto (no se toca el esquema `public` ni otros datos que ya existan).
- Mismas tablas y claves que `db/esquema.sql` (0031), con sus tipos adaptados a Supabase/PostgreSQL 17.
- Seguridad: **Row Level Security activado** en todas las tablas y **sin políticas públicas**: el acceso anónimo y el de la clave pública no leen ni escriben. La carga usa una credencial de servicio guardada en `.env`.
- `cargar_bd.py` escribe también en Supabase cuando hay credenciales configuradas en `.env`. Si no las hay, o la conexión falla, la carga local sigue igual y el fallo se registra en `sync.log` (sin parar el dashboard).
- Consulta de verificación: recuentos por tabla en local y en Supabase, iguales tras una carga.

**No incluye:**
- Que el dashboard lea de Supabase (sigue generándose desde `data/`, como en 0031).
- Acceso desde la app nativa ni la APK.
- Políticas de acceso por usuario, panel de administración o copias de seguridad propias (las de Supabase quedan como están en la cuenta).
- Sustituir la base local Docker: la local se conserva.
- Subir a Supabase `plan.json` ni `data/` en bruto (solo lo que ya va a las tablas de 0031).

## Criterios de aceptación

- [ ] CA1 — El esquema `garmin` existe en el proyecto Supabase con las cinco tablas, y RLS está activado en todas ellas.
- [ ] CA2 — Con la clave pública (anon) no se puede leer ni escribir ninguna tabla de `garmin` (comprobación con la API REST).
- [ ] CA3 — Tras `cargar_bd.py`, los recuentos de Supabase son iguales a los de la base local, tabla a tabla.
- [ ] CA4 — Dos cargas seguidas dejan los mismos recuentos en Supabase (idempotente).
- [ ] CA5 — Sin credenciales de Supabase en `.env`, `cargar_bd.py` funciona como antes (solo local) y lo indica en el log.
- [ ] CA6 — Con Supabase caído o credenciales erróneas, la carga local termina bien y el fallo queda registrado; el dashboard se genera igual.
- [ ] CA7 — Ni `.env` ni ningún fichero subido contiene la contraseña ni la clave de servicio; `git status` no las muestra.
- [ ] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Esquema:** `db/esquema_supabase.sql` con `CREATE SCHEMA IF NOT EXISTS garmin` y las tablas de `db/esquema.sql` dentro de ese esquema; cada tabla con `ALTER TABLE … ENABLE ROW LEVEL SECURITY`. Se aplica con el MCP de Supabase (`apply_migration`) la primera vez y después desde `cargar_bd.py`, igual que el esquema local.
- **Conexión:** cadena de conexión de Postgres en `.env` (`SUPABASE_DB_URL`), usuario de la base de datos, no la clave pública ni la de servicio para SQL.
- **Carga:** `cargar_bd.py` pasa a tener dos destinos (local y Supabase) con las mismas funciones `cargar_*`, parametrizadas por conexión. Mismo upsert (`ON CONFLICT DO UPDATE`).
- **Alternativa descartada:** proyecto Supabase nuevo (coste y límite de proyectos de la cuenta; el esquema `garmin` basta).
- **Alternativa descartada:** sustituir Docker por Supabase (rompe la spec 0031 y su funcionamiento sin conexión).

## Riesgos y datos sensibles

- **Son datos de salud.** Subirlos a Supabase los guarda en un servicio de terceros (región `eu-central-2`). Mitigaciones: RLS sin políticas públicas, sin datos personales en la spec, el repositorio sigue siendo privado y `.env` sin subir. **Confirmar antes de implementar** que el usuario acepta almacenarlos en la nube.
- La credencial de base de datos da acceso total al esquema: vive solo en `.env`.
- Una carga que falle a medias en Supabase no debe dejar tablas incoherentes: cada tabla se carga en una transacción.
- Dependencia de red en la carga: si no hay red, se usa solo la local (CA6).

## Verificación

- CA1–CA2: consulta de RLS con `list_tables` / `get_advisors` y petición REST con la clave anon (debe devolver vacío o error).
- CA3–CA4: recuentos con `psql` local y consulta al proyecto, dos cargas seguidas.
- CA5–CA6: ejecutar `cargar_bd.py` sin `SUPABASE_DB_URL` y con una URL errónea.
- CA7: `git status` y búsqueda de la clave en los ficheros a subir.
- CA-cierre: revisión del backlog al cerrar.

## Preguntas abiertas

1. ¿Se acepta guardar los datos de salud en el Supabase de la cuenta? (Bloquea la aprobación.)
2. ¿El proyecto existente se usa para otra cosa? Solo se añade el esquema `garmin`; no se toca nada más.

## Registro de cambios de la spec

- 2026-11-28 — creada en borrador.
- 2026-12-07 — descartada por el propietario; sustituida funcionalmente por la spec 0088.
