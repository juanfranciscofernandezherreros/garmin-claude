---
paths:
  - "backfill_stats.py"
  - "build_dashboard.py"
  - "datos_bd.py"
  - "datos_dashboard.py"
  - "dashboard_al_dia.py"
  - "coach.py"
  - "comprobar.py"
  - "garmin_details.py"
  - "garmin_login.py"
  - "garmin_sync.py"
  - "plan_bd.py"
  - "notas_local.py"
  - "serve.py"
  - "scripts/**/*.py"
  - "docs/*.py"
  - "specs/*/pruebas_*.py"
  - "backend/app/__init__.py"
  - "backend/app/api/__init__.py"
  - "backend/app/api/errors.py"
  - "backend/app/api/security.py"
  - "backend/app/config/__init__.py"
  - "backend/app/config/logging.py"
  - "backend/app/config/settings.py"
  - "backend/app/domain/__init__.py"
  - "backend/app/domain/entities.py"
  - "backend/app/domain/ports.py"
  - "backend/app/integrations/__init__.py"
  - "backend/app/repositories/__init__.py"
  - "backend/app/repositories/connection.py"
  - "backend/app/repositories/user_context.py"
  - "backend/app/schemas/__init__.py"
  - "backend/app/schemas/common.py"
  - "backend/app/schemas/errors.py"
  - "backend/app/services/__init__.py"
  - "backend/tests/__init__.py"
  - "backend/tests/unit/__init__.py"
  - "backend/tests/unit/test_architecture.py"
  - "backend/tests/unit/test_config.py"
  - "backend/tests/unit/test_errors.py"
---

<!-- Ficheros por nombre para no coger los de .venv (spec 0011). Un .py nuevo en la raíz se añade aquí. -->

# Reglas para Python

- Ejecuta siempre con el Python del entorno virtual: `.venv\Scripts\python.exe`. Nunca el Python global.
- Lee y escribe JSON con `encoding="utf-8"` y `ensure_ascii=False` (el proyecto guarda texto en español).
- No ejecutes nada que escriba en Garmin Connect (`scripts/entrenamientos/*.py --ejecutar`, `scripts/material/*.py --ejecutar`, cualquier llamada de creación o borrado) sin confirmación explícita del usuario. Modifican su cuenta y pueden duplicar entrenamientos.
- Un script nuevo que escriba en Garmin va en `scripts/entrenamientos/` (o en `scripts/material/` si es de zapatillas u otro material, con la misma protección `--ejecutar`) y usa su módulo común `garmin_comun.py`: `proteger(__doc__, __file__)` antes de `conectar()`, y `subir()` para crear, programar y enviar (ver su README). No copies el login ni la protección.
- Entre llamadas a la API de Garmin en bucle, mantén la pausa existente (`time.sleep`). No la quites para ir más rápido.
- Los errores de descarga se registran con `logging` y no paran el proceso completo, como hacen hoy `garmin_sync.py` y `garmin_details.py`.
- `data/` ya no se usa (spec 0041), pero no borres sus ficheros sin que el usuario lo confirme. No escribas datos de Garmin en ficheros.
- **Datos en Supabase (spec 0041):** `datos_bd.py` es la única puerta a las tablas de Garmin del esquema `garmin`. Usa `pg8000` (Python puro; no `psycopg[binary]`: el Control de aplicaciones de Windows bloquea su DLL). Toda escritura es *upsert*: repetir la sincronización no duplica. No hay copia local.
- No escribas la contraseña de `.env` en código, logs, commits ni mensajes.
- **Plan en Supabase (spec 0040):** `plan_bd.py` es el único que lee y escribe `garmin.plan`. Sus errores no muestran la cadena de conexión: no añadas `str(e)` de la conexión a un mensaje.
