# Privacidad y datos personales

Este proyecto maneja datos de salud, peso y entrenamiento. Aplica en todo momento.

- **Nunca** incluyas datos personales concretos (peso, salud, resultados con nombre) en peticiones a servicios externos, mensajes de commit, README, specs, backlog o changelog.
- Nunca subas a git: `data/`, `.garmin_tokens`, `dashboard.html`, `sync.log`, `sync_output.log` ni ningún fichero con credenciales. El `.gitignore` ya lo excluye; no lo quites.
- No pidas, leas ni guardes la contraseña de Garmin. El inicio de sesión lo hace `backend/app/cli/garmin_login.py` en la terminal del usuario.
- El repositorio es **privado** (`juanfranciscofernandezherreros/garmin-claude`). No lo cambies a público.
- Cuando describas un problema con datos, habla de la lógica y de los números agregados, no de valores concretos de una persona.
- Los datos de Garmin y el plan viven **solo** en el PostgreSQL local (`127.0.0.1:5432`, base `garmin`, esquema `garmin`; specs 0040, 0041 y 0091). La cadena va en `GARMIN_DB_URL` y nunca se muestra; solo se admite `localhost`, `127.0.0.1` o `::1`, y no hay base remota ni de reserva. La base solo escucha en loopback: no la abras a la red. Cada fila es de un usuario (`user_id`, spec 0057): toda lectura o escritura nueva filtra por `usuario_actual()`. Las credenciales de Garmin (`.garmin_tokens`) no se suben a ningún sitio.
- `.env.example` **está en git**: solo valores de ejemplo. Las cadenas reales van únicamente en `.env`.
- **API local (spec 0089):** `backend/` solo escucha en `127.0.0.1:5182`. Toda ruta `/api/v1/` exige host loopback, la cabecera `X-Notas: 1` (salvo la documentación) y, si llega, un `Origin` permitido (solo el frontend de 5180). El usuario sale de la configuración, nunca de la petición. Ni registros ni errores llevan payloads, textos de notas o comidas, tokens ni la cadena de conexión. `frontend/` no accede a la base ni a Garmin (`comprobar.py topologia`). No abras la API a la red ni amplíes los orígenes sin preguntar.
- **Notas y sincronizar (specs 0042, 0058, 0064 y 0091):** las notas y las comidas solo pasan por `/api/v1/` con esas defensas. `POST /api/v1/sync` lanza siempre `garmin_sync.py` y `garmin_details.py`, sin argumentos de la petición y sin `--borrar-eliminadas`, y solo devuelve recuentos. La documentación (`/api/v1/docs` y `openapi.json`) usa los dos ficheros locales de Swagger UI. `frontend/serve.py` solo sirve la carpeta que se le da, en `127.0.0.1`. No registres el texto de las notas ni de las comidas.
