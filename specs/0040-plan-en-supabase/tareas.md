# Plan de tareas — 0040

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Conciliar el `plan.json` de la carpeta principal (cambios sin commitear) y volver a compararlo con `garmin.plan` | CA1 | — | hecha |
| T2 | `db/esquema_supabase.sql` con el esquema actual, `plan_historial` y su disparador | CA3, CA7 | — | hecha |
| T3 | `plan_bd.py`: leer, copia local y comparación con `plan.json` | CA1, CA5 | 0031/B2 | hecha |
| T4 | `plan_bd.py`: guardar con validación previa | CA3, CA4 | — | hecha |
| T5 | `build_dashboard.py` y `comprobar.py plan` leen con `plan_bd.py` | CA2, CA5, CA6 | — | hecha |
| T6 | Quitar la dependencia de `plan.json` en `comprobar.py docs` y `docs/generar.py` | CA6 | — | hecha |
| T7 | Retirar `plan.json` y verificar el dashboard sin él | CA1, CA2 | — | hecha |
| T8 | Skill `cambiar-plan`, reglas, `CLAUDE.md`, ARQUITECTURA, README, CHANGELOG e ingeniería inversa; revisar permisos y secretos | CA6, CA7, CA8 | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID`, o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
