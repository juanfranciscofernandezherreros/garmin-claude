# 0065 — Pestaña Artículos (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad y datos
- **Afecta a:** pestaña nueva, `ui/articulos.js`, `build_dashboard.py`, textos del plan en Supabase, validación y coherencia, app nativa (paridad), documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Las explicaciones del entrenador sobre el plan se quedan en el chat y no se pueden volver a leer en el dashboard.

## Objetivo

Una pestaña «Artículos» donde leer esas explicaciones, empezando por «Los cuatro entrenamientos clave».

## Alcance

**Incluye:**
- Pestaña **Artículos**, después de Plan: lista de artículos y lectura de cada uno.
- Primer artículo, **«Los cuatro entrenamientos clave»**: Z2, umbral, VO2máx y velocidad (en qué consiste, intensidad y cuándo aparece), el reparto entre semana A y B, los test VAM y la regla del club.
- Las fechas de «cuándo aparece» salen del calendario: si el plan cambia, el artículo cambia.
- Web y APK; en el dashboard del ordenador y en el fichero suelto.

**No incluye:**
- Escribir o editar artículos desde el dashboard: se piden en el chat.
- Imágenes y enlaces externos.
- La app nativa (queda en el backlog).

## Criterios de aceptación

- [x] CA1 — La pestaña Artículos enseña la lista y, al pulsar un artículo, se lee entero y se puede volver.
- [x] CA2 — El artículo explica los cuatro entrenamientos, la semana A y B, los test VAM y la regla del club.
- [x] CA3 — Las fechas de cada entrenamiento coinciden con el calendario; al cambiar un día en una copia del plan, cambian solas.
- [x] CA4 — Añadir otro artículo no requiere tocar código. `comprobar.py plan` rechaza un artículo mal formado y `coherencia` también revisa sus textos.
- [x] CA5 — Escritorio y 375 px, claro y oscuro: sin errores de consola ni scroll horizontal (las tablas se leen bien en el móvil). `comprobar.py` en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Los artículos viven en el plan, en `textos.articulos`: cada uno con `id`, `titulo`, `fecha`, `resumen` y `bloques` (apartado, párrafo, lista, tabla o «fechas»). Un bloque «fechas» dice qué buscar en los títulos de los días y el dashboard pone las fechas.
- Admiten los huecos del objetivo (`{objetivo_media}`, `{ritmo_media}`), como el resto de textos.
- `ui/articulos.js` prepara el contenido sin DOM; `build_dashboard.py` lo pinta, siempre como texto escapado.
- La parte es opcional: sin artículos, la pestaña lo dice.
- Descartado: escribir el artículo en el código (cada artículo nuevo sería un cambio de programa) y meterlo en Plan (esa pestaña ya es larga).

## Riesgos y datos sensibles

- Los artículos hablan del plan; no llevan peso ni datos de salud, y su texto no va a git: está en Supabase.
- Una décima pestaña: se comprueba que el menú sigue cabiendo en escritorio y en el móvil.

## Verificación

- Navegador: lista, lectura y vuelta; fechas contrastadas con el calendario.
- Copias del plan en memoria con un artículo mal formado y con un día cambiado.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario, implementada y verificada. Con diez pestañas, el menú se pliega por debajo de 1100 px.
