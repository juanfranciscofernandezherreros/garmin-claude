# 0040 — El plan vive en Supabase (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** refactor
- **Afecta a:** fichero nuevo `plan_bd.py`, `db/esquema_supabase.sql`; `build_dashboard.py`, `comprobar.py`, `docs/generar.py`, `plan.json`, `.gitignore`; skill `cambiar-plan`, reglas `plan.md`, `python.md` y `privacidad.md`; `CLAUDE.md`, `ARQUITECTURA.md`, README
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El usuario quiere que el plan esté en Supabase y no en `plan.json`. La tabla `garmin.plan` ya existe y está cargada, pero el dashboard sigue leyendo el fichero: hay dos versiones del plan que no coinciden.

## Objetivo

Supabase es la única fuente del plan. Un cambio dictado en el chat se guarda en Supabase y aparece en el dashboard al generarlo.

## Alcance

**Incluye:**
- `plan_bd.py`: leer el plan de `garmin.plan` con la misma forma que tiene hoy `plan.json`, y guardar cambios (un día, una semana, una carrera, un detalle o un texto), validando antes de escribir.
- Historial: tabla `garmin.plan_historial` que guarda el valor anterior de cada fila cambiada o borrada. Sustituye al histórico que hoy da git.
- `build_dashboard.py` y `comprobar.py plan` leen el plan con `plan_bd.py`.
- Copia local de respaldo `data/plan_cache.json` (ignorada por git), que se escribe en cada lectura correcta. Sin conexión, la generación la usa y avisa con la fecha de la copia. No se edita a mano.
- `plan.json` deja de estar en el repositorio, después de comprobar que Supabase contiene lo mismo.
- `comprobar.py docs` y `docs/generar.py` dejan de depender de `plan.json` y siguen funcionando sin red.
- Skill `cambiar-plan` y reglas: el plan se cambia en Supabase.
- `db/esquema_supabase.sql` con el esquema `garmin` tal como está creado, incluidas `plan` y `plan_historial`, con RLS y sin permisos para `anon` ni `authenticated`.
- Antes de la migración, conciliar los cambios sin commitear de `plan.json` que haya en la carpeta principal.

**No incluye:**
- Que el dashboard lea de Supabase los datos de Garmin (backlog B1).
- Que la APK o la app nativa consulten Supabase: siguen recibiendo los datos al generar.
- Cambios en la semana tipo (`ui/plan.js`) ni en la interfaz.
- Los datos de la aplicación de inglés del otro proyecto.

## Criterios de aceptación

- [x] CA1 — Antes de retirar `plan.json`, el plan leído de Supabase es igual al del fichero, salvo los cambios dictados después de la carga (lunes 30/11).
- [x] CA2 — Sin `plan.json` en la carpeta, `build_dashboard.py` genera el dashboard y las pestañas Hoy, Agenda y Plan muestran el plan de Supabase, en escritorio y en móvil.
- [x] CA3 — Un día cambiado con `plan_bd.py` aparece en el dashboard al generar, y el valor anterior queda en `plan_historial`.
- [x] CA4 — Un cambio con formato no válido (fecha, tipo de día, `km` no numérico) se rechaza y no escribe nada.
- [x] CA5 — Sin conexión, la generación usa la copia local y lo avisa con su fecha. Sin conexión y sin copia, se para con un mensaje claro.
- [x] CA6 — `comprobar.py plan`, `docs` y `specs` dan OK; `docs` no necesita red.
- [x] CA7 — Con la clave pública no se puede leer ni escribir `plan` ni `plan_historial`.
- [x] CA8 — Ningún fichero seguido por git contiene la cadena de conexión ni la contraseña, y los mensajes de error no las muestran.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Tabla (ya creada):** `garmin.plan (seccion, clave, datos jsonb, actualizado)`, una fila por día, semana, carrera, número de detalle y parte de textos.
- **Historial:** un disparador `AFTER UPDATE OR DELETE` copia la fila anterior en `plan_historial`.
- **Conexión:** `pg8000` con SSL y `SUPABASE_DB_URL` de `.env`.
- **Guardar:** `plan_bd.py` compone el plan resultante, lo pasa por la validación de `comprobar.py` y solo entonces escribe, en una transacción. Nunca borra la tabla entera.
- **Lectura:** `plan_bd.leer()` devuelve el mismo diccionario que hoy, así que `cargar_plan()` apenas cambia y `coach.py` y `ui/plan.js` no se tocan.
- **Orden:** primero leer y guardar desde Supabase con `plan.json` aún presente, comparar, y solo al final retirarlo.
- **Alternativa descartada:** sincronizar `plan.json` y Supabase en los dos sentidos (mantiene dos fuentes).
- **Alternativa descartada:** que el HTML consulte Supabase desde el navegador (expone el acceso y rompe el uso sin conexión).

## Riesgos y datos sensibles

- Las notas del plan pueden hablar de fatiga o suplementos: son datos de salud en un servicio de terceros. RLS sin políticas públicas.
- La credencial de `.env` da acceso total. No va en `.env.example`, que sí está en git: ahí solo un valor de ejemplo.
- Al dejar de estar en git, el plan pierde su histórico y su copia en GitHub (el histórico anterior permanece). Lo cubren `plan_historial` y la copia local, que no sustituyen a una copia de seguridad.
- Si el proyecto de Supabase está pausado, se genera con la copia local.
- Generar desde un equipo nuevo necesita `.env` y conexión.

## Verificación

- CA1: comparación del diccionario de `plan_bd.leer()` con `plan.json`.
- CA2: skill `verificar-dashboard` sin `plan.json`.
- CA3–CA4: cambio de prueba y cambio no válido; consulta de `plan` e historial; restaurar el valor.
- CA5: URL errónea, con y sin copia local.
- CA6: `comprobar.py` sin conexión.
- CA7: `get_advisors`, permisos de las tablas y petición REST con la clave pública.
- CA8: búsqueda en los ficheros seguidos por git.

## Registro de cambios de la spec

- 2026-11-28 — creada en borrador. El esquema `garmin`, su carga y la tabla `plan` se crearon antes, a petición del usuario en el chat y sin spec aprobada; esta spec los recoge. La spec 0037 quedó desfasada (apunta al proyecto antiguo).
- 2026-11-28 — aprobada por el usuario.
- 2026-11-28 — el certificado de Supabase lo firma una autoridad propia y la verificación normal falla: la conexión va cifrada y solo verifica el servidor si existe `certs/supabase-ca.crt`; si no, lo avisa en cada ejecución. La cadena de conexión se separa sin `urlsplit`, que falla con algunos signos en la contraseña.
- 2026-11-28 — cerrada: criterios verificados y backlog revisado.
