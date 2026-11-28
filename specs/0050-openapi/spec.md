# 0050 — Descripción OpenAPI y Swagger del programa local (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** documentación
- **Afecta a:** fichero nuevo `docs/openapi.json`, `notas_local.py` (rutas `/api/docs` y `/api/openapi.json`), carpeta nueva `ui/vendor/swagger-ui/`, `comprobar.py`, regla `privacidad.md`, README y ARQUITECTURA
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El programa local (`notas_local.py`) ya tiene una pequeña API (`api/datos` y `api/notas`), pero solo está descrita en el código. No hay forma de ver de un vistazo qué rutas hay, qué piden y qué devuelven, ni de probarlas sin `curl`.

## Objetivo

Hay una descripción OpenAPI 3.1 de la API y una página Swagger en `http://127.0.0.1:5182/api/docs` para leerla y probar las rutas desde el navegador.

## Alcance

**Incluye:**
- `docs/openapi.json` (OpenAPI 3.1, en JSON para no añadir dependencias) con todas las rutas que existen:
  - `GET /` y `GET /dashboard.html`: la página con los datos del momento (`?fresco=1`); 503 con página de error.
  - `GET /api/datos`: `D`, `X`, `PL` y `leido`, descritos por arriba (sin detallar cada campo de Garmin).
  - `GET /api/notas`, `POST /api/notas`, `PATCH /api/notas/{id}` y `DELETE /api/notas/{id}`, con el esquema `Nota` (`id`, `fecha`, `texto`) y el límite de 2000 caracteres.
  - La cabecera obligatoria `X-Notas: 1`, las respuestas 400, 403, 404, 405, 500 y 503 con el esquema `Error`, y el servidor `http://127.0.0.1:5182`.
  - Ejemplos inventados, nunca datos reales.
- `notas_local.py` sirve `GET /api/openapi.json` y `GET /api/docs` (Swagger UI), con las mismas protecciones de `Host` y `Origin`. Swagger UI envía la cabecera `X-Notas: 1` en las pruebas.
- Swagger UI se guarda en `ui/vendor/swagger-ui/` (solo `swagger-ui-bundle.js` y `swagger-ui.css`, versión fija), porque las reglas no permiten cargar nada de internet. Se descarga una vez del paquete oficial de npm, con su licencia.
- `comprobar.py docs`: falla si las rutas de `docs/openapi.json` no coinciden con las que atiende `notas_local.py`.
- La regla `privacidad.md` se amplía: el programa también sirve `api/docs` y `api/openapi.json`.

**No incluye:**
- Abrir la API a la red o a las apps del móvil (0049/B2).
- Describir campo a campo los datos de Garmin dentro de `D` y `X`: son muchos y cambian con Garmin (B1).
- Generar la descripción a partir del código.

## Criterios de aceptación

- [x] CA1 — `docs/openapi.json` es OpenAPI 3.1 válido y describe todas las rutas, métodos, cabeceras y respuestas de `notas_local.py`.
- [x] CA2 — `http://127.0.0.1:5182/api/docs` muestra Swagger UI sin pedir nada a internet (pestaña de red) y sin errores en la consola.
- [x] CA3 — Desde Swagger se puede listar, crear, cambiar y borrar una nota de prueba, y pedir `api/datos`.
- [x] CA4 — `api/docs` y `api/openapi.json` rechazan otro `Host` u otro origen (403), y el programa sigue sin servir otros ficheros (`.env` y el código: 404).
- [x] CA5 — `comprobar.py docs` falla si se quita una ruta de `openapi.json` y da OK con todas.
- [x] CA6 — La página de Swagger se lee bien a 375 px, sin scroll horizontal.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- La descripción se escribe a mano en `docs/openapi.json`. `notas_local.py` la lee del disco y la sirve tal cual en `api/openapi.json`.
- `api/docs` devuelve una página mínima que carga los dos ficheros de `ui/vendor/swagger-ui/` desde el propio programa (`/api/docs/swagger-ui-bundle.js` y `/api/docs/swagger-ui.css`). Son rutas fijas, sin leer nombres de la petición, para que no se pueda pedir otro fichero.
- Swagger UI usa `requestInterceptor` para añadir `X-Notas: 1`.
- **Alternativa descartada:** cargar Swagger UI desde un CDN. Las reglas no permiten recursos externos y avisaría a un tercero de cada visita.
- **Alternativa descartada:** solo el fichero, sin página. Se puede abrir en editor.swagger.io, pero eso sube la descripción a una web ajena; queda como opción si no se quiere la página.

## Riesgos y datos sensibles

- Swagger permite borrar notas reales con un clic: la página lo avisa arriba y la prueba de CA3 usa una nota creada para la ocasión.
- `api/datos` devuelve datos de salud: Swagger los muestra en pantalla, igual que el dashboard, y no se guardan en ningún sitio.
- Descargar Swagger UI es traer código de fuera: se usa una versión fija del paquete oficial y se anota su versión y su huella SHA-256.

## Verificación

- CA1: validación con un validador de OpenAPI ejecutado una vez, sin añadirlo al proyecto, y revisión ruta a ruta.
- CA2, CA3 y CA6: navegador, escritorio y móvil.
- CA4: peticiones ajenas con `curl`.
- CA5: `comprobar.py docs` con y sin una ruta.

## Registro de cambios de la spec

- 2026-11-28 — creada en borrador.
- 2026-11-28 — aprobada por el usuario.
- 2026-11-28 — ajustes de diseño, con el mismo alcance: (1) `api/openapi.json` sirve como servidor la dirección por la que se ha pedido (ya comprobada), para que Swagger no haga peticiones a otro origen si se abre con `localhost`; el fichero guarda `http://127.0.0.1:5182`. (2) La cabecera `X-Notas` lleva `1` por defecto en la descripción, para que Swagger la rellene sola. (3) Se guardan también `NOTICE` y un `README.md` con la versión y las huellas; a `swagger-ui.css` se le quita la línea del `.map`.
- 2026-11-28 — cerrada: criterios verificados y backlog revisado.
