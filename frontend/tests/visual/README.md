# Referencia visual previa a la migración (spec 0093, T004)

La web conectada **de hoy** (Vanilla) pintando los fixtures inventados de `frontend/tests/fixtures/completo/`. Es con lo que se compara la interfaz React. No hay ningún dato real.

## Cómo se repite

Con Node 22 o superior y Edge o Chrome, sin dependencias, desde la raíz:

```powershell
node frontend\tests\visual\capturar.cjs
```

Escribe en `referencias/` (o en la carpeta que se le dé). `PYTHON` cambia el intérprete (por defecto, el de `.venv`) y `GARMIN_PRUEBA_BASE` los puertos (por defecto 5280–5282, para no chocar con el dashboard abierto). Termina en `visual: OK` si no hay errores de consola ni scroll horizontal en las diez pestañas.

Condiciones fijas: hoy 2026-12-08 10:30, zona Europe/Madrid, idioma es-ES, sin animaciones, escala 1. En el equipo de la captura inicial (Edge 158, Windows 11) dos ejecuciones seguidas de las capturas en claro y de las pestañas dieron ficheros idénticos byte a byte (no repetido tras añadir las secundarias en oscuro); otro navegador u otro sistema puede cambiar el dibujo de las letras.

## Catálogo

Nombre de cada fichero: `<vista>-<tamaño>-<tema>.webp`. Tamaños: `movil` (375 px), `tableta` (768 px) y `escritorio` (1280 px).

| Vista | Tamaños | Temas | Qué se ve |
|---|---|---|---|
| `hoy`, `resumen`, `agenda`, `forma`, `actividad`, `plan`, `articulos`, `nutricion`, `notas`, `peso` | los tres | claro y oscuro | Las diez pestañas enteras, con sus tablas, calendarios y gráficas |
| `detalle-actividad` | los tres | claro y oscuro | Ficha de una carrera: cifras, clima, zonas, series de FC y ritmo y vueltas |
| `detalle-sin-series` | los tres | claro y oscuro | Ficha de una actividad sin detalle |
| `ficha-sesion` | los tres | claro y oscuro | Ficha de un día del plan |
| `articulo` | los tres | claro y oscuro | Lectura de un artículo |
| `comparar-seleccion`, `comparacion` | los tres | claro y oscuro | Elegir dos actividades y el resultado de la API |
| `nota-edicion`, `comida-edicion` | los tres | claro y oscuro | Formularios de alta y edición |
| `menu-abierto` | móvil y tableta | claro y oscuro | Menú desplegado |
| `base-no-disponible` | los tres | claro y oscuro | La base no responde |

## Lo que no cubre

- Los datos inventados no tienen series de fuerza, cadencia, potencia ni altitud: esas tablas y gráficas no salen.
- No hay capturas de mensajes de validación, de la confirmación de borrado (es la del navegador), de la sincronización en curso ni de los datos mínimos (`minimo/`).

## Fallo conocido de la web de hoy (0093/P6)

En la página conectada la ficha de una carrera con serie de ritmo no se abre: `detalle.js` lee `V.sp` y `/api/v1/vistas` lo da en `V.s.sp`. Para `detalle-actividad`, el guion copia ese valor en la página antes de abrirla, como hace `vistas_service.para_pagina` en la página con los datos dentro. La interfaz React no tiene que reproducir el fallo.
