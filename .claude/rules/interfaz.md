---
paths:
  - "ui/**"
  - "build_dashboard.py"
---

# Reglas para la interfaz

- Todo el texto visible va en **español**, incluidas las fechas (`toLocaleDateString('es', …)`).
- **Decimales con coma.** Para mostrar un decimal usa `fN(v, d)` (decimales fijos) o `fR(v)` (valor ya redondeado). Nunca `toFixed` en algo que se ve. `toFixed` solo para coordenadas SVG.
- **Colores de estado** con `var(--ok)`, `var(--warn)`, `var(--bad)` y `var(--neutral)`; nunca un color fijo (spec 0008).
- El dashboard es un único HTML sin internet: no añadas librerías, fuentes ni scripts externos.
- `ui/mobile.css` y `ui/mobile.js` se incrustan en el HTML en cada generación. No los edites directamente en `dashboard.html`.
- Antes de dar un cambio de interfaz por hecho, verifícalo con el skill `verificar-dashboard`: consola sin errores, pestañas con contenido y, en móvil (375 px), sin scroll horizontal.
- Mantén el tema claro y oscuro: usa las variables CSS (`--bg`, `--tx`, `--card`, `--bd`, `--mut`, `--ac`) en lugar de colores fijos.
- Nunca dejes dos declaraciones con el mismo nombre en el `<script>`.
- Los textos que vienen de `coach.py` se pintan tal cual: no les añadas lógica de negocio en el HTML.
