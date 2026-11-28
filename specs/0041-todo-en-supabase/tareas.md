# Plan de tareas — 0041

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Guardar la composición corporal y comparar el contenido de todo `data/` con Supabase | CA1 | — | hecha |
| T2 | `datos_bd.py`: lectura y escritura de las tablas de Garmin | CA3, CA7 | — | hecha |
| T3 | Sincronización, detalles y relleno histórico escriben en Supabase | CA2, CA3, CA6, CA7 | — | hecha |
| T4 | El generador lee de Supabase; comparar con el dashboard generado desde `data/` | CA4, CA6 | 0040/B1 | hecha |
| T5 | Comando para los pesajes a mano | CA8 | — | hecha |
| T6 | Retirar Docker, `cargar_bd.py`, el paso 1b y la copia local del plan; ajustar lanzadores | CA5, CA6 | — | hecha |
| T7 | Skills, reglas, documentación, comprobaciones, permisos y secretos | CA9, CA10 | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID`, o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
