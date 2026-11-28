# 0049 — El dashboard lee los datos de Supabase al abrirse (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** funcionalidad
- **Afecta a:** `build_dashboard.py` (se separan el cálculo de los datos y la plantilla), fichero nuevo `datos_dashboard.py`, `notas_local.py` (ruta `api/datos`), `comprobar.py` y `comprobar_navegador.js`, skill `dashboard-al-dia`, lanzadores, README y ARQUITECTURA
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los datos y el plan ya están en Supabase, pero el dashboard los lleva dentro del HTML: cada cambio del plan o de las notas obliga a regenerarlo para verlo.

## Objetivo

Al abrir o recargar el dashboard en el ordenador, se ve lo que hay en Supabase en ese momento, sin generar nada. Las apps del móvil siguen funcionando sin conexión con los datos de la última generación.

## Alcance

**Incluye:**
- `datos_dashboard.py`: una función que lee Supabase y devuelve lo que hoy se incrusta (`D` actividades, `X` detalle y `PL` plan, salud, forma y Resumen de `coach.py`). La usan el programa local y la generación, así que salen los mismos números.
- `notas_local.py` añade `GET api/datos`, con las mismas protecciones que las notas: solo `127.0.0.1`, `Host` y `Origin` propios y cabecera propia.
- Caché en memoria de unos minutos. «Recargar datos» (botón o `?fresco=1`) la ignora.
- Servida por el programa, la página pide `api/datos` al cargar, muestra «Cargando datos…» y después pinta las pestañas como ahora.
- `build_dashboard.py` sigue existiendo para las apps (`apk/www/index.html` y `datos.json`) y como copia sin conexión. Por dentro usa la misma función.
- La hora de «actualizado» pasa a ser la de la lectura de Supabase.
- `Abrir dashboard.bat` se convierte en la forma normal de verlo; `Actualizar dashboard.bat` sincroniza Garmin y abre, y compila las apps.
- Comprobaciones: el navegador sin ventana prueba también la versión servida por el programa.

**No incluye:**
- Un botón «Sincronizar con Garmin» en el dashboard (B1).
- Que las apps del móvil lean Supabase: exigiría una API en internet con inicio de sesión, ya descartada en la spec 0042 (B2).
- Cambiar cómo se ven las pestañas.

## Criterios de aceptación

- [x] CA1 — Un cambio del plan guardado con `plan_bd.py` aparece al recargar el dashboard, sin ejecutar `build_dashboard.py`.
- [x] CA2 — Los datos servidos por `api/datos` son iguales a los que incrusta la generación en el mismo momento.
- [x] CA3 — Sin conexión con Supabase, la página lo dice claramente y no se queda en blanco.
- [x] CA4 — Con la caché llena, la recarga tarda menos de 2 s en el ordenador; la primera carga se mide y se anota.
- [x] CA5 — `api/datos` rechaza otras webs, otros `Host` y peticiones sin la cabecera propia, y no sirve otros ficheros.
- [x] CA6 — La generación sigue produciendo el HTML de la APK y `datos.json`, y `comprobar.py` (dashboard, navegador, apk y android) da OK.
- [x] CA7 — Escritorio, móvil y tema oscuro sin errores ni scroll horizontal, también en la versión servida.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Hoy los datos van en tres bloques `<script type="application/json">` (`dj`, `xj` y `pj`) que se leen al empezar. Con el programa, esos bloques van vacíos y el código espera a `api/datos` antes de pintar; con la generación, se rellenan como ahora. Así el mismo HTML vale para las dos cosas.
- El programa sigue siendo uno solo (`notas_local.py`), en el mismo puerto.
- **Alternativa descartada:** que el navegador consulte Supabase directamente. Pondría en el HTML una clave con acceso a datos de salud.
- **Alternativa descartada:** un servidor en internet. No hace falta para usarlo en el ordenador y abre los datos a la red.

## Riesgos y datos sensibles

- Es un cambio grande en `build_dashboard.py`, que hoy hace todo de arriba abajo. Se comprueba con CA2 comparando la salida antes y después.
- Cada lectura completa descarga varias decenas de MB de Supabase; la caché lo limita.
- Abrir `dashboard.html` suelto mostrará los datos de la última generación, no los actuales.
- No se registra el contenido de las peticiones ni de las respuestas.

## Verificación

- CA1: cambio de prueba en el plan, recarga y vuelta al valor anterior.
- CA2: comparación de `api/datos` con los bloques del HTML generado.
- CA3–CA5: conexión errónea, tiempos medidos y peticiones ajenas con `curl`.
- CA6–CA7: `comprobar.py` y revisión en el navegador.

## Registro de cambios de la spec

- 2026-11-28 — creada en borrador. Parte del código de la spec 0048, todavía sin mezclar en `main`.
- 2026-11-28 — aprobada por el usuario.
- 2026-11-28 — cambios de diseño, con el mismo alcance y los mismos criterios: (1) el programa no carga los datos con `fetch` desde la página, sino que devuelve la página ya rellena con los datos del momento, con la misma plantilla; así no cambia el código de las pestañas y la página nunca está a medio cargar. (2) La caché no caduca por tiempo: se recalcula cuando cambia la huella de las tablas o el día, de modo que un cambio se ve al recargar. (3) La comprobación en el navegador sin ventana sigue haciéndose sobre el HTML generado; la página servida sale de la misma función y se comprobó a mano y con CA2.
- 2026-11-28 — cerrada: criterios verificados y backlog revisado.
