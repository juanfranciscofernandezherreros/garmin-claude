# Scripts de material (zapatillas)

Scripts que **escriben en Garmin Connect** para gestionar el material (spec 0021). Como los de [`scripts/entrenamientos/`](../entrenamientos/README.md), salen sin tocar Garmin salvo que se lancen con `--ejecutar`.

| Script | Qué hace |
|---|---|
| [assign_novablast.py](assign_novablast.py) | Crea las ASICS Novablast 4 (límite 800 km) si no existen, las asigna a todas las carreras a pie desde el 20/05/2026 que aún no las tienen y las pone como predeterminadas para correr. Se puede repetir: no duplica la zapatilla ni las asignaciones. |

```powershell
.\.venv\Scripts\python.exe scripts\material\assign_novablast.py              # solo muestra qué hace
.\.venv\Scripts\python.exe scripts\material\assign_novablast.py --ejecutar   # escribe en Garmin
```

- Usa la sesión de `.garmin_tokens` de la raíz (la crea `backend/app/cli/garmin_login.py`).
- Con Claude: no se ejecuta con `--ejecutar` sin la confirmación explícita del usuario (regla `python.md`).
