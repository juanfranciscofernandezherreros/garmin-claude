---
paths:
  - "**/*.py"
---

# Reglas para Python

- Ejecuta siempre con el Python del entorno virtual: `.venv\Scripts\python.exe`. Nunca el Python global.
- Lee y escribe JSON con `encoding="utf-8"` y `ensure_ascii=False` (el proyecto guarda texto en español).
- No ejecutes nada que escriba en Garmin Connect (`create_*.py`, `assign_novablast.py`, cualquier llamada de creación o borrado) sin confirmación explícita del usuario. Modifican su cuenta y pueden duplicar entrenamientos.
- Entre llamadas a la API de Garmin en bucle, mantén la pausa existente (`time.sleep`). No la quites para ir más rápido.
- Los errores de descarga se registran con `logging` y no paran el proceso completo, como hacen hoy `garmin_sync.py` y `garmin_details.py`.
- No borres ficheros de `data/`. Se regeneran desde Garmin.
