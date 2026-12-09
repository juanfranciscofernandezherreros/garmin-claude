# Sin conexión (spec 0093, US4)

**Fecha**: 2026-12-09 · Edge, 375 px, datos inventados. Repetir (tras `npm run build:offline`):

```powershell
$env:GARMIN_EVIDENCIA = '..\specs\0093-modernizacion-frontend\evidencias'; npx playwright test offline-file
```

La prueba `frontend/tests/e2e/offline-file.spec.ts` abre el HTML con `file://` y la red cortada. Registro de la ejecución:

```json
{"errores":[],"peticionesAjenas":[],"pestanas":10}
```

Comprobado: las diez pestañas sin desbordamiento, la fecha de los datos, gráficas dibujadas en Forma, Notas con «Requiere conexión» y sin botón de añadir, comparación de actividades desactivada y sin botón de sincronizar.

![Pestaña Hoy sin conexión](offline-us4-movil.png)

No comprobado: la APK en un móvil (WebView real).
