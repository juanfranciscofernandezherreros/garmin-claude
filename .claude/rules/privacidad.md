# Privacidad y datos personales

Este proyecto maneja datos de salud, peso y entrenamiento. Aplica en todo momento.

- **Nunca** incluyas datos personales concretos (peso, salud, resultados con nombre) en peticiones a servicios externos, mensajes de commit, README, specs, backlog o changelog.
- Nunca subas a git: `data/`, `.garmin_tokens`, `dashboard.html`, `sync.log`, `sync_output.log` ni ningún fichero con credenciales. El `.gitignore` ya lo excluye; no lo quites.
- No pidas, leas ni guardes la contraseña de Garmin. El inicio de sesión lo hace `garmin_login.py` en la terminal del usuario.
- El repositorio es **privado** (`juanfranciscofernandezherreros/garmin-claude`). No lo cambies a público.
- Cuando describas un problema con datos, habla de la lógica y de los números agregados, no de valores concretos de una persona.
- Los datos de Garmin y el plan viven en la base que elige `.env` (spec 0088): Supabase o el PostgreSQL 19 local (`127.0.0.1:5432`, base `garmin`), siempre esquema `garmin` (specs 0040 y 0041). La cadena va en `GARMIN_DB_URL` (o `SUPABASE_DB_URL`) y nunca se muestra; sin TLS solo para `localhost`, `127.0.0.1` y `::1`. La base local solo escucha en loopback: no la abras a la red. En Supabase: RLS activado, sin políticas y sin permisos para la clave pública. No crees políticas ni expongas el esquema en la API sin preguntar. Cada fila es de un usuario (`user_id`, spec 0057): toda lectura o escritura nueva filtra por `usuario_actual()`. Las credenciales de Garmin (`.garmin_tokens`) no se suben a ningún sitio.
- `.env.example` **está en git**: solo valores de ejemplo. Las cadenas reales (Supabase o local) van únicamente en `.env`.
- **Notas (spec 0042):** `notas_local.py` solo escucha en `127.0.0.1` y solo sirve el dashboard, `api/datos` (spec 0049), las notas, `api/comidas` (spec 0064: la agenda de comidas, con las mismas defensas), `api/sincronizar` (spec 0058: lanza siempre `garmin_sync.py` y `garmin_details.py`, sin argumentos de la petición y sin `--borrar-eliminadas`; solo devuelve recuentos) y la documentación de la API (`api/docs`, `api/openapi.json` y los dos ficheros de Swagger UI, spec 0050), con rutas fijas. No lo abras a la red, no le hagas servir otros ficheros ni registres el texto de las notas o de las comidas.
