# 0057 — Los datos pertenecen a un usuario con roles (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** datos | refactor
- **Afecta a:** esquema `garmin` de Supabase, `plan_bd.py`, `datos_bd.py`, `notas_local.py`, `db/`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los datos de Garmin, el plan y las notas no dicen de quién son. Falta un usuario con roles como base para un futuro inicio de sesión.

## Objetivo

Todo lo guardado pertenece a un usuario concreto, que tiene los roles `ROLE_USER` y `ROLE_RUNNER`. Todavía no hay inicio de sesión y el dashboard se ve y se usa igual que ahora.

## Alcance

**Incluye:**
- Tres tablas nuevas: `garmin.users`, `garmin.roles` y `garmin.users_roles`.
- Un usuario, con los dos roles.
- La columna `user_id`, obligatoria y enlazada a `users`, en las ocho tablas: `actividades`, `diario`, `pesos`, `metricas`, `cargas`, `notas`, `plan` y `plan_historial`.
- Todo lo ya guardado queda asignado a ese usuario.
- El código lee y escribe solo los datos del usuario activo.

**No incluye:**
- Inicio de sesión, contraseñas, correo ni Supabase Auth.
- Permisos según el rol: los roles se guardan, pero nada los comprueba todavía.
- Políticas de RLS ni acceso con la clave pública.
- Varias cuentas de Garmin ni pantallas para gestionar usuarios.

## Criterios de aceptación

- [x] CA1 — Existen las tres tablas, y el usuario tiene exactamente `ROLE_USER` y `ROLE_RUNNER`.
- [x] CA2 — Las ocho tablas tienen `user_id` obligatorio con clave ajena; ninguna fila queda sin usuario.
- [x] CA3 — No se pierde ni se modifica ningún dato: mismas filas y mismo contenido antes y después, y el historial del plan no gana filas.
- [x] CA4 — Las claves primarias de `diario`, `pesos`, `metricas` y `plan` incluyen el usuario.
- [x] CA5 — Probado con un segundo usuario dentro de una transacción que se deshace: el código no lee ni cambia datos de otro usuario.
- [x] CA6 — Funcionan la sincronización, el plan, los pesajes, las notas y el dashboard; `plan`, `dashboard` y `navegador` en OK.
- [x] CA7 — Las tablas nuevas tienen RLS activado, sin políticas ni permisos para la clave pública.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre».

## Diseño

- **Tablas:** `users` (`id`, `username` único, `creado`), `roles` (`id`, `name` único que empieza por `ROLE_`) y `users_roles` (`user_id`, `role_id`; los dos forman la clave).
- **Migración:** `db/0057_usuarios.sql`, en una sola transacción. La columna se añade con el usuario como valor inicial y después se quita ese valor: no se actualiza fila a fila, así que no salta el historial del plan ni cambian las fechas de modificación. Se quita para que ninguna escritura se asigne a un usuario sin decirlo.
- **Claves:** `actividades` conserva su `id` de Garmin como clave y gana un índice por usuario y fecha. `cargas`, `notas` y `plan_historial` conservan su `id`.
- **Historial del plan:** el disparador copia también el usuario.
- **Usuario activo sin login:** una sola función en `plan_bd.py`. Usa `GARMIN_USUARIO` de `.env`; si no está y solo hay un usuario, usa ese; si hay varios, se para con un error. Con un login futuro solo habrá que cambiar esa función.
- **Esquema base:** `db/esquema_supabase.sql` se actualiza para instalaciones nuevas.
- Descartado: un valor por defecto fijo en la columna. Evita tocar el código, pero con un segundo usuario mezclaría datos sin avisar.

## Riesgos y datos sensibles

- **Código antiguo:** tras la migración, el código anterior ya no puede guardar. La migración y el paso del código a la versión principal se hacen seguidos, y se reinicia el dashboard. Otras copias del proyecto con código antiguo tampoco podrán guardar.
- **Datos:** antes se ensaya la migración entera y se deshace. Se comparan filas y contenido. `db/0057_deshacer.sql` vuelve al esquema anterior mientras haya un solo usuario.
- **Privacidad:** no se guarda correo ni contraseña. El nombre de usuario no se escribe en el repositorio.

## Verificación

- CA1, CA2, CA4, CA7: consultas de solo lectura al catálogo y a las tablas.
- CA3: huella del contenido de cada tabla (sin la columna nueva) antes y después.
- CA5: segundo usuario de prueba y `ROLLBACK`.
- CA6: sincronización real, una nota de prueba creada y borrada, y `build_dashboard.py`.

## Registro de cambios de la spec

- 2026-11-29 — creada.
- 2026-11-29 — aprobada por el usuario, incluidos el commit y el paso a la versión principal.
- 2026-11-29 — cerrada: código en la versión principal, migración aplicada, criterios verificados y backlog revisado.
