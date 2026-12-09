# Validación sintética de la retirada — spec 0095

Este guion define la validación para Claude tras aprobar el plan. No usa Garmin real, `.env`, `.garmin_tokens`, PostgreSQL real ni datos deportivos personales. Utiliza únicamente fixtures deterministas del repositorio. Los comandos concretos se ajustarán si la implementación retira los actuales puntos de entrada.

## Prerrequisitos

- Windows 11, checkout limpio de la rama 0095 y hooks `.githooks` activos.
- `.venv` del proyecto y Node indicado por `frontend/.nvmrc`.
- Las pruebas y smoke deben sustituir repositorios/servicios por fixtures; no conectar a la base local real.

## Escenario A: API conectada

1. Ejecutar pruebas de backend unitarias y de integración de `/api/v1/dashboard` y `/api/v1/vistas` con fixtures.
2. Verificar que la proyección de vistas produce el contrato esperado y que la versión, fecha de generación, datos parciales y errores conservan semántica.
3. Verificar health y documento OpenAPI en una app FastAPI construida con dependencias falsas.
4. Verificar que Swagger carga el bundle/CSS local; el navegador no solicita recursos CDN.

**Esperado**: endpoints y OpenAPI operativos; no se generan ficheros HTML ni snapshots.

## Escenario B: React sin modo offline

Desde `frontend/`:

```powershell
npm ci --no-fund
npm run api:check
npm run typecheck
npm run lint
npm run format:check
npm run test
npm run build
npm run test:e2e
```

Los tests Playwright deben usar fixtures mock de API, visitar las diez rutas, comprobar tema claro/oscuro y estados de carga/vacío/error, y verificar que no hay imports ni solicitudes de snapshots o HTML autocontenido. Comprobar navegación y accesibilidad axe; no usar `file://` como ruta de producto.

**Esperado**: build conectado y suites pasan; deshabilitar FastAPI muestra el error existente y no usa fuente de datos alternativa.

## Escenario C: sincronización simulada

1. Ejecutar las pruebas unitarias de sync con cliente Garmin falso y repositorio Postgres sustituido.
2. Ejecutar el flujo diario con procesos externos interceptados.
3. Inspeccionar artefactos de salida en directorio temporal sintético.

**Esperado**: se prueban login/sync/details sin red ni credenciales; no se invoca generador HTML, empaquetador APK/Android/reloj ni se escribe un snapshot de distribución.

## Escenario D: búsqueda y topología

1. Ejecutar `comprobar.py ci`, `comprobar.py specs`, `comprobar.py docs`, `comprobar.py reglas`, `comprobar.py git`, topología y contrato.
2. Buscar en archivos operativos los términos y rutas de `inventario-candidatos.txt`; clasificar los hits restantes como historia SDD, Garmin Connect preservado, Swagger, fixtures compartidos o error.
3. Comparar árbol objetivo con `apk/`, `android/`, `connectiq/` y archivos offline retirados ausentes.
4. Ejecutar workflow de CI del PR en GitHub con dependencias/fixtures sintéticos.

**Esperado**: cero dependencias, comandos, imports o documentación vigente de los productos retirados; Garmin Connect y React conectado preservados; CI verde.

## Limitación de validación

El plan no autoriza abrir la PostgreSQL real ni hacer sincronización real. La comprobación de extremo a extremo con la cuenta del propietario queda fuera del alcance de esta fase y no se declarará superada.
