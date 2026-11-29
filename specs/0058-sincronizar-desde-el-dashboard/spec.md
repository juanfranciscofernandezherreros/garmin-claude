# 0058 — Sincronizar con Garmin desde el dashboard (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** funcionalidad
- **Afecta a:** `notas_local.py` (ruta nueva `POST api/sincronizar`), `build_dashboard.py` (botón flotante), `docs/openapi.json`, regla `privacidad.md`, `comprobar.py` y `comprobar_navegador.js`, skill `dashboard-al-dia`, README, ARQUITECTURA y `docs/fuente/`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El dashboard que sirve `notas_local.py` solo lee Supabase. Para ver una actividad nueva o los pasos del día hay que ejecutar antes `garmin_sync.py` y `garmin_details.py` en una terminal (o pedírselo a Claude) y después recargar. Recargar sin sincronizar no trae nada nuevo, y eso parece un fallo. Resuelve el pendiente 0049/B1.

## Objetivo

Desde el propio dashboard, abierto en el ordenador, un botón «Sincronizar con Garmin» trae lo último de Garmin a Supabase y vuelve a pintar la página con esos datos, sin abrir ninguna terminal.

## Alcance

**Incluye:**
- `notas_local.py` añade `POST api/sincronizar`, con las mismas protecciones que las notas: solo `127.0.0.1`, `Host` y `Origin` propios y cabecera `X-Notas`.
- La ruta ejecuta, con el mismo Python del programa, `garmin_sync.py` y después `garmin_details.py`, **sin argumentos**: nada de la petición llega a la línea de órdenes. Nunca `--borrar-eliminadas` ni `--since`.
- Una sola sincronización a la vez: si ya hay una en marcha, responde «Ya se está sincronizando» (409) sin lanzar otra. Límite de 10 minutos; si se pasa, se corta y se avisa.
- La respuesta lleva solo el resumen de recuentos que ya imprime `garmin_sync.py` (días, actividades nuevas, actualizadas, huecos, que ya no están en Garmin) y si ha ido bien. Ningún dato de salud ni de peso.
- Si faltan los tokens o han caducado, el mensaje dice que hay que ejecutar `garmin_login.py` en la terminal. El programa nunca pide ni recibe la contraseña.
- Si `garmin_sync.py` avisa de actividades que ya no están en Garmin, se muestra el aviso y no se borra nada.
- Un botón redondo azul flotante, abajo a la derecha y en todas las pestañas (como el de WhatsApp), con el icono de sincronizar y el nombre «Sincronizar con Garmin». Mientras trabaja se desactiva y el icono gira; los mensajes salen en un globo encima del botón. Al terminar enseña el resumen y vuelve a leer los datos (`?fresco=1`). Si falla, enseña el error y deja la página como estaba.
- El botón solo aparece cuando la página la sirve el programa local (`http:` con puerto). En la copia estática `dashboard.html` y en las apps del móvil no se ve.
- `docs/openapi.json` describe la ruta nueva (lo exige `comprobar.py docs`).
- La regla `privacidad.md` añade `api/sincronizar` a la lista cerrada de rutas de `notas_local.py`.
- Comprobaciones: `comprobar.py` y el navegador sin ventana verifican que la ruta rechaza peticiones sin cabecera o de otro origen y que el botón aparece solo en la versión servida, en escritorio, móvil (375 px, sin scroll horizontal) y tema oscuro. La prueba automática **no** llama a Garmin.

**No incluye:**
- Sincronizar solo al abrir el dashboard o cada cierto tiempo (va al backlog, B1).
- Sincronizar desde las apps del móvil (no tienen el programa local).
- Compilar las apps o regenerar `dashboard.html` desde el botón: eso sigue en `build_dashboard.py` y en los lanzadores.
- Cambios en `garmin_sync.py` o `garmin_details.py` más allá de lo que haga falta para leer su resumen.

## Criterios de aceptación

- [x] CA1 — En `http://127.0.0.1:5182`, abajo a la derecha se ve el botón flotante «Sincronizar con Garmin». Al pulsarlo se sincroniza, aparece el resumen de recuentos y la página enseña los datos nuevos sin recargar a mano.
- [x] CA2 — `POST api/sincronizar` sin la cabecera `X-Notas`, con otro `Host` o con otro `Origin` responde 403 y no ejecuta nada.
- [x] CA3 — Dos pulsaciones seguidas lanzan una sola sincronización; la segunda recibe «Ya se está sincronizando».
- [x] CA4 — Sin tokens (o caducados), el botón enseña que hay que ejecutar `garmin_login.py` y no se rompe la página.
- [x] CA5 — Ni la respuesta ni ningún registro llevan datos de salud, de peso ni de la conexión; la orden ejecutada no incluye nada de la petición ni `--borrar-eliminadas`.
- [x] CA6 — En `dashboard.html` abierto como fichero y en `apk/www/index.html` no aparece el botón.
- [x] CA7 — `comprobar.py` (incluido `docs` y `specs`) y el navegador sin ventana dan OK; a 375 px no hay scroll horizontal y el tema oscuro se ve bien.
- [x] CA8 — `privacidad.md`, la skill `dashboard-al-dia`, README, ARQUITECTURA, CHANGELOG, `docs/criterios.md` y `docs/fuente/` están al día y `docs/ingenieria-inversa.html` regenerado.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Servidor (`notas_local.py`):** función `sincronizar()` con un `threading.Lock` propio (no el de la caché). Usa `subprocess.run([sys.executable, ROOT / "garmin_sync.py"], cwd=ROOT, capture_output=True, timeout=...)` y lo mismo con `garmin_details.py` solo si el primero ha ido bien. De la salida se queda con la línea `Sync OK (...)` y con los avisos de actividades que ya no están; el resto se descarta. El código de salida distinto de 0 se traduce a un mensaje fijo (sin tokens, error de Garmin, error de Supabase). Al terminar, vacía la huella de la caché para que la siguiente lectura sea fresca. Se añade a `RUTAS`.
- **Página (`build_dashboard.py`):** botón fijo `#sincro` (redondo, azul `#2563eb`, 56 px, abajo a la derecha) y globo `#sincmsg` encima. Un `fetch` con `X-Notas: 1`; al volver, guarda el resumen, recarga con `?fresco=1` y lo enseña 12 s. Con el botón visible, el pie deja sitio debajo para que no tape su texto.
- **App nativa y Cordova:** no cambian. El botón está fuera de las tarjetas y no se muestra sin el programa local, así que no entra en `android/paridad.json`.
- **Por qué un botón y no sincronizar al abrir:** sincronizar tarda decenas de segundos y llama a la API de Garmin; hacerlo en cada apertura volvería lenta la página y multiplicaría las llamadas. Queda en el backlog por si se quiere después.
- **Alternativa descartada:** que la página llame a Garmin directamente. Obligaría a dar los tokens al navegador.

## Riesgos y datos sensibles

- **Ejecutar programas desde una petición web:** se evita con la lista fija de órdenes, sin argumentos de la petición, y con las mismas defensas de origen que las notas (`Host`, `Origin`, cabecera propia, solo `127.0.0.1`).
- **Datos de salud en la respuesta:** solo pasan los recuentos de la línea de resumen; se comprueba en CA5.
- **Escrituras en Supabase:** son las mismas de siempre de `garmin_sync.py` (upsert, sin duplicar). No se borran actividades.
- **Bloqueo de la página:** la sincronización corre en su propio hilo del servidor; el resto de rutas siguen respondiendo.
- **Pausas de la API de Garmin:** se conservan las de los scripts (regla `python.md`).

## Verificación

- CA1, CA3, CA4: a mano en `http://127.0.0.1:5182` con el navegador integrado (CA4, con `GARMINTOKENS` apuntando a una carpeta vacía).
- CA2, CA5, CA6: `comprobar.py` y `comprobar_navegador.js`, con peticiones de prueba que no llegan a Garmin.
- CA7: `python build_dashboard.py` (salida `dashboard: OK` y `navegador: OK`) y `python comprobar.py docs specs`.
- CA8: revisión de los ficheros y `python docs/generar.py`.

## Registro de cambios de la spec

- 2026-11-29 — creada y aprobada.
- 2026-11-29 — el botón exige `http:` con puerto, porque la APK de Cordova se sirve como `https://localhost` (dentro del CA6). Comprobación nueva `comprobar.py servidor` (T3).
- 2026-11-29 — cerrada.
- 2026-11-29 — a petición del usuario, que no lo encontraba al pie, el botón pasa a ser flotante, redondo y azul, abajo a la derecha (estilo WhatsApp). La comprobación del navegador mira `hidden` y `display`, porque un elemento fijo no tiene `offsetParent`.
