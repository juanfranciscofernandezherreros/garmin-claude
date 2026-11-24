# Plan de tareas — 0013

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Huellas de referencia **antes** del cambio: `steps()` de todos los días, sesiones sintéticas por rama y ficha de Zara | CA2, CA3, CA4 | — | hecha |
| T2 | Pasar `STR`, `GYM`, `RACE`, `ZARA` y los bloques fijos de `steps()` a `plan.json → textos`, con un script que los lee del código | CA1 | 0006/B1 | hecha |
| T3 | `cargar_plan()` con `textos`; `steps()` y `openSession()` leen de `PL.textos`; quitar la línea muerta | CA1 | 0006/B1 | hecha |
| T4 | Validación de `textos` en `comprobar.py plan`, con pruebas de copias rotas | CA5 | 0006/B1 | hecha |
| T5 | Verificar: huellas iguales y dashboard sin errores en escritorio y móvil | CA2, CA3, CA4, CA6 | 0006/B1 | hecha |
| T6 | Skill `cambiar-plan`, regla `plan.md`, `_info` y `ARQUITECTURA.md` | CA7 | — | hecha |
| T7 | Changelog, revisión del backlog y cierre | CA8, CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Ninguna tarea empieza antes de que el usuario apruebe `spec.md`.
- `0006/B1` pasa a `en curso` con T2 y a `hecho` cuando T5 esté `hecha`.
