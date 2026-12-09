# Pruebas del frontend (specs 0089 y 0093)

Pruebas de presentación del frontend. No calculan nada de negocio y no abren la base ni Garmin.

## De la web de React (spec 0093)

| Prueba | Qué comprueba |
|---|---|
| `unit/`, `integration/` | Componentes, pestañas, fuentes de datos, errores y empaquetado. `npm run test` |
| `e2e/` | Navegador: diez pestañas, temas, tamaños, escrituras, errores, accesibilidad y fichero sin conexión. `npm run test:e2e` |
| `test_montaje.py`, `test_arquitectura.py` | Compilación solo cuando cambia el código y reglas de `comprobar.py topologia` |
| `test_lanzadores_bat.py` | Los `.bat`, con órdenes de mentira en una carpeta temporal (solo Windows) |
| `test_arranque_real.py` | Arranque con procesos reales en puertos libres: Swagger, defensas, puertos ocupados y cierre |
