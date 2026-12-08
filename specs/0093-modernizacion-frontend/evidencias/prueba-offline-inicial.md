# Prueba del HTML sin conexión (T015)

Fecha: 2026-12-08. Datos inventados (`frontend/tests/fixtures/completo`). Edge, abriendo el fichero con `file://`.

## Cómo se genera

```
cd frontend
npm run build:offline
npm run pack:offline -- --snapshot RUTA.json --salida RUTA.html
```

- `vite build --mode offline`: un único script clásico (IIFE) y una hoja de estilos.
- `scripts/pack-offline.mjs`: los mete en el HTML junto al snapshot (`{"dashboard", "vistas"}`), escapando `</script>`,
  `<!--` y `<` en el JSON, y añade una CSP con `default-src 'none'` y `connect-src 'none'`.

## Resultado

- Tamaño con los fixtures: 1143 KiB (script 1050 KiB, 343 KiB comprimido; estilos 22 KiB).
- Rutas con `#`: las diez pestañas se abren desde `file://`.
- A 375 px, sin desplazamiento horizontal. Cero errores de consola y cero peticiones fuera del fichero.
- Notas, comidas y comparación muestran «Requiere conexión»; no hay botón de sincronizar.
- Prueba repetible: `frontend/tests/e2e/offline-file.spec.ts` (`npx playwright test offline-file`).

## Límites

- Todo el código va en un solo fichero: no hay carga diferida sin conexión.
- Medido solo en Edge de escritorio; no en el WebView de Android.
- El generador del dashboard (`generar_dashboard.py`) **todavía no usa este paquete**.
