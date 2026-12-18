# Pruebas del frontend (specs 0089 y 0093)

Pruebas de presentación del frontend. No calculan nada de negocio y no abren la base ni Garmin.

## De la web de React (spec 0093)

| Prueba | Qué comprueba |
|---|---|
| `unit/`, `integration/` | Componentes, pestañas, fuentes de datos, errores y empaquetado. `npm run test` |
| `e2e/` | Navegador: diez pestañas, temas, tamaños, escrituras, errores, accesibilidad y fichero sin conexión. `npm run test:e2e` |
| `test_montaje.py`, `test_arquitectura.py` | Compilación solo cuando cambia el código y reglas de `comprobar.py topologia` |
| `test_lanzadores.py` | Los lanzadores en Python (spec 0108), con órdenes de mentira en una carpeta temporal |
| `test_arranque_real.py` | Arranque con procesos reales en puertos libres: Swagger, defensas, puertos ocupados y cierre |

## Del diseño premium (spec 0094)

- `visual/capturar-react.mjs`: capturas de las diez pestañas con los fixtures inventados, en nueve tamaños (1672×941, 1920×1080, 1440×900, 1280×800, 1024×768, 768×1024, 390×844, 375×812 y 360×800) y dos temas. Necesita `npm run build` antes; sale con error si hay errores de consola o scroll horizontal. Opciones `--tamanos=`, `--temas=` y `--pestanas=`; por defecto escribe en `specs/0094-diseno-premium/capturas/` (solo las de Hoy están en git por su tamaño).
- `unit/features/hoy/hoy.test.tsx`: los seis indicadores, la semana actual, la competición y «Sin datos» con datos mínimos.
- `performance/benchmark.cjs` se repite igual para comparar con `evidencias/rendimiento-inicial.json`.
