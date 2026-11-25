# Plan de tareas — 0031

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `docker-compose.yml`, `.env.example`, `.gitignore` y arranque del contenedor | CA1, CA6, CA7 | — | hecha |
| T2 | `db/esquema.sql` con las tablas | CA2 | — | hecha |
| T3 | `cargar_bd.py` con upsert e instalación de `pg8000` | CA2, CA3 | — | hecha |
| T4 | Lanzadores: base de datos al empezar y carga tras sincronizar, con aviso si no hay Docker | CA4, CA5 | — | hecha |
| T5 | Skill `actualizar-dashboard`, reglas `python.md` y `lanzadores.md`, README y ARQUITECTURA | CA8 | — | hecha |
| T6 | Registro: CHANGELOG, criterios, historial, `docs/fuente/`, `docs/generar.py` y `comprobar.py` | CA8, CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
