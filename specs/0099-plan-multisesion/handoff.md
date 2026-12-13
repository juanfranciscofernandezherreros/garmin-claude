# Transferencia de la spec 0099 para verificación y auditoría independiente

- **Spec**: 0099-plan-multisesion
- **Rama**: feature/0099-plan-multisesion
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: T001–T034. Verificada en local el 2026-12-13 (último cambio de código de producto: 4f1699d). Sin push, PR ni merge.
- **Siguiente tarea autorizada**: la que decida el propietario: reauditoría de 23a2e57 y de lo corregido al verificar (desde e805cce hasta 7363c80), regenerar la ingeniería inversa y cerrar.
- **Aprobaciones**: spec, plan técnico y tareas aprobados por el propietario (2026-12-13).
- **Bloqueos**: la auditoría sigue en `BLOQUEADA` (no ha revisado los cambios posteriores); `comprobar.py docs` falla hasta describir los ficheros nuevos en `docs/fuente/ficheros.json` y regenerar la ingeniería inversa (no es un hallazgo: se hace al acabar el desarrollo). La migración no está aplicada a la base real. Los commits de la verificación están en `fix/0099-verificacion` y hay que pasarlos a esta rama.
- **Commit base**: 5a2a3cbd09d915ce325ba32bbfae172222d97319
- **Comprobaciones**: `comprobar.py ci` 17/19 obligatorias en OK (fallan `docs`, por lo anterior, y `git`, solo porque se lanzó desde una copia de trabajo de sesión; `comprobar.py git` en la carpeta principal da OK); 462 pruebas del backend; web: tipos, lint, 112 unitarias, compilación y 56 de navegador.
- **Fecha**: 2026-12-13

## Verificación hecha (2026-12-13, a petición del propietario)

Sustituye a la instrucción anterior de no probar. Sin base real, sin Garmin, sin regenerar la ingeniería inversa. Los apartados siguientes son el traspaso anterior y se conservan como referencia.

- Migración, consultas, duplicados (también dos envíos simultáneos), reintentos, reservas abandonadas y aislamiento, contra PostgreSQL desechable: `backend/tests/integration/test_plan_sesiones.py`.
- Corregido al verificar: error de tipos en `FichaSesion.tsx`, formato de cuatro ficheros, `KeyError` del cumplimiento semanal con una actividad sin identificador, y fixtures, dobles y pruebas que seguían el contrato anterior.
- Sin comprobar: la primera apertura de PLAN tras programar de verdad (SC-005, parte de refresco), datos reales y Garmin real, y las filas de `docs/criterios.md` (se hacen al cerrar).

## Instrucción expresa del propietario (sigue vigente)

Solo desarrollo: sin tests, pruebas, comprobaciones manuales, `comprobar.py`, lint, builds, navegador ni CI, sin Garmin real y sin regenerar la ingeniería inversa hasta que lo pida.

## Implementado y pendiente de verificación

Todo. En particular, nunca se han ejecutado: la migración (ni contra una base real ni efímera), las consultas SQL nuevas, el backend, la compilación del frontend y los escenarios de quickstart.md.

## Qué mirar al verificar

0. **Corrección de la auditoría**: `garmin_entrenamientos.py` (qué cuenta como rechazo), `entrenamientos_pdf.py` (transiciones por intento, liberación de reservas no enviadas, `_misma_sesion` e índice `plan_sesiones_contenido`), `publicacion.py` (huella), `publicacion_entrenamiento.py` (duplicados) y las vistas. Se toca además el caso de una operación lenta (más de 5 minutos) cerrada por otra petición: su resultado ya no se guarda y queda como incierta.
0b. **Reauditoría**: H06 bloquea el reintento leyendo el contenido (sin candado aparte: cualquier otra fila igual no fallida lo bloquea, también a dos reintentos a la vez); H07 añade a `huella.py` el número de operaciones caducadas; H08 mira en las vistas si la ficha existe (las pruebas de `RevisionSesion` necesitan además la fuente de datos).
1. **Orden de despliegue**: copia de la base y `backend/db/migrations/0099_plan_sesiones.sql` antes de arrancar el código nuevo; sin la tabla el dashboard no lee los datos (la huella la consulta).
2. **Pruebas existentes que previsiblemente hay que actualizar** (no se han tocado ni ejecutado): repositorio simulado del publicador (`reservar_publicacion` recibe el contenido y devuelve True, False o la entrada duplicada; las transiciones reciben el intento; hay `marcar_fase`, `cerrar_abandonada` y `listar_pendientes`), adaptador de Garmin (`Rechazado` e identificador ilegible), cumplimiento con dos actividades, lista de rutas publicadas (nueva `GET /api/v1/entrenamientos-pdf/publicaciones`), versión de vistas (17) y sus formas, equivalencias de las vistas, pruebas de `RevisionSesion`/`EntrenamientosPage` (ahora necesitan el cliente de consultas) y de PLAN.
3. **Cambio de comportamiento de 0098**: un fallo de programación que no sea un rechazo claro de Garmin ya no ofrece reintento. Las publicaciones anteriores sin programar tampoco: la migración las deja como «programación incierta», porque no consta que se rechazara.
4. **Consecuencia del diseño aprobado**: si se publica la sesión que el plan ya prevé para ese día (las series del miércoles), hay dos sesiones de carrera; con una sola actividad quedan «sin asignar», el día no cuenta como completo y Hoy no pasa a mañana.
5. **Contrato**: `describir_datos` (`backend/app/api/app.py`) comparte ahora los esquemas de pasos ya documentados por las rutas.
6. Una operación abandonada antes de enviar se enseña como fallida; se cierra al repetir su clave o al confirmar de nuevo esa sesión.

## Para cerrar la spec

Verificar SC-001–008, filas en `docs/criterios.md` y `docs/fuente/historial.json`, regenerar la ingeniería inversa (solo a petición), auditoría independiente y «pásalo».
