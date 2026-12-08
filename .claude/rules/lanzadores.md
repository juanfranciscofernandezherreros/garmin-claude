---
paths:
  - "run_sync.bat"
  - "Actualizar dashboard.bat"
  - "Abrir dashboard.bat"
  - "apk/compilar.ps1"
  - "android/compilar.ps1"
  - "connectiq/compilar.ps1"
---

<!-- Ficheros por nombre para no coger activate.bat ni deactivate.bat de .venv (spec 0011). Un .bat nuevo se añade aquí. -->

# Reglas para los lanzadores (.bat)

- Usa rutas relativas al propio fichero con `cd /d "%~dp0"`. Nunca rutas absolutas del equipo.
- Usa `.venv\Scripts\python.exe` para ejecutar los scripts.
- `run_sync.bat` **no tiene pausas, ventanas ni comandos interactivos** (`pause`, `start`, `timeout`). Puede que algún día se programe, y entonces no debe quedarse esperando.
- La salida de consola de `run_sync.bat` va a `sync_output.log`, no a `sync.log`. `sync.log` lo escriben los scripts con `logging`; si los dos escriben en el mismo fichero se produce un `PermissionError`.
- `Actualizar dashboard.bat` es el que usa el usuario con doble clic: sí puede mostrar mensajes, abrir el navegador y pausarse si hay error.
- Si cambias el orden o los pasos de un `.bat`, revisa también el skill `dashboard-al-dia` y la sección 9 de `ARQUITECTURA.md`.
- **Saltos de línea CRLF.** Los `.bat` llevan texto con acentos: guárdalos con CRLF o `cmd` los lee mal (comandos partidos como «"genera" no se reconoce»).
- **APK (spec 0032):** los dos lanzadores terminan con `powershell -NoProfile -ExecutionPolicy Bypass -File "apk\compilar.ps1"`. Sale con 3 si faltan herramientas y con 1 si falla la compilación: el lanzador avisa y sigue, nunca para el dashboard por la APK.
- **App nativa (spec 0033):** paso [5/5] con `android/compilar.ps1`, mismos códigos de salida y el mismo criterio: nunca para el lanzador.
- **App del reloj (spec 0059):** `connectiq/compilar.ps1` se ejecuta a mano, nunca desde los lanzadores. Mismos códigos de salida (3 falta SDK, Java, clave o datos; 1 error al compilar). Busca el SDK en `current-sdk.cfg` y la clave en `%USERPROFILE%\.connectiq\`; no pide contraseñas ni usa la red.
- **Base local (spec 0091):** los lanzadores necesitan el PostgreSQL local encendido. Si la sincronización o la generación fallan, `Actualizar dashboard.bat` se para con el mensaje y el dashboard anterior se conserva.
- **Dashboard (specs 0042 y 0091):** `Abrir dashboard.bat` arranca `backend/app/cli/servidor_local.py` (API en 5182 y página en 5180) y abre el navegador; `Actualizar dashboard.bat` termina llamándolo. La ventana tiene que seguir abierta.
