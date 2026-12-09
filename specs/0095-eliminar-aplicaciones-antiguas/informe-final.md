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
