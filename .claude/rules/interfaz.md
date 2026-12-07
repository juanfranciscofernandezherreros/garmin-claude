---
paths:
  - "ui/**"
  - "build_dashboard.py"
  - "android/**"
---

# Reglas para la interfaz

- Todo el texto visible va en **español**, incluidas las fechas (`toLocaleDateString('es', …)`).
- **Decimales con coma.** Para mostrar un decimal usa `fN(v, d)` (decimales fijos) o `fR(v)` (valor ya redondeado). Nunca `toFixed` en algo que se ve. `toFixed` solo para coordenadas SVG.
- **Colores de estado** con `var(--ok)`, `var(--warn)`, `var(--bad)` y `var(--neutral)`; nunca un color fijo (spec 0008).
- El dashboard es un único HTML sin internet: no añadas librerías, fuentes ni scripts externos. La pestaña Notas no llama a internet: pide `api/notas` a `notas_local.py` (spec 0042) y, donde no está, lo explica.
- `ui/mobile.css` y `ui/mobile.js` se incrustan en el HTML en cada generación. No los edites directamente en `dashboard.html`.
- **Web y APK son el mismo HTML (spec 0032).** `build_dashboard.py` escribe `apk/www/index.html` con `html_apk()`; no hagas cambios solo para la app ni edites ese fichero. Un cambio de interfaz se verifica también en el panel `apk-www`, y se compila con `apk/compilar.ps1` (o el lanzador).
- **App nativa (spec 0033).** La lógica del plan (`dayPlan()`, `steps()`, `nutDay()`) vive en `ui/plan.js`: cámbiala ahí, no en `build_dashboard.py`, y sin usar el DOM (la ejecuta Node). Las pantallas existen también en Kotlin (`android/`): **un cambio de tarjeta del dashboard se lleva a la app nativa en el mismo cambio** y se anota en `android/paridad.json` (spec 0034); `comprobar.py android` falla si una tarjeta del dashboard no está ahí. Lo que se calcula en JavaScript para pintar va en `ui/*.js` sin DOM (como `ui/plan.js` y `ui/salud.js`), para que la web y la app den los mismos números. Si cambia el formato de `datos.json`, sube `VERSION` en `ui/exportar_app.js` y `VERSION_DATOS` en `Datos.kt`.
- **Menú (specs 0035 y 0087):** en la web y la de Cordova, hasta 860 px, barra inferior con Hoy, Agenda, Plan, Resumen y «Más» (Forma, Actividad, Artículos, Nutrición, Notas y Peso) y el nombre de la pestaña abierta en la cabecera; entre 861 y 1099 px, ☰; desde 1100 px, las pestañas arriba. La nativa sigue con su barra inferior (Hoy, Agenda, Forma, Actividad y «Más») hasta que se alinee (pendiente 0087/P6). Es la única diferencia querida entre las apps: todo lo demás (secciones, tarjetas, textos y números) tiene que ser igual; no añadas otras sin que el usuario lo pida.
- Antes de dar un cambio de interfaz por hecho, verifícalo en el navegador: consola sin errores, pestañas con contenido y, en móvil (375 px), sin scroll horizontal.
- Mantén el tema claro y oscuro: usa las variables CSS (`--bg`, `--tx`, `--card`, `--bd`, `--mut`, `--ac`) en lugar de colores fijos.
- Nunca dejes dos declaraciones con el mismo nombre en el `<script>`.
- Los textos que vienen de `coach.py` se pintan tal cual: no les añadas lógica de negocio en el HTML.
