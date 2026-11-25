# Plan de tareas — 0030

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Hoy: franja compacta de recuperación y gráficas de 30 días a Forma | CA1, CA2, CA3 | 0029/B1 | hecha |
| T2 | Resumen: `msg_partes` en `coach.py` y lista con «Ver análisis completo» | CA4 | 0029/B1 | hecha |
| T3 | Acabados: iconos SVG del tema, contraste de `--mut` y leyenda de sueño | CA5, CA6, CA7 | 0029/B1 | hecha |
| T4 | Verificación en 1280 y 375 px, tema oscuro y `comprobar.py navegador` | CA1–CA8 | — | hecha |
| T5 | Registro: ARQUITECTURA, `docs/fuente/`, CHANGELOG, criterios, historial, `docs/generar.py` y `comprobar.py` | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
