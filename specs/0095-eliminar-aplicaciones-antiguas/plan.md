# Plan de implementación: Retirada definitiva de aplicaciones antiguas

**Carpeta**: `specs/0095-eliminar-aplicaciones-antiguas/` | **Fecha**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Entrada**: especificación 0095 aprobada por el propietario el 2026-12-09.

## Resumen

Retirar Cordova, Kotlin/Compose, Connect IQ/Monkey C y la distribución HTML/snapshots offline, y mantener Garmin-Claude como React conectado a FastAPI y PostgreSQL. Se harán cortes por capas: preservar la API y sus cálculos, desmontar los consumidores de distribución, retirar los árboles de apps, simplificar scripts y automatización, y cerrar la documentación/constitución con comprobaciones sintéticas. La implementación de Claude empieza únicamente después de que el propietario apruebe este plan.

## Contexto técnico

**Lenguaje/versión**: Python 3.14 en `.venv`; React 19, TypeScript strict, Vite 8 y Node de `frontend/.nvmrc`; JavaScript legacy en `ui/` solo donde siga siendo consumidor de dominio o pruebas.

**Dependencias principales**: FastAPI, Pydantic, Uvicorn, pg8000 y `garminconnect`; en React, TanStack Query, React Router, openapi-fetch, ECharts y dependencias ya presentes. No se añaden dependencias.

**Almacenamiento**: PostgreSQL local, esquema `garmin`; sin migraciones ni cambios de datos. No leer la base real. La interfaz mantiene API versionada local y contratos actuales.

**Pruebas**: `.venv\Scripts\python.exe comprobar.py ci`; backend unit/integration/contract/performance con fixtures; `npm ci`, `api:check`, `typecheck`, `lint`, `format:check`, `test`, `build`, `test:e2e`; validación Swagger/health y navegación React con datos sintéticos. Se retirará el build offline de CI y se añadirán guardas de arquitectura contra dependencias/artefactos retirados.

**Plataforma**: Windows 11 para desarrollo local y GitHub Actions Ubuntu para CI; FastAPI en `127.0.0.1:5182`; React en `127.0.0.1:5180`.

**Tipo de proyecto**: aplicación deportiva conectada local (FastAPI + PostgreSQL + React).

**Objetivos de rendimiento**: no introducir nuevas consultas ni recalcular en React; conservar TanStack Query, ETag, caché temporal e invalidación; verificar que la salida conectada y el cambio entre pestañas no empeoran frente a la base de `main` cuando exista benchmark sintético reutilizable.

**Restricciones**: sin escrituras Garmin, migraciones de esquema, cambio de algoritmo, lectura de datos reales, cambios en `.env`, `.garmin_tokens`, `data/`, keystores o Tailscale, acceso remoto, Capacitor o nuevas dependencias. El diseño y las diez pestañas de la spec 0094 se conservan.

**Alcance**: constitución y reglas; árboles `apk/`, `android/`, `connectiq/`; `frontend/`; proyección de vistas/API en `backend/`; exportadores y CLI/lanzadores; `ui/` y Swagger; pruebas, comprobar.py, CI, skills, documentación vigente e historial SDD afectado.

## Comprobación de la constitución

Puerta inicial y posterior al diseño; reevaluada con esta arquitectura:

| Principio | Evaluación |
|---|---|
| I. La media maratón manda | Cumple: no cambia plan, objetivo ni cálculos deportivos. |
| II. Privacidad de salud | Cumple: solo fixtures sintéticos; no se lee ni copia ningún dato real ni credencial. |
| III. Decide el usuario | Cumple con condición: spec aprobada; este plan aún espera aprobación y no autoriza implementación. Garmin Connect permanece de solo lectura para sync. |
| IV. En español | Cumple: artefactos y documentación en español. |
| V. Un solo sitio por dato | Cumple: backend sigue siendo fuente y React conserva contratos conectados. |
| VI. Una interfaz, todas las salidas | Incompatible con el resultado pedido y se propone reemplazar: el principio obliga a HTML offline, Cordova/Android parity y Connect IQ. Se requiere modificación mayor, v5.0.0, en la misma spec; no dejar copias de esas obligaciones en plantillas/reglas. |
| VII. Verificado y documentado | Requiere actualización: retirar generación offline/navegador HTML y verificar API, React, diez secciones, accesibilidad, fixtures, CI y documentación generada. |
| VIII. Git | Cumple: una rama, commits específicos, sin reescritura; no push/PR/merge sin «pásalo». |
| IX. Colaboración | Cumple: Codex planifica y analiza; Claude implementa y verifica tras las aprobaciones humanas. |

## Decisiones de diseño

1. **API primero**: `/api/v1/dashboard`, `/api/v1/vistas`, health, OpenAPI/Swagger, rutas de escritura existentes y sus respuestas permanecen. Si para retirar `OfflineSnapshot` hay que extraer su proyección, se mantiene la forma de `/vistas` y se comprueba con fixtures/golden tests; no se requiere contrato nuevo.
2. **Offline es distribución, no caché**: se elimina el provider/snapshot elegido como fuente y el empaquetado `file://`; se conservan TanStack Query, caché temporal, ETag e invalidación de la app conectada.
3. **Garmin Connect no es Connect IQ**: no tocar `garminconnect`, login/sync/details ni sus contratos; el proceso diario solo sincroniza y descarga detalles, sin compilar/crear/instalar salidas.
4. **Compartido se conserva por consumidor**: clasificación individual de `ui/*.js`; cálculos y pruebas doradas se quedan o migran con equivalencia. `ui/vendor/swagger-ui` se conserva con licencia/avisos y ruta local funcional; puede reubicarse a una carpeta de assets backend si simplifica topología.
5. **Histórico no es operación**: preservar specs antiguas y Git history; actualizar estado de `0059` y referencias vigentes únicamente conforme a `comprobar.py specs`, y anotar qué decisiones de `0089`/`0093` quedan sustituidas en alcance.
6. **No tocar el esquema ni servicios nativos ajenos**: no se crean migraciones; no se añaden Capacitor ni herramientas de acceso remoto.

## Estructura propuesta

```text
specs/0095-eliminar-aplicaciones-antiguas/
├── spec.md, plan.md, tasks.md, research.md
├── inventario-candidatos.txt
├── quickstart.md
└── matriz-trazabilidad.md       # propuesta Codex; validar cada consumidor en T001

backend/app/                     # API/dominio/sync conectados; retirar exportadores
backend/tests/                   # mantener pruebas de cálculos/API; retirar distribución-only
frontend/                        # React conectado; quitar source/packaging offline
assets/ Swagger local            # reubicar si procede, conservar licencia y rutas
comprobar.py, CI, docs, scripts   # solo procesos, checks y documentación vigentes
```

Sin `data-model.md` ni `contracts/`: no cambian entidades PostgreSQL ni contratos HTTP. `quickstart.md` define pruebas de validación sintética.

## Fases de implementación propuestas

0. **Preparación y gobierno constitucional**: trazar inventario, registrar rutas/baseline de contratos y actualizar primero la constitución a v5.0.0 según T003; no retirar productos ni consumidores antes de esa actualización.
1. **Capa conectada**: separar la proyección usada por `/vistas` de la semántica y exportación offline; fijar pruebas sintéticas para dashboard/vistas/ETag antes de borrar exportadores.
2. **React conectado**: eliminar selección de fuentes/snapshot offline, indicadores, modo Vite/packaging y pruebas exclusivamente file-based; mantener estados de error/vacío/carga, caché y navegación.
3. **Clientes y generadores**: eliminar APK/Android/Connect IQ, exportadores de archivos, artefactos HTML y funciones CLI exclusivas; convertir `run_sync.bat` y la actualización diaria en sincronización sin generación. Conservar launchers de backend/frontend conectados y dividir build/start/test.
4. **Consumidores y gobierno**: aplicar matriz `ui/`, reubicar Swagger, actualizar checks, workflows, skills, rules, templates, docs operativas y referencias SDD; añadir guardas de arquitectura estrechas.
5. **Validación y entrega**: ejecutar CI, pruebas sintéticas, smoke local aislado, accesibilidad, navegación diez secciones, búsqueda final, regenerar documentación de ingeniería inversa y emitir informe. No sincronizar con Garmin ni usar la BD real.

## Pruebas y verificaciones obligatorias

- Backend: suites unitarias, integración sintética, contrato OpenAPI, vistas, ETag, caché, latencia, golden/calculations y prueba de sincronización simulada; health y Swagger smoke sin credenciales.
- Frontend: `npm ci`, API types check, TypeScript strict, ESLint, Prettier, Vitest, build y Playwright/axe en estados de datos, error y backend no disponible; 10 rutas/secciones.
- Arquitectura y SDD: `comprobar.py ci`, `specs`, `reglas`, `docs`, `git`, topología/contrato; búsqueda por términos y rutas retiradas; revisar diff completo de commits.
- Documentación: `python docs/generar.py` con `.venv` solo después de actualizar fuentes autorizadas; no editar manualmente HTML generado.
- No ejecutar `generar_dashboard.py` si se elimina; no abrir base local, no sincronizar Garmin real y no leer credenciales. Cualquier validación que exigiera servicios reales queda pendiente y no se marca superada.

## Rollback

Commits pequeños por fase en esta rama. Si una fase rompe API o cálculos, revertir el commit específico de esa fase o restaurar ficheros concretos desde `main` en un nuevo commit; no usar reset, rebase, clean ni sobrescribir datos externos. La fase conectada debe quedar funcional antes de retirar consumidores.

## Seguimiento de complejidad

| Incumplimiento constitucional | Necesidad | Alternativa más simple descartada porque |
|---|---|---|
| Principio VI actual | Retirar los productos que la petición elimina expresamente y modificar la constitución a v5.0.0 | Conservar las salidas contradictorias supondría incumplir el objetivo de eliminación definitiva y perpetuar soporte muerto. |
| Principio VII actual | Sustituir generación HTML por verificación directa API/React conectada | La generación construye justo el artefacto de distribución retirado; no sirve como validación de la arquitectura objetivo. |

**Aprobación del plan**: aprobado por el propietario el 2026-12-09. Claude Code puede iniciar T001; la aprobación no autoriza push, PR, merge ni publicación.
