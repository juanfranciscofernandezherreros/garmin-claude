---
paths:
  - "lanzador.py"
  - "abrir_dashboard.py"
  - "actualizar_dashboard.py"
  - "sincronizar.py"
---

<!-- Ficheros por nombre (spec 0108): un lanzador nuevo se añade aquí. Desde la spec 0108 no hay .bat. -->

# Reglas para los lanzadores

Desde la spec 0108 los lanzadores son Python, en la raíz del proyecto, y sustituyen a los antiguos `.bat`:

| Lanzador | Antes | Qué hace |
|---|---|---|
| `abrir_dashboard.py` | `Abrir dashboard.bat` | Arranca `backend/app/cli/servidor_local.py --abrir` (API en 5182 y web en 5180) y abre el navegador |
| `actualizar_dashboard.py` | `Actualizar dashboard.bat` | Doble clic: `garmin_sync.py` y `garmin_details.py`, con mensajes; si falla, se para y espera una tecla |
| `sincronizar.py` | `run_sync.bat` | Lo mismo sin ventana ni pausas; salida de consola en `sync_output.log` |

- Lo común está en `lanzador.py`: rutas relativas a su carpeta, el Python de `.venv` (si se abren con otro, se vuelven a lanzar con él) y la pausa solo cuando hay consola.
- `sincronizar.py` **no tiene pausas ni comandos interactivos**. Puede que algún día se programe, y entonces no debe quedarse esperando.
- La salida de consola de `sincronizar.py` va a `sync_output.log`, no a `sync.log`. `sync.log` lo escriben los programas con `logging`; si los dos escriben en el mismo fichero se produce un `PermissionError`.
- **Solo sincronizar (spec 0095):** `actualizar_dashboard.py` y `sincronizar.py` ejecutan únicamente `garmin_sync.py` y `garmin_details.py` (nunca `--borrar-eliminadas`). No generan, compilan, empaquetan ni instalan nada. `frontend/tests/test_lanzadores.py` lo comprueba con órdenes de mentira.
- **Base local (spec 0091):** necesitan el PostgreSQL local encendido. Si la sincronización falla, `actualizar_dashboard.py` se para con el mensaje y lo guardado se conserva.
- **Dashboard (specs 0042, 0091 y 0095):** `abrir_dashboard.py` es un proceso aparte de la sincronización; la ventana tiene que seguir abierta. `servidor_local.py` reconoce su proceso al liberar los puertos.
- Ni leen ni muestran `.env`.
- Si cambias el orden o los pasos de un lanzador, revisa también la sección 9 de `ARQUITECTURA.md`.
- Son solo del PC: en la nube (Amplify) no hay lanzadores.
