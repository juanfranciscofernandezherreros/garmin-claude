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
- El dashboard es un único HTML sin internet: no añadas librerías, fuentes ni scripts externos.
- `ui/mobile.css` y `ui/mobile.js` se incrustan en el HTML en cada generación. No los edites directamente en `dashboard.html`.
- **Web y APK son el mismo HTML (spec 0032).** `build_dashboard.py` escribe `apk/www/index.html` con `html_apk()`; no hagas cambios solo para la app ni edites ese fichero. Un cambio de interfaz se verifica también en el panel `apk-www`, y se compila con `apk/compilar.ps1` (o el lanzador).
- **App nativa (spec 0033).** La lógica del plan (`dayPlan()`, `steps()`, `nutDay()`) vive en `ui/plan.js`: cámbiala ahí, no en `build_dashboard.py`, y sin usar el DOM (la ejecuta Node). Las pantallas Hoy, Agenda y Plan existen también en Kotlin (`android/`): un cambio en ellas se lleva a la app nativa o se apunta en el backlog de la 0033. Si cambia el formato de `datos.json`, sube `VERSION` en `ui/exportar_app.js` y `VERSION_DATOS` en `Datos.kt`.
- Antes de dar un cambio de interfaz por hecho, verifícalo con el skill `verificar-dashboard`: consola sin errores, pestañas con contenido y, en móvil (375 px), sin scroll horizontal.
- Mantén el tema claro y oscuro: usa las variables CSS (`--bg`, `--tx`, `--card`, `--bd`, `--mut`, `--ac`) en lugar de colores fijos.
- Nunca dejes dos declaraciones con el mismo nombre en el `<script>`.
- Los textos que vienen de `coach.py` se pintan tal cual: no les añadas lógica de negocio en el HTML.
