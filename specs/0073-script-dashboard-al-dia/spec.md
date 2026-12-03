# 0073 — Script `dashboard_al_dia.py` con los pasos del skill (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-12-03
- **Tipo:** funcionalidad
- **Afecta a:** `dashboard_al_dia.py` (nuevo), skill `dashboard-al-dia`, `.claude/rules/python.md`, `ARQUITECTURA.md`, README
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El skill `dashboard-al-dia` son cuatro pasos que Claude ejecuta a mano: traer el código, sincronizar Garmin, generar y comprobar, y abrir el dashboard. El usuario quiere poder lanzarlos con un solo comando, igual cada vez y sin depender de Claude.

## Objetivo

Un comando, `.\.venv\Scripts\python.exe dashboard_al_dia.py`, deja el dashboard al día y abierto. Al terminar dice en pocas líneas qué ha pasado, y para con un mensaje claro si algo falla.

## Alcance

**Incluye:**
- `dashboard_al_dia.py` en la raíz, con los pasos del skill en el mismo orden:
  1. **Código:** `git status -sb` y `git pull --ff-only`. Si falla o hay ficheros cambiados que lo impiden, enseña el error y los ficheros y **sigue con el código que hay**, avisando de que no es el último. Nunca `stash`, `reset` ni `checkout`.
  2. **Sincronizar:** `garmin_sync.py` y después `garmin_details.py`, sin argumentos (nunca `--borrar-eliminadas`). Si faltan o caducan los tokens, dice que se ejecute `garmin_login.py` y sigue con lo guardado. Al final enseña las líneas de `ERROR` de la cola de `sync.log`.
  3. **Generar y comprobar:** `build_dashboard.py`. Busca en la salida `dashboard.html generado`, `dashboard: OK` y `navegador: OK`, y también `ERROR` o el aviso del entrenador. Si falla, para con código 1.
  4. **Abrir:** si nada escucha en `127.0.0.1:5182`, lanza `Abrir dashboard.bat`. Si ya escuchaba y el paso 1 trajo cambios en el código del dashboard (`notas_local.py`, `datos_dashboard.py`, `build_dashboard.py`, `coach.py` o `ui/`), reinicia `notas_local.py` y comprueba que responde.
- Opciones: `--solo-regenerar` (salta el paso 2, como pide el skill cuando solo se quiere ver o regenerar), `--sin-pull` (salta el paso 1) y `--no-abrir` (salta el paso 4).
- Resumen final: si se ha traído código, el resumen de la sincronización (la línea `Sync OK …` y lo que avise de actividades que ya no están en Garmin), el resultado de cada comprobación y la dirección del dashboard. Sale con 0 si todo está en OK y con 1 si algo ha fallado.
- El skill `dashboard-al-dia` pasa a llamar al script y a explicar su salida.

**No incluye:**
- Compilar la APK, la app nativa ni la del reloj (el skill no lo hace; `Actualizar dashboard.bat` sigue igual).
- Borrar actividades en Supabase, escribir en Garmin o tocar `data/` y `.garmin_tokens`.
- Programarlo: se sigue ejecutando a mano.

## Criterios de aceptación

- [x] CA1 — Con el repositorio limpio y conexión, el script trae el código, sincroniza, genera y deja el dashboard en `127.0.0.1:5182`, y el resumen final lo dice. Sale con 0.
- [x] CA2 — `--solo-regenerar` no ejecuta `garmin_sync.py` ni `garmin_details.py`.
- [x] CA3 — Si `git pull --ff-only` falla, el script lo enseña, no ejecuta `stash`, `reset` ni `checkout` y sigue avisando de que el código no es el último.
- [x] CA4 — Si `build_dashboard.py` falla o alguna comprobación no está en OK, el script lo enseña y sale con 1.
- [x] CA5 — Nunca pasa `--borrar-eliminadas` y no imprime datos de salud ni de peso, ni el contenido de `.env`.
- [x] CA6 — Funciona lanzado desde cualquier carpeta, no solo desde la principal (trabaja en la carpeta del propio script).
- [x] CA7 — `dashboard_al_dia.py` está en `paths:` de `python.md`, en `ARQUITECTURA.md`, en el README y en el skill; `comprobar.py reglas`, `specs` y `docs` en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». (Fijo en todas las specs.)

## Diseño

- Un solo fichero, solo con la biblioteca estándar (`subprocess`, `socket`, `argparse`, `pathlib`). Ejecuta los demás scripts con el mismo intérprete (`sys.executable`), con `cwd` en la carpeta del script y `PYTHONIOENCODING=utf-8`.
- La salida de cada paso se enseña en directo y se guarda en memoria para el resumen. No escribe ningún log propio, para no chocar con `sync.log`.
- Para saber si el pull trajo código: `git rev-parse HEAD` antes y después, y `git diff --name-only antes..después`.
- Reinicio: busca el proceso de `notas_local.py` con `wmic`/PowerShell (`Get-CimInstance Win32_Process`), lo cierra y lanza `Abrir dashboard.bat` con `start`, como hace la regla `pasar-a-main.md`.
- Alternativa descartada: reescribir `Actualizar dashboard.bat`. Ese lanzador compila las apps y es el del doble clic; se deja igual.

## Riesgos y datos sensibles

- La salida de `garmin_sync.py` y `build_dashboard.py` solo trae recuentos; el resumen copia esas líneas y nada más.
- Cerrar `notas_local.py` corta las notas un momento; solo se hace si el pull trajo código del dashboard.
- Si el usuario tiene cambios sin subir en la carpeta principal, el pull puede fallar: el script no los toca.

## Verificación

- CA1: ejecución real desde la carpeta principal, salida y `127.0.0.1:5182` con 200.
- CA2 y CA6: `--solo-regenerar` lanzado desde otra carpeta, comprobando que no aparece la línea de sincronización.
- CA3: prueba con un pull que no puede avanzar (rama con un commit local de prueba en una copia temporal), sin tocar la carpeta principal.
- CA4: prueba con `build_dashboard.py` sustituido por uno que falla, en una copia temporal.
- CA5: lectura del código y búsqueda de `--borrar-eliminadas` y `.env`.
- CA7: `comprobar.py reglas`, `specs` y `docs`.

## Registro de cambios de la spec

- 2026-12-03 — creada como borrador a petición del usuario.
- 2026-12-03 — aprobada por el usuario.
- 2026-12-03 — implementada, verificada y cerrada.
