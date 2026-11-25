# Plan de tareas — 0033

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Sacar `dayPlan()`, `steps()`, `nutDay()` y sus constantes a `ui/plan.js`, incrustado en el HTML; comparar antes y después | CA1 | — | hecha |
| T2 | `ui/exportar_app.js` y llamada desde `build_dashboard.py`: `datos.json`; modo `comprobar.py android` | CA2 | — | hecha |
| T3 | Proyecto Gradle en `android/` (wrapper, Kotlin, Compose, Material 3, icono, id propio) y `.gitignore` | CA3, CA7 | — | hecha |
| T4 | Modelos y carga de `datos.json`; tema claro/oscuro con los colores del dashboard | CA4 | — | hecha |
| T5 | Pantallas Hoy, Agenda con ficha de día y Plan, con barra de navegación inferior | CA4 | — | hecha |
| T6 | `android/compilar.ps1` y paso [7/7] en los lanzadores, con aviso si faltan herramientas | CA3, CA5, CA6 | — | hecha |
| T7 | Probar en el emulador o en el móvil (capturas en claro y oscuro) | CA4, CA5 | — | hecha |
| T8 | CLAUDE.md, reglas, skill, README, ARQUITECTURA, CHANGELOG, ingeniería inversa y cierre | CA8, CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
