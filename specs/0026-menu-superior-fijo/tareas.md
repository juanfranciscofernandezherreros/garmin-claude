# Plan de tareas — 0026

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Cabecera nueva en `build_dashboard.py`: estructura, enlaces y CSS de barra fija | CA1, CA2, CA5, CA6 | — | hecha |
| T2 | Recuperar la barra inferior (`#bnav`) en `ui/mobile.js` y `ui/mobile.css`, con iconos también en `#tabs` | CA4 | — | hecha |
| T3 | Navbar desplegable: botón ☰, menú vertical bajo 992 px, cierre al elegir, fuera y con Escape | CA3, CA5 | — | hecha |
| T4 | Filtros de Entrenamientos y ficha de un día con la barra nueva | CA6, CA7 | — | hecha |
| T5 | Verificación en 1280, 1000, 768 y 375 px, tema oscuro, `comprobar.py navegador` y `verificar-dashboard` | CA1–CA8 | — | hecha |
| T6 | Registro: CHANGELOG, ARQUITECTURA, docs/criterios, historial, `docs/generar.py` y `comprobar.py` | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
