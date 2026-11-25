# Plan de tareas — 0027

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Nombres Forma y Actividad y CSS del menú con icono encima y pastilla en `build_dashboard.py`; quitar ☰ | CA2, CA3, CA5 | — | hecha |
| T2 | Quitar `#bnav` de `ui/mobile.js` y `ui/mobile.css` y repartir los botones en el móvil | CA3, CA4 | — | hecha |
| T3 | Verificación en 1280, 1000, 768 y 375 px, Actividad, ficha de un día, tema oscuro y `comprobar.py navegador` | CA1–CA7 | — | hecha |
| T4 | Registro: README, ARQUITECTURA, `docs/fuente/`, CHANGELOG, criterios, historial, `docs/generar.py` y `comprobar.py` | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
