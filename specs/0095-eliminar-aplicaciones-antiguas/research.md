# Auditoría e inventario previo — spec 0095

**Base auditada**: `origin/main` = `main` = `4fda04cb62cd4686f35e53d92ce94a3da9f7982f` (2026-12-09).

**Método y límites**: análisis estático del árbol Git con `git ls-tree`, búsquedas `git grep`/`rg` en archivos versionados y lectura de contratos/reglas. No se leyó `.env`, `.garmin_tokens`, `data/`, PostgreSQL real ni datos Garmin. El checkout principal contenía cambios locales ajenos de la spec 0094 y se dejó intacto; esta auditoría usa un worktree limpio aislado.

## 1. Árbol actual y objetivo

```text
Actual (resumen funcional)
├── backend/       FastAPI, dominio, PostgreSQL, Garmin Connect, API y exportadores offline
├── frontend/      React conectado + modo de compilación/empaquetado offline
├── apk/           cliente Cordova para Android
├── android/       cliente nativo Kotlin/Jetpack Compose
├── connectiq/     cliente Garmin Connect IQ/Monkey C
├── ui/            módulos JavaScript compartidos, verificaciones y vendor Swagger UI
├── scripts/, ci/, .agents/, .claude/, .github/  automatización, reglas y CI mixtas
├── specs/, docs/  SDD/historia, documentación operativa y arquitectura
└── lanzadores     sincronización/generación/arranque con acoplamientos históricos

Objetivo tras implementación (esquemático)
├── backend/       API FastAPI, PostgreSQL, Garmin Connect, dominio y cálculos
├── frontend/      React conectado, assets locales de UI y pruebas
├── ui/ o backend/ recursos vigentes reubicados; sin módulos muertos ni exportadores de clientes
├── scripts/, ci/, .agents/, .claude/, .github/ solo flujos vigentes
├── specs/, docs/  historia preservada + documentación vigente coherente
└── procesos       sync Garmin | start backend | build/start frontend | test
```

No se estimó todavía un número final exacto de eliminaciones: depende de la clasificación de consumidores y de si se migran módulos compartidos. Conteos verificables del árbol base: 8 archivos bajo `apk/`, 32 bajo `android/`, 14 bajo `connectiq/` y 20 bajo `ui/` (15 JS, 5 recursos/documentos de Swagger UI). Los primeros tres directorios suman 54 archivos directamente asociados a clientes retirados; el total afectado será mayor al retirar consumidores, reglas y distribución.

## 2. Directorios y dependencias candidatos

| Ruta/dependencia | Estado observado | Decisión propuesta |
|---|---|---|
| `apk/` | proyecto Cordova; `package.json` incluye `cordova` y `cordova-android` | eliminar árbol y dependencias exclusivas |
| `android/` | Gradle wrapper, Kotlin/Compose, recursos, manifiesto, paridad, instalador | eliminar aplicación independiente y configuración exclusiva |
| `connectiq/` | Monkey C, `.mc`, `.jungle`, manifiesto y recursos | eliminar aplicación personalizada de reloj |
| `frontend` scripts `build:offline`, `pack:offline` y `scripts/pack-offline.mjs` | empaqueta React con payload offline | retirar modo y scripts; mantener `build`, `dev`, `preview` y controles conectados |
| `frontend/src/data/snapshot.ts`, source/context, `OfflineIndicator.tsx`, `app/config.ts` | bifurcación conectado/offline | retirar fuente y estado offline; conservar `connected.ts`, Query, ETag e invalidaciones |
| `backend/app/cli/generar_dashboard.py`, `dashboard_al_dia.py` | generación HTML y archivos para clientes además de validaciones/orquestación | descomponer; eliminar generadores de distribución y conservar solo funciones conectadas justificadas |
| `backend/app/integrations/snapshot_files.py`, `backend/app/services/watch_snapshot.py`, `ui/exportar_app.js` | serialización para clientes nativos/reloj | retirar si las pruebas demuestran que no hay consumidor vigente |
| `backend/app/services/snapshot_service.py` | `offline()` arma vistas; también lo invoca `vistas_service.componer()` para `/api/v1/vistas` | no borrar en bloque; extraer/renombrar la proyección conectada y retirar solo el camino de distribución |
| `garminconnect` | dependencia Python usada por integración/sync | conservar íntegra |
| FastAPI, Pydantic, Uvicorn, pg8000 y dependencias React actuales | base de arquitectura vigente | conservar |

Los lockfiles Cordova son exclusivos del cliente y se retiran con él. Los lockfiles React y Python protegen los runtimes conservados y requieren regeneración solo si cambian dependencias vigentes.

## 3. Matriz de `ui/` y consumidores

La tabla recoge consumidores confirmados por búsqueda estática en `origin/main`. La disposición es una propuesta para la fase de implementación; requiere completar referencias exactas de cada import/uso en tasks y verificar pruebas al migrar.

| Archivo | Consumidores confirmados | Clasificación inicial | Decisión propuesta |
|---|---|---|---|
| `actividad.js` | Android, dominio Python, pruebas doradas | compartido/necesario | conservar o migrar al módulo de dominio, con pruebas doradas |
| `agenda.js` | Android, dominio Python, pruebas doradas | compartido/necesario | conservar o migrar con pruebas |
| `articulos.js` | cálculos Python de artículos/resumen, pruebas doradas | necesario | conservar/migrar; no es cliente offline |
| `comparar.js` | dominio Python, pruebas doradas y `comprobar.py` | necesario | conservar; React conectado usa API |
| `comparar_pruebas.js` | `comprobar.py`/herramientas | verificar utilidad residual | retirar o migrar la verificación solo si hay cobertura equivalente |
| `comprobar_coherencia.js` | `comprobar.py` | verificador vigente o duplicado | cotejar con Python; eliminar solo tras equivalencia demostrada |
| `exportar_app.js` | exportador de datos Android | obsoleto | eliminar con cliente y pruebas exclusivas |
| `forma.js` | Android, dominio Python, pruebas doradas | compartido/necesario | conservar/migrar con equivalencia |
| `formato.js` | cálculos Python y múltiples pruebas doradas | necesario | conservar/migrar con equivalencia |
| `nutricion.js` | Android, dominio Python y pruebas | compartido/necesario | conservar/migrar con equivalencia |
| `peso.js` | dominio Python de báscula/peso y pruebas | necesario | conservar/migrar con equivalencia |
| `plan.js` | Android, dominio, CLI, comprobaciones y pruebas | compartido/necesario | conservar/migrar con equivalencia |
| `resumen.js` | Android, dominio Python y pruebas | compartido/necesario | conservar/migrar con equivalencia |
| `salud.js` | Android, dominio Python y pruebas | compartido/necesario | conservar/migrar con equivalencia |
| `tipos.js` | Python, tipado de actividad y pruebas | necesario | conservar/migrar con equivalencia |
| `vendor/swagger-ui/LICENSE`, `NOTICE`, `README.md`, `swagger-ui-bundle.js`, `swagger-ui.css` | FastAPI `backend/app/api/app.py` sirve bundle y CSS localmente | necesario | conservar; reubicar fuera de `ui/` y actualizar ruta, salvo decisión arquitectónica distinta en plan |

## 4. Consumidores API que deben permanecer

- `backend/app/services/vistas_service.py` llama `snapshot_service.offline(...)` al componer la respuesta de `/api/v1/vistas`; el frontend consume `/api/v1/dashboard` y `/api/v1/vistas` mediante `frontend/src/data/connected.ts`.
- `backend/app/api/v1/dashboard.py`, `vistas.py`, `backend/app/main.py`, esquemas y `docs/openapi-v1.json` forman la API vigente. Contratos y caché/ETag son criterios de regresión.
- `backend/app/services/dashboard_service.py`, repositorios y cálculos deportivos son producto conectado y deben mantenerse.
- Los cinco archivos Swagger se resuelven desde `backend/app/api/app.py` con ruta actual `ui/vendor/swagger-ui`; es una dependencia operativa real, no un resto Connect IQ.
- `snapshot_service` también se usa en pruebas de vistas y contratos; fixtures de test no se confunden con snapshots de distribución ni datos privados.

## 5. Mapa de referencias operativas

Una búsqueda amplia reproducible de `origin/main` excluyendo `specs/**`, CHANGELOG, HTML generado, `docs/fuente` y `data/` encontró 130 archivos con al menos una coincidencia candidata. La unión con los 74 archivos bajo `apk/`, `android/`, `connectiq/` y `ui/` suma 168 rutas únicas a revisar; no equivale a 168 cambios ni borrados. La lista completa de rutas está en [`inventario-candidatos.txt`](inventario-candidatos.txt). La búsqueda amplia incluye coincidencias históricas o legítimas (por ejemplo, Kotlin en configuración general, Garmin Connect, fixtures y tests), así que cada ruta requiere clasificar el consumidor. Las palabras clave se solapan: `cordova`, `cordova-android`, `cordova.js`, Compose, Connect IQ, Monkey C, Forerunner 255, offline, snapshot y `dashboard.html`.

Clasificación inicial por grupos (cada ruta exacta de la búsqueda está en el inventario adjunto):

| Grupo de rutas | Disposición inicial | Límite/criterio |
|---|---|---|
| `apk/**`, `android/**`, `connectiq/**` (54 archivos) | eliminar íntegramente | no conservar builds, wrappers, manifiestos, datos, recursos ni instaladores de esas apps |
| `ui/*.js` | según matriz de §3 | mantener/migrar cálculos, pruebas y verificadores que continúen teniendo consumidor; eliminar el exportador nativo |
| `ui/vendor/swagger-ui/**` (5 archivos) | conservar y reubicar | FastAPI sirve bundle y CSS; conservar también licencia/avisos |
| `frontend/src/data/snapshot.ts`, `source.ts`, `app/config.ts`, `components/common/OfflineIndicator.tsx` | eliminar o simplificar | `connected.ts`, TanStack Query, ETag y estados conectados permanecen |
| `frontend/scripts/pack-offline.*`, pruebas offline, `frontend/vite.config.ts`, `frontend/package.json` | eliminar modo y tests exclusivos; actualizar configuración/lockfile | no quitar tests de API, de estado vacío ni fixtures reutilizados |
| `frontend/montaje.py` y docs/scripts de distribución | quitar modo `pagina`/distribución; preservar build/servidor React conectado | comprobar que no queden llamadas desde lanzadores |
| `backend/app/cli/generar_dashboard.py`, `dashboard_al_dia.py`, `integrations/snapshot_files.py`, `services/watch_snapshot.py` | eliminar la escritura/exportación de clientes; separar los flujos | mantener sync Garmin y validaciones/cálculos conectados que aún se invoquen |
| `backend/app/services/snapshot_service.py`, `vistas_service.py`, `dashboard_service.py`, dominio y API | conservar o refactorizar la proyección conectada | no cambiar rutas ni respuestas consumidas por React sin aprobación específica |
| `backend/tests/fixtures/**`, snapshots sintéticos y pruebas golden | evaluar consumidor por consumidor | conservar si comprueban cálculos/API vigentes; retirar pruebas exclusivas de distribución |
| `comprobar.py`, `comprobar_navegador.js`, workflows, `ci/`, hooks, skills, reglas y lanzadores | actualizar/eliminar checks operativos retirados | conservar controles generales y procesos Garmin Connect/FastAPI/React |
| `README.md`, `CLAUDE.md`, `ARQUITECTURA.md`, `backend/README.md`, `frontend/README.md`, criterios y documentación vigente | actualizar | referencias históricas en specs y changelog se conservan; no editar datos privados |

El inventario incluye las coincidencias de `garminconnect` solo para revisar falsos positivos; la dependencia e integración se mantienen. `Abrir dashboard.bat`, `.gitattributes` y `.env.example` también se inspeccionarán por la tarea aunque no estén incluidos por la búsqueda léxica, porque el requisito los enumera explícitamente.

La lista archivo por archivo está en `inventario-candidatos.txt`; las disposiciones, trazabilidad y pruebas previstas están propuestas en `matriz-trazabilidad.md`. T001 confirma cada consumidor, añade cualquier ruta no detectada y actualiza la matriz con evidencia antes de ejecutar borrados. No se deben borrar referencias históricas ni usar un grep de palabras como orden ciega de eliminación.

## 6. Especificaciones y decisiones anteriores

- `0032` Cordova APK, `0033` Android nativo, `0034` paridad, `0035` menú nativo y `0059` Connect IQ son precedentes históricos de los clientes que se retiran.
- `0049` dashboard y `0050` OpenAPI contienen funcionalidades web/API que deben cotejarse, no marcarse retiradas indiscriminadamente.
- `0073` orquestación diaria requiere actualizarse al separar procesos.
- `0089` separación API/React decidió mantener distribución HTML y snapshots para clientes; esa decisión queda sustituida en el alcance pertinente.
- `0093` migración React retuvo offline/clientes; la porción pertinente queda sustituida sin deshacer la migración React.
- `0094` diseño premium conserva el frontend conectado vigente; no se revierte.
- Las carpetas/specs históricas permanecen en Git; se actualizan sus estados o referencias vigentes con reglas SDD y sin reescritura histórica.

## 7. Constitución, riesgos, rollback y tamaño

La constitución 4.0.1, principio VI, obliga a conservar dashboard HTML offline, paridad Cordova/Android y app Connect IQ; también describe `ui/*.js` como código compartido con apps. Principio VII exige generar el dashboard HTML. La petición contradice esas obligaciones explícitas. El borrador plantea retirar dichas obligaciones y reformular verificación para React conectado; por gobierno constitucional corresponde proponer versión mayor 5.0.0. La regla de interfaz, Connect IQ, lanzadores, coherencia, SDD, README y arquitectura deben alinearse. Nada entra en vigor sin aprobación de spec y plan.

**Riesgos principales**: eliminar la proyección que usa `/vistas`; cambiar golden tests sin preservar cálculos; borrar Swagger assets o su licencia; dejar scripts de sync acoplados al empaquetado; quitar fixtures útiles; referencias de comprobaciones/skills olvidadas; configuración con datos reales fuera de Git; edición accidental del checkout sucio principal.

**Mitigaciones**: inventario por consumidores; preservar API/contrato y golden tests; fixtures sintéticos; barrido de rutas y comandos; comprobaciones de arquitectura; worktree aislado y commits pequeños file-by-file.

**Rollback**: revertir commits de la rama de feature en una rama de corrección aprobada, restaurando desde Git los directorios/ficheros eliminados según la matriz. No se requiere copia de datos ni acceso a archivos externos; no hacer reset ni reescribir historia.

**Tamaño estimado**: 54 archivos de clientes directamente retirables; al menos 15 módulos JS compartidos que requieren conservar/migrar/clasificar, 5 assets Swagger a reubicar/conservar y un conjunto mecánico de 168 rutas candidatas a revisión (130 coincidencias amplias más el árbol app/UI, deduplicado). La cifra final de archivos eliminados no se fija hasta clasificar pruebas, CI, skills, documentación y herramientas.

## 8. Lecturas y consultas realizadas

- Constitución, AGENTS, CLAUDE, README, ARQUITECTURA, reglas `.claude/rules/`, `specs/README.md` y precedentes indicados.
- Manifiestos Android/Cordova/Connect IQ, `frontend/package.json`, `backend/pyproject.toml`.
- Búsquedas versionadas sobre clientes, snapshots, offline, Swagger, Garmin Connect y consumidores JavaScript.
- Inspección de `vistas_service.py`, `snapshot_service.py`, `snapshot_files.py`, `watch_snapshot.py`, rutas API y respuesta React.
