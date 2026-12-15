# Mapa de la migración 0103: lo que hay en `main` y lo que queda

**Spec**: [spec.md](spec.md) · **Plan**: [plan.md](plan.md) · **Tareas**: [tasks.md](tasks.md)
**Fecha**: 15/12/2026 · **Rama**: `feature/0103-migracion-amplify` · **Base**: `main` (`ea19c3e`)

Este documento es la investigación previa a las tareas (lo que Spec Kit llama `research.md`): fija el punto de
partida, lo que la rama ya ha portado y lo que falta para que la versión en Amplify haga **exactamente lo mismo**
que `main`, sin cambiar el diseño ni el comportamiento. No contiene datos personales.

## 1. Objetivo en una frase

La misma web de React, las mismas 10 pestañas y las mismas 35 operaciones de `docs/openapi-v1.json`, con los
mismos resultados, errores y efectos, pero servidas desde Amplify (Next.js + TypeScript + PostgreSQL de Amplify)
en lugar del PC (FastAPI + Python + PostgreSQL local). El Python sigue funcionando hasta verificar la sustitución.

## 2. Comparación tecnológica

| Pieza | `main` | Rama 0103 | Estado |
|---|---|---|---|
| Web | React + TypeScript + Vite (`frontend/`) | La misma, compilada en `public/panel` | Igual; solo cambia `frontend/src/api/client.ts` |
| Servidor de la web | `frontend/serve.py`, `127.0.0.1:5180` | Next.js 16 (`app/`, `next.config.mjs`) | Hecho a medias: `/` es un login provisional, el panel no se sirve aún en `/` |
| API | FastAPI, Python 3.14, `127.0.0.1:5182` | Rutas de Next.js en `/api/v1/` (`app/api/v1/[...path]/route.js`) + `backend-node/` | 12 de 35 operaciones portadas |
| Base | PostgreSQL local, `pg8000`, solo loopback, sin TLS | PostgreSQL de Amplify, `pg`, `createDatabaseConnector()` | Esquema copiado; datos sin migrar |
| Esquema | `backend/db/schema.sql` + 8 migraciones | `migrations/20261215170000_garmin.sql` | Mismas 18 tablas; faltan 3 sentencias (ver §5) |
| Identidad | Sin login; loopback, `X-Notas`, `Origin` y usuario fijo de configuración | Login de Amplify, cookie `__Host-garmin`, cuenta propietaria `auth:<id>` = `users.id 1` | Hecho; sin auditar |
| Garmin (lectura) | `garminconnect` + `garth`, tokens en `.garmin_tokens`, login con `garmin_login.py` | `backend-node/garmin.mts`, «clave personal» `GARMIN_PERSONAL_API_KEY` | **Sin verificar que exista ese acceso** (ver §6) |
| Garmin (escritura) | `upload_workout`, `schedule_workout` (PDF y plan) | Nada | Pendiente |
| PDF + Ollama | `ollama_local.py`, solo loopback | Nada | La spec lo deja en local |
| Pruebas backend | `pytest`: 74 ficheros (unit, contract, golden, integration, performance) | `node --test` con PGlite: 4 ficheros | Pendiente la equivalencia |
| Despliegue | `Abrir dashboard.bat` | `amplify.jsonc` + `npm run build` | Sin desplegar ni verificar coste |

## 3. Las 35 operaciones del contrato

Leyenda: **portada** = hay código en la rama, aún sin comparar con Python; **parcial** = hace solo una parte;
**falta** = no hay nada. Las líneas de Python son las de su servicio y cálculos principales en `main`.

| # | Operación | Ruta | Estado | Lo que hay en `main` |
|---|---|---|---|---|
| 1 | GET | `/health` | portada | `api/app.py` |
| 2–5 | GET, POST, PATCH, DELETE | `/notas`, `/notas/{id}` | portada | `apuntes_service.py`, `repositories/notas.py` |
| 6–9 | GET, POST, PATCH, DELETE | `/comidas`, `/comidas/{id}` | portada | `apuntes_service.py`, `repositories/comidas.py` |
| 10–12 | GET, PUT, DELETE | `/peso`, `/peso/{fecha}` | portada | `peso_service.py`, `repositories/peso.py` |
| 13 | POST | `/sync` | **parcial** | `sync_service.py` (359), `garmin_sync.py`, `garmin_details.py` |
| 14–16 | GET, PUT, DELETE | `/bascula`, `/bascula/{fecha}` | falta | `bascula_service.py`, `calculations/bascula.py` |
| 17–19 | GET, PUT, DELETE | `/seguimiento`, `/seguimiento/{fecha}` | falta | `repositories/seguimiento.py` |
| 20–23 | GET, PATCH, PUT, DELETE | `/plan`, `/plan/{seccion}/{clave}` | falta | `plan_service.py`, `plan_validacion.py` (273), `plan_formato.py` |
| 24–25 | GET, POST | `/recalculo` | falta | `recalculo_service.py`, `calculations/recalculo.py` (190) |
| 26 | GET | `/dashboard` | falta | `dashboard_service.py`, `dashboard_cache.py` (ETag) |
| 27 | GET | `/vistas` | falta | `vistas_service.py`, `proyeccion_vistas.py` (408) y casi todo `domain/calculations/` |
| 28 | GET | `/vistas/actividad/{id}` | falta | `calculations/actividad.py` |
| 29 | GET | `/comparacion` | falta | `calculations/comparar.py` (292) |
| 30 | GET | `/estado` | falta | `api/v1/dashboard.py` |
| 31 | POST | `/plan-garmin/sincronizacion` | falta | `sincronizacion_plan.py`, `integrations/garmin_plan.py` — **escribe en Garmin** |
| 32 | POST | `/entrenamientos-pdf/interpretar` | falta | `importador_pdf_entrenamientos.py` (440), Ollama local |
| 33–34 | GET, POST | `/entrenamientos-pdf/publicaciones` | falta | `publicacion_entrenamiento.py` (227) — **escribe en Garmin** |
| 35 | POST | `/entrenamientos-pdf/publicaciones/{key}/programar` | falta | ídem |

**Resumen**: 12 portadas, 1 parcial, 22 por hacer.

La rama añade además dos rutas que **no están en el contrato**: `POST /api/v1/login` y `GET /api/v1/resumen`
(esta última solo la usa la página provisional). Cualquier ruta nueva en el contrato es un cambio de requisito y
necesita aprobación; `login` es imprescindible, `resumen` debería desaparecer cuando el panel se sirva en `/`.

## 4. Lo que hay en `main`, por capas (≈ 10.800 líneas de Python)

| Capa | Líneas | Qué hace | Qué hay que hacer en TypeScript |
|---|---|---|---|
| `domain/calculations/` | ≈ 3.900 | Hoy, Resumen, Agenda, Forma, Actividad, Plan, Nutrición, Peso, coherencia, recálculo, formato en español | Portarlo entero; es el grueso del trabajo y lo que decide la equivalencia |
| `services/` | ≈ 2.200 | Orquestación de vistas, caché del dashboard, sincronización, PDF, publicación | Portar salvo PDF/Ollama |
| `repositories/` | ≈ 1.300 | SQL con filtro por usuario, upsert, plan, datos de Garmin | Portar las consultas tal cual (`pg`) |
| `schemas/` | ≈ 1.500 | Modelos Pydantic de entrada y salida | Tipos de `frontend/src/api/generated/schema` + validación equivalente |
| `api/` | ≈ 570 | Rutas FastAPI y defensas | Hecho en parte en `backend-node/api.mts` |
| `integrations/` | ≈ 450 | Garmin (lectura y escritura), Ollama | Garmin según §6; Ollama queda en local |
| `cli/` | ≈ 690 | `datos.py`, `plan.py`, copias, servidor | No se portan: siguen en el PC mientras exista el modo local |

## 5. Esquema y datos

- **Tablas**: las 18 de `main` están en la migración de la rama (`users`, `roles`, `users_roles`, `actividades`,
  `diario`, `metricas`, `cargas`, `pesos`, `bascula`, `notas`, `comidas`, `seguimiento`, `plan`,
  `plan_historial`, `plan_sesiones`, `importaciones_pdf`, `sesiones_pdf`, `publicaciones_pdf`).
- **Diferencias** (verificado en T001): solo el comentario inicial, dos `DROP TRIGGER IF EXISTS` (inocuos en
  una base nueva) y el `UPDATE … SET detalle = detalle` que rellena `detalle_compacto` en bases anteriores a esa
  columna. No hace falta al importar: el disparador `actividades_detalle_compacto` es `BEFORE INSERT` y lo
  calcula para cada fila. La migración no es idempotente (sin los `DROP`), lo que es correcto para una migración
  que se aplica una sola vez.
- **Aislamiento**: `main` activa RLS en las tablas sin políticas (solo entra el propietario de la base) y filtra
  cada consulta por `usuario_actual()`. La rama filtra por el `user_id` de la sesión y hace `REVOKE` al esquema
  para `PUBLIC`. **Falta demostrar** que ni una sesión anónima ni la «API de datos directa» de Amplify pueden leer
  o escribir (requisito de la spec).
- **Datos**: la base de Amplify está vacía. El traslado se hace al final, con copia verificada, recuentos
  reconciliados y una sola fuente de escritura (plan, paso 4).

## 6. Riesgos y decisiones abiertas

Estas cuestiones no las resuelve el código; las decide el propietario antes de las fases afectadas.

| ID | Cuestión | Por qué importa | Propuesta |
|---|---|---|---|
| D1 | **Acceso a Garmin desde la nube** | `main` usa usuario, contraseña y MFA vía `garth`. La rama supone una «clave personal» en `personal.connectapi.garmin.com` que no está verificada | Probarlo primero (plan, paso 1). Si no existe, alternativa: portar el flujo de tokens de `garth` y guardarlos cifrados en el servidor, o dejar la sincronización en el PC escribiendo en la base de Amplify |
| D2 | **Escrituras en Garmin desde la nube** (operaciones 31 y 33–35) | Hoy solo se hacen con confirmación expresa | Mismo control de confirmación; ninguna prueba contra Garmin real |
| D3 | **PDF con Ollama** (operación 32) | Ollama solo existe en el PC | En la nube responder «no disponible»; seguir en local (lo dice la spec) |
| D4 | **Constitución** (principio II) y `privacidad.md` | Prohíben base remota | Enmendarlas para la variante nube sin debilitar el modo local, antes de migrar datos reales |
| D5 | **Coste 0 €/mes** | Lo exige la spec | Verificar el plan gratuito, el tamaño de la base con índices y el margen antes de migrar |
| D6 | **Rutas fuera del contrato** (`login`, `resumen`) | El contrato es la referencia de equivalencia | Añadir `login` al contrato; quitar `resumen` |
| D7 | **Cómo se sirve el panel** | Hoy `/` es un login provisional | Servir el React de siempre en `/` y mostrar el login solo sin sesión |

## 7. Cómo se demuestra «lo mismo»

1. **Contrato**: cada operación TypeScript valida contra `docs/openapi-v1.json`.
2. **Golden**: los casos de `backend/tests/golden/casos_*.json` y `backend/tests/fixtures/*.json` (datos
   sintéticos) se pasan por Python y por TypeScript, y las salidas deben coincidir byte a byte salvo excepciones
   aprobadas y anotadas.
3. **Web**: las pruebas de `frontend/` y la revisión de las 10 pestañas en escritorio y a 375 px, con la API
   TypeScript sobre una base sintética.
4. **Seguridad**: pruebas negativas (anónimo, otra cuenta, sin `X-Notas`, otro `Origin`, CSRF).

## 8. Orden propuesto

1. Viabilidad de Garmin y coste (D1, D5). Si fallan, se para y se replantea.
2. Base común: arnés de equivalencia Python ↔ TypeScript, `pg` con datos sintéticos, servir el panel en `/`.
3. Escrituras simples: báscula y seguimiento; comparar notas, comidas y peso ya portadas.
4. Plan: leer, cambiar, poner, borrar y su validación.
5. Cálculos y vistas: `vistas`, `dashboard`, `estado`, `comparacion`, ficha de actividad, recálculo.
6. Sincronización completa (métricas diarias, detalles de actividad, material, estado de entrenamiento).
7. Escrituras en Garmin (plan y publicaciones) con confirmación; PDF «no disponible» en la nube.
8. Seguridad, despliegue de prueba con datos sintéticos, coste y, con permiso, el traslado de datos reales.
