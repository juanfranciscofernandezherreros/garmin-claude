# Informe final de verificación — spec 0095

Fecha: 2026-12-09. Rama `refactor/0095-eliminar-aplicaciones-antiguas`. Ninguna prueba usó la base real, `.env`, `.garmin_tokens`, `data/` ni Garmin Connect; todo con datos inventados.

## Comprobaciones ejecutadas

| Comprobación | Comando | Resultado |
|---|---|---|
| Matriz de CI | `comprobar.py ci` (Python 3.14 del entorno principal) | OK, 19/19 obligatorias; omitidas con motivo: `regresion` (necesita navegador y puertos 5180–5182) y `plan` (lee la base) |
| Guarda de lo retirado | `comprobar.py retirado` | OK (1049 ficheros versionados, 451 revisados) |
| Specs, reglas, docs, git | `comprobar.py specs`, `reglas`, `docs`, `git` | OK |
| Topología y contrato | `comprobar.py topologia`, `contrato` | OK; `docs/openapi-v1.json` sin cambios |
| Backend | suite de `backend/tests` desde `comprobar.py ci` | OK, 215 pruebas (unit, integración, contrato, golden y cálculos) |
| Frontend: tipos, lint, pruebas, build | `npm run typecheck`, `lint`, `test`, `build` | OK; Vitest 14 ficheros, 91 pruebas |
| Frontend: formato | `prettier --end-of-line auto --check src tests *.ts *.js` | OK. Con `npm run format:check` a secas, Prettier avisa de finales de línea CRLF en esta copia de Windows (autocrlf); no es del cambio |
| Frontend: e2e | `npm run test:e2e` (Playwright con fixtures) | OK, 43 pruebas: diez pestañas a 1280 px en tema claro y oscuro, tema, accesibilidad, errores y estados |

## Hallazgo durante la verificación

La expresión de `TERMINOS_RETIRADOS` llevaba un carácter de control (`\x08`) tras `monkey\s?c`, así que «Monkey C» no se detectaba. Lo encontró `test_retirado.py`; corregido en `fix(0095)` y la guarda sigue en OK.

## Navegador (T033)

No se abrió el dashboard del usuario ni se sincronizó Garmin. La API real necesita la base local, que esta tarea no debe leer, así que la revisión de las diez pestañas, el responsive, el tema y la consola sin errores se hizo con Playwright sobre fixtures (43 pruebas, arriba). Swagger local lo cubren las pruebas de contrato del backend (documentación servida desde `backend/app/api/vendor/swagger-ui/` y `openapi.json` idéntico al de antes). **No verificado:** revisión visual manual con la API real; queda para el propietario al abrir `Abrir dashboard.bat` tras el «pásalo».

## Equivalencia de las vistas

La proyección de vistas (`proyeccion_vistas.py`) da el mismo resultado que la implementación anterior sobre las mismas entradas inventadas (`evidencias/baseline.md`); el hash de OpenAPI es el anterior.

## Coincidencias residuales

Los términos retirados solo aparecen en lo exento a propósito: `specs/`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/historial.json`, la guarda (`comprobar.py` y sus pruebas), la constitución y los módulos que los citan para explicar la retirada (`dashboard_al_dia.py`, `proyeccion_vistas.py`, `instantanea.py`, `test_architecture.py`, `test_lanzadores_bat.py`). Los `ui/*.js` se conservan como referencia de las pruebas de equivalencia, con una cabecera que lo dice.

## Pendiente para cerrar (T035)

Auditoría independiente de Codex y aprobación del propietario; después `docs/criterios.md` (SC-001 a SC-008), `docs/fuente/historial.json`, regenerar la documentación y marcar la spec `cerrada`. Sin push, PR ni merge sin el «pásalo».

## Correcciones tras la primera auditoría (A-01, A-02 y A-03)

| Hallazgo | Corrección |
|---|---|
| A-01 | `ARQUITECTURA.md` y `docs/fuente/cuerpo.html` describen ya la arquitectura conectada: fuera las filas de ficheros inexistentes (`ui/notas.js`, `ui/comidas.js`, `ui/NotasPantalla.kt`, `mobile.css`, `mobile.js`), los formatos de `datos.json`, la APK, la app nativa, el flujo que escribía `dashboard.html` y los modos `dashboard` y `navegador`. Las §7 y §8 siguen marcadas como historia. `docs/ingenieria-inversa.html` regenerado. |
| A-02 | `RUTAS_RETIRADAS` ya no prohíbe `android/` entero: bloquea solo la app Kotlin retirada (`android/app/src/main/java/com/misentrenamientos/`, `android/app/src/main/assets/`, `android/paridad.json`, `android/compilar.ps1`, `android/dist/`) y su identidad (`misentrenamientos.nativa`, `GarminAPK`, `Entrenamientos.apk`). Pruebas nuevas en `test_retirado.py`: una estructura Android futura (Gradle, `AndroidManifest.xml`, otro paquete) pasa y la app Kotlin retirada no. |
| A-03 | `comprobar.py coherencia` usa `backend/app/domain/calculations/coherencia.py` con el plan sintético, sin Node. Se retira `ui/comprobar_coherencia.js`; la regla `coherencia.md` y la matriz lo reflejan. Prueba nueva: `backend/tests/unit/test_comprobar_coherencia.py`. `ui/plan.js` y el resto de `ui/*.js` quedan como referencia de las pruebas de equivalencia. |

Verificación tras las correcciones: `comprobar.py ci` 19/19 obligatorias en OK (backend 220 pruebas); `retirado`, `docs`, `reglas`, `specs`, `git` y `coherencia` en OK. El aviso de la auditoría sobre `test:e2e` (los 43 casos bien, pero el proceso sin terminar) no se reprodujo aquí: en esta copia `npm run test:e2e` termina con código 0. **No verificado de nuevo:** Playwright tras estos cambios (solo tocan Python, documentación y reglas, ningún fichero de `frontend/`).

## Segunda corrección de A-01 (reauditoría)

La reauditoría dejó A-01 abierto por dos filas vigentes de `ARQUITECTURA.md`. Corregidas: la fila `frontend/` dice que `montaje.py` compila React en `frontend/dist/` y que la web obtiene los datos de la API local (se sirve con `serve.py`); la fila `app/` habla de proveedores y rutas de las diez pestañas con la API local como única fuente. Además, la frase «para abrir o generar el dashboard hace falta Node» pasa a «abrir», se quitaron las menciones a la «página con datos dentro» del pie y de Notas, y el párrafo de la web anterior se movió de §1.2 al encabezado histórico de §7, de modo que las referencias a la web anterior quedan solo en §7 y §8 (más las notas de retirada). `docs/ingenieria-inversa.html` regenerado.

Verificación: `comprobar.py ci` 19/19 obligatorias en OK (backend 220 pruebas); `docs`, `retirado`, `reglas`, `specs` y `git` en OK. A-02 y A-03 los dio por corregidos la reauditoría.
