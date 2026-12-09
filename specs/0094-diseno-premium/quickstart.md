# Guía de validación: Rediseño visual premium de Garmin-Claude

Los comandos de esta guía se ejecutarán durante la implementación aprobada por Claude Code. Usan fixtures sintéticos; no requieren abrir la base local, leer datos reales ni sincronizar Garmin. El capturador visual y sus selectores se adaptarán a React antes de usarlos para las capturas 0094.

## Requisitos

- Windows 11, PowerShell, Node de la versión requerida por `frontend/package.json` y navegador compatible con Playwright.
- `.venv` del repositorio para las comprobaciones Python existentes.
- Fixtures versionados en `frontend/tests/fixtures/`.

## Instalación, calidad y build

Desde la raíz del repositorio:

```powershell
npm --prefix frontend ci
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend run format:check
npm --prefix frontend run test
npm --prefix frontend run build
npm --prefix frontend run test:e2e
```

Esperado: instalación fijada por `package-lock.json`; tipos strict, lint, formato, unitarias, compilación y recorridos de navegador en verde.

## Capturas y aprobación visual de Hoy

Después de adaptar `frontend/tests/visual/capturar.cjs` a React, generar capturas con los fixtures deterministas en:

```powershell
node frontend/tests/visual/capturar.cjs specs/0094-diseno-premium/capturas
```

El capturador de 0094 debe guardar resultados separados por vista, resolución, tema y estado. Debe estabilizar fuentes y ECharts, desactivar animaciones y detectar errores de consola/red y scroll horizontal.

Para el primer punto de aprobación, generar Hoy específicamente en 1672 × 941 y 1920 × 1080, colocar ambas capturas junto a `referencias/hoy-escritorio-oscuro.png` y entregar esa comparación al propietario. No extender el rediseño al resto del producto hasta que conste su aprobación visual.

## Tema, responsive, accesibilidad y offline

```powershell
npm --prefix frontend run test:e2e
npm --prefix frontend run build:offline
npm --prefix frontend run pack:offline -- --salida ../specs/0094-diseno-premium/capturas/dashboard-offline.html
```

Esperado: casos de ambos temas, navegación por teclado, tamaños táctiles, axe-core, estados de datos, archivo `file://` y HTML autocontenido sin peticiones externas. La salida de prueba debe contener solo fixtures sintéticos.

## Rendimiento antes y después

Antes de cambiar archivos de `frontend/`, ejecutar cinco repeticiones de cada flujo del benchmark React con el navegador, equipo, fixtures, viewport móvil 375 × 812 y throttling 4× registrados:

```powershell
node frontend/tests/performance/benchmark.cjs --react --json specs/0094-diseno-premium/evidencias/rendimiento-inicial.json
```

Tras implementar, repetir el mismo comando y guardar el resultado como `rendimiento-final.json`. Comparar medianas, tiempos individuales, tamaño de recursos y memoria con el resultado inicial y con la última medición aceptada en `specs/0093-modernizacion-frontend/evidencias/rendimiento-final.md`. Si hay variación que impida atribuir un cambio al rediseño, repetir la misma tanda antes de concluir.

## Comprobaciones del repositorio

```powershell
.\.venv\Scripts\python.exe comprobar.py specs
```

Esperado: formato de specs, reglas y documentación en verde. Ejecutar la matriz completa `comprobar.py ci` únicamente en un checkout limpio de CI con fixtures: en la copia local puede inspeccionar snapshots generados de clientes nativos, que están fuera del alcance y no deben leerse ni regenerarse. Cualquier comprobación no ejecutada se informa como pendiente y con su motivo; este resultado no sustituye la comparación visual humana ni la aprobación del propietario.

## Límite aprobado para esta spec

No ejecutar `backend/app/cli/generar_dashboard.py`, `comprobar.py android`, compilaciones nativas ni otra verificación que lea datos personales locales o escriba fuera de `frontend/`. El generador lee PostgreSQL local y puede sobrescribir salidas de Cordova, Android y Connect IQ. Validar React y su HTML offline con fixtures sintéticos; registrar como pendientes el generador y las comprobaciones nativas omitidas. Esta excepción fue aprobada por el propietario para la spec 0094 y está incorporada en los principios VI y VII de la constitución 4.0.1.
