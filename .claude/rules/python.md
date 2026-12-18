---
paths:
  - "*.py"
  - "backend/**/*.py"
  - "frontend/**/*.py"
  - "scripts/**/*.py"
  - "docs/*.py"
  - "infra/*.py"
  - "specs/*/pruebas_*.py"
  - "specs/*/evidencias/*.py"
---

<!-- Por carpetas (spec 0091). Ninguno de estos patrones coge los de .venv (spec 0011); un .py fuera de ellas se añade aquí. -->

# Reglas para Python

- Todo el Python de producto va en `backend/` (spec 0091); fuera quedan las herramientas (`comprobar.py`, `docs/`, pruebas y `scripts/`).

- Ejecuta siempre con el Python del entorno virtual: `.venv\Scripts\python.exe`. Nunca el Python global.
- Lee y escribe JSON con `encoding="utf-8"` y `ensure_ascii=False` (el proyecto guarda texto en español).
- No ejecutes nada que escriba en Garmin Connect (`scripts/entrenamientos/*.py --ejecutar`, `scripts/material/*.py --ejecutar`, cualquier llamada de creación o borrado) sin confirmación explícita del usuario. Modifican su cuenta y pueden duplicar entrenamientos.
- Un script nuevo que escriba en Garmin va en `scripts/entrenamientos/` (o en `scripts/material/` si es de zapatillas u otro material, con la misma protección `--ejecutar`) y usa su módulo común `garmin_comun.py`: `proteger(__doc__, __file__)` antes de `conectar()`, y `subir()` para crear, programar y enviar (ver su README). No copies el login ni la protección.
- Entre llamadas a la API de Garmin en bucle, mantén la pausa existente (`time.sleep`). No la quites para ir más rápido.
- Los errores de descarga se registran con `logging` y no paran el proceso completo, como hace `backend/app/services/sync_service.py` (lo que ejecutan `backend/app/cli/garmin_sync.py` y `garmin_details.py`).
- `data/` ya no se usa (spec 0041), pero no borres sus ficheros sin que el usuario lo confirme. No escribas datos de Garmin en ficheros.
- **Datos en la base local (specs 0041 y 0091):** `backend/app/repositories/garmin_data.py` (spec 0089; la orden es `backend/app/cli/datos.py`) es la única puerta a las tablas de Garmin del esquema `garmin`. Usa `pg8000` (Python puro; no `psycopg[binary]`: el Control de aplicaciones de Windows bloquea su DLL). Toda escritura es *upsert*: repetir la sincronización no duplica. No hay copia local.
- No escribas la contraseña de `.env` en código, logs, commits ni mensajes.
- **Plan en la base local (specs 0040 y 0091):** `backend/app/repositories/training_plan.py` (spec 0089; la orden es `backend/app/cli/plan.py`) es el único que lee y escribe `garmin.plan`. Sus errores no muestran la cadena de conexión: no añadas `str(e)` de la conexión a un mensaje.
