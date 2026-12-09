---
paths:
  - "run_sync.bat"
  - "Actualizar dashboard.bat"
  - "Abrir dashboard.bat"
---

<!-- Ficheros por nombre para no coger activate.bat ni deactivate.bat de .venv (spec 0011). Un .bat nuevo se añade aquí. -->

# Reglas para los lanzadores (.bat)

- Usa rutas relativas al propio fichero con `cd /d "%~dp0"`. Nunca rutas absolutas del equipo.
- Usa `.venv\Scripts\python.exe` para ejecutar los scripts.
- `run_sync.bat` **no tiene pausas, ventanas ni comandos interactivos** (`pause`, `start`, `timeout`). Puede que algún día se programe, y entonces no debe quedarse esperando.
- La salida de consola de `run_sync.bat` va a `sync_output.log`, no a `sync.log`. `sync.log` lo escriben los scripts con `logging`; si los dos escriben en el mismo fichero se produce un `PermissionError`.
- `Actualizar dashboard.bat` es el que usa el usuario con doble clic: sí puede mostrar mensajes y pausarse si hay error.
- Si cambias el orden o los pasos de un `.bat`, revisa también la sección 9 de `ARQUITECTURA.md`.
- **Saltos de línea CRLF.** Los `.bat` llevan texto con acentos: guárdalos con CRLF o `cmd` los lee mal (comandos partidos como «"genera" no se reconoce»).
- **Solo sincronizar (spec 0095):** `Actualizar dashboard.bat` y `run_sync.bat` ejecutan únicamente `garmin_sync.py` y `garmin_details.py` (nunca `--borrar-eliminadas`). No generan, compilan, empaquetan ni instalan nada: no hay HTML, APK, app nativa ni app del reloj. `frontend/tests/test_lanzadores_bat.py` lo comprueba con órdenes de mentira.
- **Base local (spec 0091):** los lanzadores necesitan el PostgreSQL local encendido. Si la sincronización falla, `Actualizar dashboard.bat` se para con el mensaje y lo guardado se conserva.
- **Dashboard (specs 0042, 0091 y 0095):** `Abrir dashboard.bat` arranca `backend/app/cli/servidor_local.py` (API en 5182 y web de React en 5180) y abre el navegador. Es un proceso aparte de la sincronización. La ventana tiene que seguir abierta.
