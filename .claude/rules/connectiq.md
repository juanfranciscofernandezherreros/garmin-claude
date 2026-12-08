---
paths:
  - "connectiq/**"
---

# Reglas para la app del reloj (Connect IQ, spec 0059)

- **Monkey C, Forerunner 255** (`fr255` y `fr255m` en `manifest.xml`). Otro reloj es una spec nueva: hay que probar su pantalla.
- **Todo el texto en español.** Los números llegan ya formateados con coma desde `datos_reloj()` de `generar_dashboard.py`; en el reloj no se formatean decimales.
- **El reloj no calcula nada del plan.** Los datos salen de `datos.json` de la app nativa (misma lógica que el dashboard, `ui/plan.js` y `resumen.py`) recortados por `datos_reloj()`. Si falta un dato, se añade allí, no en Monkey C. Los textos de `resumen.py` se pintan tal cual.
- **Sin red ni permisos.** Nada de `Toybox.Communications`, `makeWebRequest`, `ActivityRecording` ni `Fit`, y `<iq:permissions/>` vacío: `comprobar.py connectiq` lo rechaza. La app no escribe nada en Garmin Connect. Los entrenamientos nativos de Garmin van por `scripts/entrenamientos/`, con confirmación (backlog 0059/B5).
- **Datos fuera de git.** `connectiq/resources/jsonData/` lleva el plan y datos de salud; `connectiq/bin/`, `*.prg`, `*.der` y `*.pem` tampoco se suben. Sin peso ni actividades en esos JSON. La clave de desarrollador vive en `%USERPROFILE%\.connectiq\`, nunca en el repositorio.
- **Memoria.** La vista rápida (`(:glance)`) solo carga `hoy.json`; cada semana es un fichero aparte (`sem0`…`sem4`). Ningún JSON pasa de `RELOJ_MAX_BYTES` (`comprobar.py`). Si añades datos, mide la memoria en el simulador (*File → View Memory*).
- **Sin nulos en los JSON**: la app comprueba si una clave existe. `datos_reloj()` las quita.
- **Compilar solo cuando el usuario lo pida**, con `connectiq/compilar.ps1`; ni `Actualizar dashboard.bat` ni la skill `dashboard-al-dia` compilan el reloj.
