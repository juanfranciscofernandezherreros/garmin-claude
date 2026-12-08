# Plan de implementacion: Separacion de backend y frontend

**Carpeta**: `specs/0089-separacion-backend-frontend/` | **Fecha**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificacion `specs/0089-separacion-backend-frontend/spec.md`

**Nota**: la rellena `/speckit-plan`. Todo en espanol; los nombres de ficheros, funciones y variables conservan su forma actual.

## Resumen

Se introducen `backend/` y `frontend/` en paralelo con las fachadas actuales. El backend concentra contratos HTTP, validacion, seguridad, casos de uso, dominio, repositorios e integraciones de PostgreSQL/Supabase y Garmin. El frontend consume el backend en conectado y usa snapshots generados para Cordova, Android y Connect IQ. Las retiradas quedan condicionadas a equivalencia y rollback.

## Contexto tecnico

**Lenguaje/version**: Python 3.14 en `.venv`; FastAPI con Pydantic; JavaScript/CSS sin dependencias remotas; Kotlin/Compose; Monkey C.

**Dependencias principales**: FastAPI, Pydantic y Uvicorn para el backend; `pg8000` y `garminconnect` reutilizados; Node solo para exportacion y comprobaciones.

**Almacenamiento**: PostgreSQL local o Supabase segun `.env`, esquema `garmin`; repositorios como unica puerta, conservando RLS, TLS/loopback, `usuario_actual()`, upserts e historial.

**Pruebas**: unitarias de dominio/servicios, integracion con dobles y PostgreSQL aislado, contratos HTTP, `comprobar.py` existente y nuevo, navegador en escritorio y 375 px.

**Plataforma**: Windows 11, PowerShell/Git Bash, servidor local en `127.0.0.1:5182`, APK Cordova, app Android y reloj Forerunner 255.

**Tipo de proyecto**: panel personal de entrenamiento, generador HTML, programa local y aplicaciones offline.

**Rendimiento**: conservar el tiempo de uso actual con datos equivalentes y no introducir una espera adicional perceptible; medir regresiones en contrato y navegador.

**Restricciones**: sin escrituras en Garmin sin confirmacion; sin sincronizar al regenerar; sin datos personales en Git, specs o servicios externos; sin Docker obligatorio ni microservicios.

**Alcance**: diez pestanas, servidor local, rutas actuales y `/api/v1/`, sincronizacion, plan, notas/comidas, generacion web, Cordova, Android, Connect IQ, lanzadores, comprobaciones, documentacion y CI.

## Comprobacion de la constitucion (puerta previa)

- **I. La media maraton manda**: cumple; se conserva plan, objetivo y calculos.
- **II. Privacidad**: cumple; no se leen datos reales y se mantienen credenciales fuera de Git.
- **III. Decide el usuario**: cumple; la spec fue aprobada al pedir este plan y Garmin conserva confirmacion explicita.
- **IV. Espanol**: cumple; los artefactos nuevos estan en espanol.
- **V. Un sitio por dato**: cumple; el backend sera fuente de calculos conectados y los snapshots seran derivados.
- **VI. Una interfaz**: cumple; se conserva web/Cordova/Android y Connect IQ sin red.
- **VII. Verificado y documentado**: cumple como puerta de diseno; el plan exige pruebas y documentacion.
- **VIII. Git**: cumple; rama correcta, hooks activos y sin acciones remotas.
- **IX. Agentes**: cumple; Codex prepara y Claude Code implementara despues.

La puerta pre-investigacion pasa.

## Estructura

```text
specs/0089-separacion-backend-frontend/
|-- spec.md
|-- plan.md
|-- research.md
|-- data-model.md
|-- quickstart.md
|-- implementation-decisions.md # decisiones cerradas y normativas
|-- contracts/api-v1.md
`-- tasks.md                 # fase posterior, speckit-tasks

backend/
  app/{api,config,domain,integrations,repositories,schemas,services}
frontend/
  src/{components,pages,styles,utils,http}
```

Las fachadas de raiz (`datos_bd.py`, `plan_bd.py`, `garmin_sync.py`, `garmin_details.py`, `garmin_login.py`, `notas_local.py` y `build_dashboard.py`) se conservan durante la migracion. No habra imports del backend hacia frontend ni del frontend hacia persistencia o Garmin. Las decisiones exactas estan en [implementation-decisions.md](implementation-decisions.md) y son normativas.

## Fase 0: investigacion y decisiones

La investigacion consolidada esta en [research.md](research.md). Las decisiones son:

1. FastAPI + Pydantic v2 para HTTP/validacion y Uvicorn para el proceso local.
2. `/api/v1/` como contrato nuevo; `/api/*` como adaptador temporal.
3. `pg8000` en repositorios, sin ORM y sin cambiar el esquema.
4. Garmin aislado en integraciones y casos de uso; los routers no reciben tokens.
5. Backend como fuente de calculos conectados; snapshots derivados para offline.
6. Migracion por cortes reversibles y fachadas hasta completar equivalencia.

## Fase 1: diseno y contratos

- [data-model.md](data-model.md): entidades, DTOs, snapshots, relaciones, validacion y privacidad.
- [contracts/api-v1.md](contracts/api-v1.md): rutas, esquemas, errores, seguridad y compatibilidad.
- [quickstart.md](quickstart.md): validacion local sin credenciales ni datos reales.

Orden previsto para las tareas posteriores:

1. Caracterizar contratos y salidas actuales con fixtures sanitizados.
2. Crear esqueleto backend, configuracion, errores, repositorios y servicios.
3. Exponer `/api/v1/`, OpenAPI generado y compatibilidad `/api/*`.
4. Trasladar calculos y textos de negocio a dominio/servicios con pruebas de equivalencia.
5. Crear `frontend/` y activar primero el modo conectado con rollback al generador antiguo. Por fases: la pagina se traslada reutilizando `ui/*.js` y despues, antes del cierre, la API entrega los resultados calculados y el frontend deja de calcular (T056-T058).
6. Generar snapshots para Cordova, Android y Connect IQ sin anadir red.
7. Adaptar lanzadores, comprobaciones, documentacion y CI.
8. Retirar duplicidades solo tras dos ciclos de equivalencia, rollback ensayado y aprobacion.

## Comprobacion de la constitucion tras el diseno

- **I**: pasa; no se modifican objetivos ni datos deportivos.
- **II**: pasa; fixtures y logs excluyen datos reales y secretos.
- **III**: pasa; no hay implementacion automatica de Garmin ni cambio de plan.
- **IV**: pasa; documentacion, nombres y mensajes nuevos estan en espanol.
- **V**: pasa; una fuente de calculos y snapshots derivados.
- **VI**: pasa; paridad y Connect IQ sin red se prueban antes de retirar salidas.
- **VII**: pasa; se definen pruebas unitarias, integracion, contratos, navegador, apps, docs y CI.
- **VIII**: pasa; rama correcta, hooks activos y sin push/PR/merge.
- **IX**: pasa; Codex planifica, Claude Code implementa y el usuario aprueba.

La puerta posterior al diseno pasa. No hay incumplimientos que justificar.

## Seguimiento de la complejidad

| Incumplimiento | Por que hace falta | Alternativa descartada |
|---|---|---|
| Ninguno | — | — |

## Registro de aprobacion

- 2026-12-08 — el propietario aprueba el plan al solicitar la ejecucion de `$speckit-tasks`.
- 2026-12-08 — traslado del frontend por fases, elegido por el propietario; cambio del plan pendiente de aprobacion.
- 2026-12-08 — el propietario aprueba el cambio del plan (traslado por fases).
