# Plan de tareas — 0032

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Proyecto Cordova en `apk/` (config, package, icono, gradle) y `.gitignore` | CA1 | — | hecha |
| T2 | `build_dashboard.py` copia a `apk/www/index.html` con `cordova.js`; modo `comprobar.py apk` | CA2 | — | hecha |
| T3 | `apk/compilar.ps1`: instalar, comprobar, compilar e instalar en el móvil si está conectado | CA3, CA6 | 0026/B1 | hecha |
| T4 | Paso [6/6] en `Actualizar dashboard.bat` y `run_sync.bat`, con aviso si faltan herramientas | CA4, CA5 | — | hecha |
| T5 | Verificar el `www` en el panel `apk-www` (escritorio y 375 px) | CA7 | — | hecha |
| T6 | CLAUDE.md, reglas, skill, launch.json, README, ARQUITECTURA, CHANGELOG, ingeniería inversa y cierre | CA8, CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
