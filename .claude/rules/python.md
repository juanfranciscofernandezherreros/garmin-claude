---
paths:
  - "assign_novablast.py"
  - "backfill_stats.py"
  - "build_dashboard.py"
  - "coach.py"
  - "comprobar.py"
  - "garmin_details.py"
  - "garmin_login.py"
  - "garmin_sync.py"
  - "serve.py"
  - "scripts/**/*.py"
---

<!-- Ficheros por nombre para no coger los de .venv (spec 0011). Un .py nuevo en la raíz se añade aquí. -->

# Reglas para Python

- Ejecuta siempre con el Python del entorno virtual: `.venv\Scripts\python.exe`. Nunca el Python global.
- Lee y escribe JSON con `encoding="utf-8"` y `ensure_ascii=False` (el proyecto guarda texto en español).
- No ejecutes nada que escriba en Garmin Connect (`scripts/entrenamientos/*.py --ejecutar`, `assign_novablast.py`, cualquier llamada de creación o borrado) sin confirmación explícita del usuario. Modifican su cuenta y pueden duplicar entrenamientos.
- Un script nuevo que escriba en Garmin va en `scripts/entrenamientos/`, con la protección `--ejecutar` y la ruta `ROOT = Path(__file__).resolve().parents[2]` (ver su README).
- Entre llamadas a la API de Garmin en bucle, mantén la pausa existente (`time.sleep`). No la quites para ir más rápido.
- Los errores de descarga se registran con `logging` y no paran el proceso completo, como hacen hoy `garmin_sync.py` y `garmin_details.py`.
- No borres ficheros de `data/`. Se regeneran desde Garmin.
