---
paths:
  - "run_sync.bat"
  - "Actualizar dashboard.bat"
---

<!-- Ficheros por nombre para no coger activate.bat ni deactivate.bat de .venv (spec 0011). Un .bat nuevo se añade aquí. -->

# Reglas para los lanzadores (.bat)

- Usa rutas relativas al propio fichero con `cd /d "%~dp0"`. Nunca rutas absolutas del equipo.
- Usa `.venv\Scripts\python.exe` para ejecutar los scripts.
- `run_sync.bat` **no tiene pausas, ventanas ni comandos interactivos** (`pause`, `start`, `timeout`). Puede que algún día se programe, y entonces no debe quedarse esperando.
- La salida de consola de `run_sync.bat` va a `sync_output.log`, no a `sync.log`. `sync.log` lo escriben los scripts con `logging`; si los dos escriben en el mismo fichero se produce un `PermissionError`.
- `Actualizar dashboard.bat` es el que usa el usuario con doble clic: sí puede mostrar mensajes, abrir el navegador y pausarse si hay error.
- Si cambias el orden o los pasos de un `.bat`, revisa también el skill `actualizar-dashboard` y la sección 9 de `ARQUITECTURA.md`.
- **Saltos de línea CRLF.** Los `.bat` llevan texto con acentos: guárdalos con CRLF o `cmd` los lee mal (comandos partidos como «"genera" no se reconoce»).
- **Base de datos (spec 0031):** los dos lanzadores empiezan con `cargar_bd.py --preparar` y `docker compose up -d --wait`, y cargan con `cargar_bd.py` tras los detalles. Si Docker no está, avisan y siguen: nunca paran el dashboard por la base de datos.
