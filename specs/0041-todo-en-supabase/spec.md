# 0041 — Todos los datos en Supabase, sin ficheros JSON (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** refactor
- **Afecta a:** `garmin_sync.py`, `garmin_details.py`, `backfill_stats.py`, `build_dashboard.py`, `plan_bd.py`, fichero nuevo `datos_bd.py`, `db/esquema_supabase.sql`; se retiran `cargar_bd.py`, `db/esquema.sql` y `docker-compose.yml`; `Actualizar dashboard.bat`, `run_sync.bat`, `.env.example`; skills, reglas, ARQUITECTURA, README
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El plan ya está en Supabase, pero los datos de Garmin siguen en cientos de ficheros JSON en `data/`, pasan por una PostgreSQL local en Docker y de ahí se copian a Supabase. El usuario no quiere nada en JSON: quiere todo en Supabase.

## Objetivo

La sincronización guarda en Supabase directamente lo que entrega Garmin, y el dashboard se genera leyendo solo de Supabase. No quedan ficheros de datos en JSON ni copias intermedias.

## Alcance

**Incluye:**
- La sincronización y los detalles escriben cada respuesta de Garmin en Supabase (upsert), sin pasar por ficheros. El último día descargado se consulta en Supabase.
- El generador lee de Supabase actividades, detalles, datos diarios, pesos, métricas y plan.
- Composición corporal: se guarda la respuesta completa de Garmin, además de los pesos.
- Pesajes a mano: se apuntan y borran en Supabase con un comando.
- Se retiran la base local en Docker, `cargar_bd.py` y el paso 1b de `actualizar-dashboard`.
- Se retira la copia local del plan (`data/plan_cache.json`). **Sin conexión no se podrá generar el dashboard** (cambia lo que hizo la spec 0040, CA5).
- Migración: comparación **de contenido**, registro a registro, entre `data/` y Supabase.

**No incluye:**
- Borrar `data/`: después de la migración deja de usarse, y solo se borra si el usuario lo confirma en ese momento, tras ver la comparación (B1).
- Los JSON que no son datos: configuración de herramientas (`.claude/launch.json`, `package.json`), fuentes de la documentación y ficheros de las comprobaciones.
- Las credenciales de Garmin (`.garmin_tokens`): siguen solo en el equipo, no se suben.
- Los ficheros que se generan: el dashboard y los datos que se empaquetan en las apps.
- Las columnas `jsonb`: Garmin entrega JSON y se guarda completo en la base de datos para no perder campos. Desglosarlo en columnas es B2.
- Que el navegador o las apps consulten Supabase.

## Criterios de aceptación

- [x] CA1 — Antes de cambiar el origen, cada registro de `data/` existe en Supabase con el mismo contenido (actividades, detalles, datos diarios, métricas, composición corporal y pesos).
- [x] CA2 — Una sincronización completa no crea ni modifica ningún fichero de datos, y lo nuevo aparece en Supabase.
- [x] CA3 — Dos sincronizaciones seguidas no duplican registros.
- [x] CA4 — Con la carpeta `data/` apartada, el dashboard se genera, y sus datos son iguales a los generados desde `data/` con los mismos registros.
- [x] CA5 — Con Docker parado, sincronizar y generar funciona.
- [x] CA6 — Sin conexión, sincronizar y generar se paran con un mensaje claro, sin secretos, y el `dashboard.html` anterior no se toca.
- [x] CA7 — Un fallo en un registro se anota en `sync.log` y no para el resto.
- [x] CA8 — Un pesaje a mano apuntado en Supabase aparece en el dashboard y manda sobre el de Garmin del mismo día.
- [x] CA9 — `comprobar.py` (plan, specs, reglas, docs, dashboard y navegador) da OK, en escritorio y móvil.
- [x] CA10 — La clave pública no lee ni escribe nada, y ningún fichero de git contiene secretos.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `datos_bd.py`: única puerta a las tablas de Garmin; reutiliza la conexión de `plan_bd.py`.
- La sincronización convierte cada respuesta en filas con la misma lógica que hoy tiene `cargar_bd.py`.
- La lista de actividades que hoy pasa de la sincronización a los detalles por un fichero se sustituye por una consulta: actividades sin detalle.
- El generador pide cada tabla en bloque, no fila a fila.
- **Alternativa descartada (propuesta del usuario, pendiente de que la confirme):** Kafka Connect leyendo los JSON y escribiendo en PostgreSQL.
  - Mantiene los ficheros JSON, que es lo que se quiere quitar.
  - Obliga a arrancar un broker y un worker de Connect para una sincronización manual con pocos registros nuevos.
  - Habría que instalar y configurar conectores para leer los ficheros y escribir en la base, y adaptar los datos a las tablas.
  - Tiene sentido si el objetivo es practicar con Kafka, o si en el futuro hay varios productores o consumidores de estos datos.

## Riesgos y datos sensibles

- Supabase pasa a ser la **única** copia al día de los datos de salud. Se pueden volver a descargar de Garmin, salvo los pesajes a mano y el plan. Conviene una copia de seguridad (B3).
- Si el proyecto está pausado o no hay red, no se puede generar.
- Cada generación descarga decenas de MB; cuenta para el límite de transferencia del plan de Supabase. Se mide durante la implementación.
- **Rama sin mezclar:** hay un trabajo en curso de notas en la Agenda (`api_notas.py`, en otro worktree) que usa la base local. Retirar Docker lo rompería: habrá que adaptarlo a Supabase.
- La conexión solo verifica el certificado del servidor si existe `certs/supabase-ca.crt`.
- La spec parte de la rama de la 0040, aún sin mezclar en `main`.

## Verificación

- CA1: comparación del contenido de cada registro, con el recuento de iguales, distintos y ausentes.
- CA2–CA3: fechas de los ficheros y recuentos antes y después de dos sincronizaciones.
- CA4: comparación de los datos incrustados en los dos dashboards.
- CA5–CA7: Docker parado, conexión errónea y un registro defectuoso de prueba.
- CA8: pesaje de prueba, que se borra después.
- CA9–CA10: `comprobar.py`, skill `verificar-dashboard`, permisos y búsqueda de secretos.

## Registro de cambios de la spec

- 2026-11-28 — creada en borrador. El usuario propuso Kafka Connect mientras se redactaba; queda como alternativa descartada hasta que decida.
- 2026-11-28 — aprobada por el usuario, sin Kafka.
- 2026-11-28 — cerrada: criterios verificados y backlog revisado. El guardado de actividades nuevas se probó con una fila de prueba: en las sincronizaciones reales no había ninguna nueva.
