# 0064 — Agenda de comidas del día (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad y datos
- **Afecta a:** pestaña Nutrición, `ui/comidas.js`, `build_dashboard.py`, `notas_local.py`, Supabase, app nativa, documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El dashboard dice qué se recomienda comer cada día, pero no hay dónde apuntar lo que se ha comido de verdad.

## Objetivo

Apuntar cada día lo comido, verlo ordenado como una agenda, corregirlo, borrarlo y consultar días anteriores.

## Alcance

**Incluye:**
- Una tarjeta **«Mi agenda de comidas»**, la primera de la pestaña Nutrición.
- Un día a la vista (hoy al abrir), con botones de día anterior y siguiente y selector de fecha. No se apunta en fechas futuras.
- Cada apunte: momento (Desayuno, Media mañana, Comida, Merienda, Cena u Otro) y texto libre. Los apuntes del día salen en ese orden.
- Añadir, corregir y borrar (borrar pide confirmación).
- Debajo, los últimos días con apuntes; al pulsar uno se abre.
- Junto al día, su tipo recomendado (duro, medio o suave), si está dentro del plan.
- Tabla nueva en Supabase, por usuario.

**No incluye:**
- Contar calorías o macronutrientes, ni valorar lo comido.
- Fotos o búsqueda de alimentos.
- Apuntar desde el móvil, el HTML suelto o las apps: como en Notas, solo en el dashboard del ordenador; en el resto la tarjeta lo explica.

## Criterios de aceptación

- [x] CA1 — La tabla `garmin.comidas` tiene RLS, sin políticas ni permisos para la clave pública, y cada lectura y escritura filtra por el usuario actual.
- [x] CA2 — En el dashboard del ordenador se añade, se ve, se corrige y se borra un apunte, y sigue ahí al recargar.
- [x] CA3 — Se puede ir a días anteriores; los apuntes salen ordenados por momento y no se admiten fechas futuras.
- [x] CA4 — `api/comidas` tiene las mismas defensas que `api/notas`; el texto no se escribe en registros, ficheros generados ni git.
- [x] CA5 — Fuera del programa del ordenador, la tarjeta explica cómo abrirlo y no da errores.
- [x] CA6 — Escritorio y 375 px, claro y oscuro: sin errores de consola ni scroll horizontal. `comprobar.py` en OK, con `coherencia`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `db/0064_comidas.sql`: `garmin.comidas` (`id`, `user_id`, `fecha`, `momento`, `texto`, `creada`, `modificada`), con RLS y el índice por usuario y fecha. Se añade a `db/esquema_supabase.sql`.
- `notas_local.py`: `GET`, `POST`, `PATCH` y `DELETE` en `api/comidas`, rutas fijas, cabecera propia, comprobación de origen y límite de tamaño. Se actualiza `docs/openapi.json`.
- `ui/comidas.js`: orden y agrupación por día, sin DOM. La tarjeta se pinta en `build_dashboard.py`; el texto se muestra siempre escapado.
- Los apuntes se piden al abrir la tarjeta; no forman parte de los datos del dashboard.
- App nativa: la tarjeta queda `pendiente` en `android/paridad.json`.
- Descartado: una pestaña nueva (ya hay nueve y Nutrición es su sitio) y reutilizar Notas (mezcla cosas y no permite ordenar por momento).

## Riesgos y datos sensibles

- Lo comido es un dato de salud: solo en Supabase; las pruebas usan apuntes inventados que se borran al terminar.
- Crea una tabla nueva en la base de datos; no cambia las existentes.
- `notas_local.py` sigue escuchando solo en `127.0.0.1`.

## Verificación

- Consulta al catálogo de la tabla y sus permisos.
- En el navegador: crear, corregir, borrar y cambiar de día con apuntes de prueba.
- Peticiones sin cabecera o desde otro origen, que deben rechazarse.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario, implementada y verificada. Se añade `api/comidas` a la regla de privacidad.
