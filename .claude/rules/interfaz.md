---
paths:
  - "ui/**"
  - "frontend/**"
---

# Reglas para la interfaz

- Todo el texto visible va en **español**, incluidas las fechas (`toLocaleDateString('es', …)`).
- **Decimales con coma.** Para mostrar un decimal usa los formatos de `frontend/src/utils/format.ts`. Nunca `toFixed` en algo que se ve. `toFixed` solo para coordenadas SVG.
- **Colores de estado** con las variables del tema (`--ok`, `--warn`, `--bad`, `--neutral`); nunca un color fijo (spec 0008).
- La interfaz es **una sola**: React y TypeScript conectado a la API local (specs 0093 y 0095): `frontend/src/{app,api,data,features,components}`; la monta `frontend/montaje.py`. No hay HTML autocontenido, ni APK, ni app nativa, ni modo sin conexión, ni datos incrustados: si la API no responde, se enseña el error. Sin librerías, fuentes ni scripts externos; las notas y las comidas solo pasan por `/api/v1/` (specs 0042 y 0091). No edites `frontend/dist/`.
- Los cálculos de producto son del backend: React solo pinta. `ui/*.js`, sin DOM, solo queda como referencia de las pruebas de equivalencia (`backend/tests/golden`) y de `comprobar.py`; no se usa en ninguna interfaz.
- Antes de dar un cambio de interfaz por hecho, verifícalo en el navegador: consola sin errores, pestañas con contenido y, en móvil (375 px), sin scroll horizontal. Además `npm run typecheck`, `lint`, `test` y `test:e2e` en `frontend/`.
- Mantén el tema claro y oscuro: usa las variables del tema en lugar de colores fijos.
- Los textos que vienen del entrenador (`resumen.py` del backend) se pintan tal cual: no les añadas lógica de negocio en la web.
