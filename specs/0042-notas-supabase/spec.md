# 0042 — Pestaña Notas tipo agenda en el dashboard (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** funcionalidad
- **Afecta a:** `garmin.notas`, `notas_local.py`, `Abrir dashboard.bat`, `Actualizar dashboard.bat`, `ui/notas.js`, `build_dashboard.py`, `android/`, `comprobar.py`, reglas, README, ARQUITECTURA e ingeniería inversa
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El usuario pidió un apartado de notas tipo agenda y no existía: el trabajo anterior quedó a medias y usaba la base local retirada en la spec 0041.

## Objetivo

Una pestaña **Notas**, como las demás del dashboard, donde apuntar, cambiar y borrar notas por fecha en el ordenador, sin cuenta ni contraseña, guardadas en Supabase.

## Alcance

**Incluye:**
- Tabla `garmin.notas`, como el resto de datos: sin acceso con la clave pública.
- `notas_local.py`: sirve el dashboard en el ordenador y guarda las notas con la conexión de `.env`. `Abrir dashboard.bat` lo arranca, y `Actualizar dashboard.bat` termina llamándolo.
- Agenda: hoy y próximos primero; después los pasados. Crear, editar y borrar con confirmación.
- Las anotaciones de «Suplementos y agua» del 24 al 27, copiadas como notas.
- En el fichero suelto y en las apps, la pestaña explica que las notas se usan en el ordenador.

**No incluye:**
- Escribir o leer notas desde el móvil (B3).
- Rachas o hábitos (B1) y recordatorios (B2).

## Criterios de aceptación

- [x] CA1 — La pestaña Notas está en el menú de la web y de las dos apps.
- [x] CA2 — En el ordenador se crean, editan y borran notas sin cuenta ni contraseña, y se guardan en Supabase.
- [x] CA3 — Agenda: hoy y próximos primero, después los pasados.
- [x] CA4 — El programa solo acepta al propio equipo y solo sirve el dashboard y las notas.
- [x] CA5 — El navegador no recibe credenciales y la tabla no se expone.
- [x] CA6 — Donde no se puede guardar, la pestaña lo explica y el resto funciona.
- [x] CA7 — El texto se muestra como texto.
- [x] CA8 — Las cuatro anotaciones del 24 al 27, una sola vez.
- [x] CA9 — Móvil sin scroll horizontal y comprobaciones OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- El navegador pide `api/notas` al mismo programa que le sirve la página. No lleva claves.
- El programa escucha solo en `127.0.0.1`, comprueba `Host` y `Origin`, exige una cabecera propia y no sirve otros ficheros.
- **Alternativa descartada:** inicio de sesión de Supabase desde el navegador y las apps (primera versión de esta spec). El usuario la rechazó: usa el dashboard en su ordenador.
- **Alternativa descartada:** abrir la tabla con la clave pública: quien tuviera el dashboard o la app podría leer y cambiar las notas.

## Riesgos y datos sensibles

- Las notas pueden contener datos de salud. No se registran en logs ni se copian en specs o commits.
- Mientras el programa está abierto, otro programa del mismo equipo podría usarlo.
- Para ver o guardar notas hacen falta el programa abierto y conexión.

## Verificación

Los veredictos y las pruebas, en `docs/criterios.md`.

## Registro de cambios de la spec

- 2026-11-28 — creada y aprobada con inicio de sesión de Supabase; se construyó y se probó con un Supabase simulado.
- 2026-11-28 — el usuario rechazó el inicio de sesión. Aprobada la versión local; se retiraron la tabla `public.notas` (vacía), el cliente de la app nativa y su permiso de internet.
- 2026-11-28 — cerrada. `Abrir dashboard.bat` no se ha ejecutado: se probó `notas_local.py` desde el worktree, que no tiene `.venv`.
