---
paths:
  - "ui/**"
  - "frontend/**"
  - "backend/app/cli/generar_dashboard.py"
  - "android/**"
---

# Reglas para la interfaz

- Todo el texto visible va en **español**, incluidas las fechas (`toLocaleDateString('es', …)`).
- **Decimales con coma.** Para mostrar un decimal usa `fN(v, d)` (decimales fijos) o `fR(v)` (valor ya redondeado). Nunca `toFixed` en algo que se ve. `toFixed` solo para coordenadas SVG.
- **Colores de estado** con `var(--ok)`, `var(--warn)`, `var(--bad)` y `var(--neutral)`; nunca un color fijo (spec 0008).
- El dashboard es un único HTML sin internet: no añadas librerías, fuentes ni scripts externos. La pestaña Notas no llama a internet: la página conectada la pide a la API local (`/api/v1/notas`, specs 0042 y 0091) y la que lleva los datos dentro lo explica.
- La página es React y TypeScript (spec 0093): `frontend/src/{app,api,data,features,components}`; la monta `frontend/montaje.py`. Los `.js` de `frontend/src/` y `ensamblar.py` son la web anterior: no se cambian. Formatos con `src/utils/format.ts`. No edites `dashboard.html` ni `frontend/dist/`.
- **Web y APK son el mismo HTML (spec 0032).** `backend/app/cli/generar_dashboard.py` escribe `apk/www/index.html` con `html_apk()`; no hagas cambios solo para la app ni edites ese fichero. Un cambio de interfaz se verifica también en el panel `apk-www`, y se compila con `apk/compilar.ps1` (o el lanzador).
- **App nativa (spec 0033).** La lógica del plan (`dayPlan()`, `steps()`, `nutDay()`) vive en `ui/plan.js`: cámbiala ahí, no en la página, y sin usar el DOM (la ejecuta Node). Las pantallas existen también en Kotlin (`android/`): **un cambio de tarjeta del dashboard se lleva a la app nativa en el mismo cambio** y se anota en `android/paridad.json` (spec 0034); `comprobar.py android` falla si una tarjeta del dashboard no está ahí. Lo que se calcula en JavaScript para pintar va en `ui/*.js` sin DOM (como `ui/plan.js` y `ui/salud.js`), para que la web y la app den los mismos números. Si cambia el formato de `datos.json`, sube `VERSION` en `ui/exportar_app.js` y `VERSION_DATOS` en `Datos.kt`.
- **Única diferencia querida entre las dos apps (spec 0035):** el menú. La nativa lo tiene abajo (Hoy, Agenda, Forma, Actividad y «Más» con Resumen, Plan, Nutrición y Notas); la de Cordova y la web, arriba con ☰. Todo lo demás (secciones, tarjetas, textos y números) tiene que ser igual; no añadas otras diferencias sin que el usuario lo pida.
- Antes de dar un cambio de interfaz por hecho, verifícalo en el navegador: consola sin errores, pestañas con contenido y, en móvil (375 px), sin scroll horizontal.
- Mantén el tema claro y oscuro: usa las variables CSS (`--bg`, `--tx`, `--card`, `--bd`, `--mut`, `--ac`) en lugar de colores fijos.
- Nunca dejes dos declaraciones con el mismo nombre en el `<script>`.
- Los textos que vienen del entrenador (`resumen.py` del backend) se pintan tal cual: no les añadas lógica de negocio en el HTML.
