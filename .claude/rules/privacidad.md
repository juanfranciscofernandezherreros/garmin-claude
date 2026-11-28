# Privacidad y datos personales

Este proyecto maneja datos de salud, peso y entrenamiento. Aplica en todo momento.

- **Nunca** incluyas datos personales concretos (peso, salud, resultados con nombre) en peticiones a servicios externos, mensajes de commit, README, specs, backlog o changelog.
- Nunca subas a git: `data/`, `.garmin_tokens`, `dashboard.html`, `sync.log`, `sync_output.log` ni ningún fichero con credenciales. El `.gitignore` ya lo excluye; no lo quites.
- No pidas, leas ni guardes la contraseña de Garmin. El inicio de sesión lo hace `garmin_login.py` en la terminal del usuario.
- El repositorio es **privado** (`juanfranciscofernandezherreros/garmin-claude`). No lo cambies a público.
- Cuando describas un problema con datos, habla de la lógica y de los números agregados, no de valores concretos de una persona.
- El plan y una copia de los datos de Garmin están en Supabase, esquema `garmin` (spec 0040): RLS activado, sin políticas y sin permisos para la clave pública. No crees políticas ni expongas el esquema en la API sin preguntar.
- `.env.example` **está en git**: solo valores de ejemplo. La cadena real de Supabase va únicamente en `.env`.
