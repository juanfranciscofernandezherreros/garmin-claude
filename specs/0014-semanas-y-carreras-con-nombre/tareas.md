# Plan de tareas — 0014

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Huellas de referencia **antes** del cambio: 7 pestañas, `dayPlan()`, `steps()`, ficha de Zara y `PL.coach` | CA3, CA4 | — | hecha |
| T2 | Convertir `semanas` y `carreras` de `plan.json` a objetos con un script y comprobar que los valores no cambian | CA1 | 0007/B1 | hecha |
| T3 | `build_dashboard.py`: accesos por nombre en el JS | CA2 | 0007/B1 | hecha |
| T4 | `coach.py`: accesos por nombre | CA2 | 0007/B1 | hecha |
| T5 | `comprobar.py plan` con objetos, y pruebas con copias rotas | CA5 | 0007/B1 | hecha |
| T6 | Verificar: huellas iguales y dashboard sin errores en escritorio y móvil | CA3, CA4, CA6 | 0007/B1 | hecha |
| T7 | Regla `plan.md`, skill `cambiar-plan`, `_info` y `ARQUITECTURA.md` | CA7 | — | hecha |
| T8 | Changelog, revisión del backlog y cierre | CA8, CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Ninguna tarea empieza antes de que el usuario apruebe `spec.md`.
- `0007/B1` pasa a `en curso` con T2 y a `hecho` cuando T6 esté `hecha`.
- Entre T2 y T5 el dashboard no se puede generar (el código espera listas y el fichero ya tiene objetos). Se hacen seguidas y se verifica al final, en T6.
