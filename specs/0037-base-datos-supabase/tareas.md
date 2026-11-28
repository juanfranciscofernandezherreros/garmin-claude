# Plan de tareas — 0037

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución. **No empezar hasta que `spec.md` esté aprobada.**

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Crear el esquema `garmin` con las cinco tablas y RLS activado (`db/esquema_supabase.sql`) | CA1 | — | pendiente |
| T2 | Comprobar que la clave pública no lee ni escribe `garmin` | CA2 | — | pendiente |
| T3 | Añadir la conexión a Supabase a `cargar_bd.py` (opcional por `.env`, transacción por tabla, errores al log) | CA3, CA5, CA6 | — | pendiente |
| T4 | Verificar recuentos local frente a Supabase y la idempotencia de dos cargas | CA3, CA4 | — | pendiente |
| T5 | Verificar el comportamiento sin credenciales y con Supabase caído | CA5, CA6 | — | pendiente |
| T6 | Actualizar `.env.example`, ARQUITECTURA.md y README; comprobar que ningún secreto está en git | CA7 | — | pendiente |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID`, o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
