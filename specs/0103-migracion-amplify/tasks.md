---

description: "Tareas de la spec 0103: migración a Amplify"
---

# Tareas: Migración a Amplify

**Entrada**: documentos de diseño de `specs/0103-migracion-amplify/`

**Requisitos previos**: [plan.md](plan.md) y [spec.md](spec.md) (aprobados por el propietario el 15/12/2026),
[mapa.md](mapa.md) (inventario de `main` frente a la rama).

**Pruebas**: la spec exige equivalencia de resultados, errores y efectos, así que cada operación portada lleva su
prueba comparada con Python sobre datos sintéticos. Ninguna prueba escribe en Garmin real ni usa datos personales.

**Organización**: las tareas se agrupan por historia. Se marcan `[X]` solo después de verificarlas. T001–T004
ya están en la rama (commits `be3df6e`, `7137bc9`, `588e916`) y se marcan al verificarlas, no antes.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (otros ficheros, sin dependencias)
- **[Historia]**: US1 acceso privado · US2 misma web y mismas operaciones · US3 sincronización con Garmin ·
  US4 escrituras en Garmin y PDF · US5 capacidad, coste y traslado de datos

## Historias

- **US1 (P1)** El propietario entra con su cuenta; una sesión anónima o de otra cuenta no lee ni cambia nada,
  tampoco por la API de datos directa.
- **US2 (P1)** La web es la de `main`, con sus 10 pestañas, y las 35 operaciones del contrato devuelven lo mismo.
- **US3 (P2)** La sincronización (desde el PC, decisión D1 = A) recupera la sesión sola, no duplica y avisa si
  hay que autenticar de nuevo.
- **US4 (P3)** Las escrituras en Garmin y el PDF con Ollama siguen en el PC; la nube lo explica.
- **US5 (P2)** El plan gratuito aguanta la base; los datos se trasladan con copia y recuentos verificados.

---

## Fase 1: Preparación (lo que ya hay en la rama)

**Objetivo**: dejar verificado lo ya hecho antes de construir encima

- [X] T001 Verificar el esquema `migrations/20261215170000_garmin.sql` frente a `backend/db/schema.sql`: mismas 18
  tablas, índices, restricciones, RLS y `REVOKE`; el relleno de `detalle_compacto` no hace falta (mapa §5)
- [X] T002 [P] Verificar `backend-node/apuntes.mts` y `backend-node/api.mts` (notas, comidas, peso) contra
  `backend/app/services/apuntes_service.py` y `peso_service.py`: mismos códigos, mensajes y límites. Corregidas
  cinco diferencias y propuestas tres excepciones ([excepciones.md](excepciones.md))
- [X] T003 [P] Verificar el adaptador `app/api/v1/[...path]/route.js`: sesión, cookie `__Host-garmin`, propietario
  `users.id = 1`, cabecera `X-Notas` y `Origin`. Corregidos: límite del login sin `Content-Length`, JSON roto
  (422 en vez de 503), forma de `ApiError` y `code` del 503 de autenticación; 9 casos con peticiones simuladas
- [X] T004 [P] Verificar `frontend/src/api/client.ts`: en `http` local sigue llamando a `127.0.0.1:5182` y no
  envía cookies (5180 → 5182 es otro origen); en `https` usa su propio origen

**Punto de control**: lo heredado está comprobado o tiene sus correcciones apuntadas

---

## Fase 2: Base (bloquea las historias)

**Objetivo**: viabilidad, arnés de equivalencia y el panel servido en `/`

- [X] T005 Viabilidad de Garmin en Node 24 (decisión D1 del mapa): la API personal existe pero es de solo
  lectura y no cubre todo ([research.md](research.md)). **Decisión D1 del propietario (15/12/2026): opción A**,
  la sincronización y las escrituras en Garmin siguen en el PC y escriben en la base de Amplify
- [X] T042 Modo nube de Python en `backend/app/repositories/connection.py`: con `GARMIN_DB_MODO=amplify`, el host
  de Amplify configurado, TLS `verify-full` con el almacén del sistema y el token de `aws amplifygen3 db token`
  pedido al conectar (válido una hora, nunca guardado); el modo local sigue igual. Pruebas sintéticas en
  `backend/tests/unit/` sin red. **Depende de la enmienda aprobada (T030)**
- [X] T043 `comprobar.py` (topología y privacidad): admitir el modo nube solo con esas condiciones
  (depende de T042)
- [X] T044 (se hace en T052) Retirar la sincronización de la nube: quitar `backend-node/garmin.mts`, `backend-node/sync.mts`, sus
  pruebas y `GARMIN_PERSONAL_API_KEY`; en la nube, `POST /api/v1/sync` responde 503 `sin_sincronizar` «Sincroniza
  desde el PC» (excepción E4)
- [X] T006 Verificar el plan gratuito de Amplify (D5): tamaño de la base con índices, límites de ejecución y
  margen de crecimiento; anotado en [research.md](research.md) (37 MB frente a 1 GB; pausa por inactividad a
  medir en T031)
- [ ] T007 Arnés de equivalencia en `backend-node/equivalencia/`: carga los casos de `backend/tests/golden/` y
  `backend/tests/fixtures/`, los pasa por Python (FastAPI con base sintética) y por TypeScript (PGlite) y compara
  las respuestas JSON
- [ ] T008 Validación de contrato: cada respuesta TypeScript se valida contra `docs/openapi-v1.json`
- [X] T009 Servir el React de `frontend/` desde Next.js y mostrar el login solo sin sesión (D7): `/` redirige a
  `/panel/` con sesión y enseña `app/entrar.jsx` sin ella; retirada la página provisional y `/api/v1/resumen` (D6)
- [ ] T010 Añadir `POST /api/v1/login` a `docs/openapi-v1.json` y regenerar `frontend/src/api/generated/schema`
  (D6; cambio de contrato pendiente de aprobación)

**Punto de control**: Python conecta a Amplify desde el PC, arnés listo, el panel de siempre se ve en `/`

---

## Fase 3: Historia 1 - Acceso privado (Prioridad: P1) 🎯 Mínimo viable

**Objetivo**: solo el propietario lee y escribe

**Prueba independiente**: pruebas negativas sin sesión, con otra cuenta, sin `X-Notas`, con otro `Origin`

- [ ] T011 [US1] Pruebas negativas en `backend-node/seguridad.test.mts` para todas las rutas
- [ ] T012 [US1] Comprobar que la API de datos directa de Amplify no da acceso al esquema `garmin`
  (`REVOKE`, roles y RLS en `migrations/`); corregir si lo da
- [ ] T013 [US1] Protección CSRF de las escrituras y caducidad de la cookie documentadas en `ARQUITECTURA.md`;
  cierre de sesión (`/api/v1/logout`) y freno a intentos repetidos de login si Amplify no lo da (hallado en T003)

**Punto de control**: nadie más que el propietario accede

---

## Fase 4: Historia 2 - Mismas operaciones (Prioridad: P1)

**Objetivo** (D2, aprobada el 15/12/2026): el mismo Python de `backend/` en Lambda, invocado solo por Amplify; plan
en [plan-lambda.md](plan-lambda.md). Las antiguas T014–T022 (portar a Node) quedan **sustituidas**.

**Prueba independiente**: mismas respuestas en la API local y en la entrada de Lambda para las 35 operaciones
(salvo E4); las 10 pestañas en Amplify

- [X] T047 [US2] Entrada de Lambda `backend/app/lambda_handler.py` (Mangum) y modo `GARMIN_API_MODO=lambda` en
  `settings.py`, `security.py` y `main.py`: host fijo del puente, origen de Amplify, `X-Notas`, sin hilo de
  calentamiento; el modo local igual. Pruebas sin red
- [X] T048 [US2] Rutas del PC en Lambda (sync, plan en Garmin, PDF y publicaciones): 503 `sin_sincronizar` «Solo
  desde el PC» antes de tocar Garmin, Ollama o subprocesos (E4; sustituye T027–T029 en la nube)
- [X] T049 [US2] Token por SigV4 en `connection.py` cuando hay `AMPLIFY_DATABASE_HOST` (L4), con las mismas
  defensas de T042; prueba con un servicio falso, sin red
- [X] T050 [US2] Equivalencia: las mismas peticiones a la API local y a la entrada de Lambda (en local) con base
  sintética dan respuestas idénticas; respuestas grandes comprimidas (L7)
- [X] T051 [US2] Plantilla `infra/template.yaml` (SAM) y `infra/README.md`: función `python3.14`, rol mínimo (L5),
  sin URL pública (L1), permiso de invocación solo para Amplify, registros 14 días
- [X] T052 [US2] Puente en `app/api/v1/[...path]/route.js` con `@aws-sdk/client-lambda` (L2, L8); retirar
  `backend-node/api.mts`, `apuntes.mts`, `garmin.mts`, `sync.mts` y sus pruebas (incluye T044)
- [X] T053 [US2] Enmienda menor del principio II (7.0.0 → 7.1.0), `privacidad.md` y `CLAUDE.md`: la API de Amplify
  puede ejecutar el Python de `backend/` en una Lambda privada con permisos mínimos
- [ ] T054 [US2] (desplegado el 15/12/2026; falta revisar las pestañas con sesión, tras T032) Despliegue autorizado por el propietario: `sam deploy` y despliegue de Amplify; las 10 pestañas en
  `https://garmin-claude.amplify.app` (escritorio y 375 px, sin errores) y pruebas negativas (sin sesión, otra
  cuenta, sin `X-Notas`, invocación directa sin permiso)

**Punto de control**: 31 de 35 operaciones iguales en la nube; 13, 31, 32, 34 y 35 con la excepción E4

---

## Fase 5: Historia 3 - Sincronización (Prioridad: P2)

**Objetivo** (opción A): `garmin_sync.py` y `garmin_details.py`, sin cambios de lógica, escriben desde el PC en
la base de Amplify con los mismos datos que hoy

**Prueba independiente**: con Garmin simulado, las mismas filas en una base sintética remota que en la local, sin
duplicados al repetir

- [ ] T023 [US3] Sincronizar contra una base de Amplify de prueba con Garmin simulado: mismas filas y upsert sin
  duplicados (depende de T042)
- [ ] T024 [US3] Tiempo de la sincronización con la latencia remota y la suspensión de la base tras 5 minutos sin
  tráfico; ajustar el número de conexiones si hace falta, sin quitar las pausas entre llamadas a Garmin
- [ ] T025 [US3] Aviso claro cuando la sesión de la CLI de AWS ha caducado («ejecuta `aws login`»), sin mostrar
  credenciales; `Actualizar dashboard.bat` y `Abrir dashboard.bat` siguen funcionando en el PC
- [ ] T026 [US3] El panel de la nube enseña la fecha de la última sincronización (como hoy) para saber si el PC ha
  sincronizado
- [ ] T055–T064 [US3] Sincronizar en producción (D5): tareas y diseño en [plan-sync-nube.md](plan-sync-nube.md), pendientes de aprobación del plan.

**Punto de control**: el PC sincroniza en Amplify igual que en local, sin tocar Garmin real en las pruebas

---

## Fase 6: Historia 4 - Escrituras en Garmin y PDF (Prioridad: P3)

**Objetivo** (opción A): las operaciones que tocan Garmin u Ollama siguen en el PC; la nube lo dice claramente

**Prueba independiente**: en la nube, cada una responde 503 con su mensaje; en el PC, las pruebas de Python
siguen en verde contra la base de Amplify de prueba

- [ ] T027 [US4] Plan en Garmin (31): en la nube, 503 `sin_sincronizar` «Solo desde el PC» (excepción E4); en el
  PC, Python igual que hoy
- [ ] T028 [US4] Publicaciones (33–35): igual que T027 para las escrituras; la lista de pendientes (33, lectura de
  la base) sí se porta a TypeScript
- [ ] T029 [US4] Interpretar PDF (32): en la nube 503 «Solo desde el PC» (D3); en el PC sigue Python con Ollama
- [ ] T045 [US4] La web oculta o explica los botones que en la nube solo funcionan desde el PC (sincronizar,
  plan en Garmin, PDF), sin cambiar su diseño en el modo local

**Punto de control**: 35 de 35 operaciones tratadas; 31, 32, 34 y 35 (y 13) con la excepción E4

---

## Fase 7: Historia 5 - Capacidad, despliegue y traslado (Prioridad: P2)

**Objetivo**: publicar sin coste y trasladar los datos sin pérdidas

**Prueba independiente**: despliegue de prueba con datos sintéticos; recuentos iguales tras el traslado

- [X] T030 [US5] Enmienda de la constitución (principio II), `.claude/rules/privacidad.md` y `CLAUDE.md` para el
  modo nube, sin debilitar el modo local (D4). Texto propuesto en
  [enmienda-constitucion.md](enmienda-constitucion.md). **Aprobada por el propietario el 15/12/2026**
- [ ] T046 [US5] Identidad de AWS de mínimo privilegio para el PC (solo `signin:CreateOAuth2Token`,
  `amplifygen3:Connect` y `amplifygen3:GetBranch` sobre la rama), en lugar de un rol con acceso a toda la cuenta;
  la crea el propietario con una guía en `docs/`
- [ ] T031 [US5] Despliegue de prueba en Amplify con datos sintéticos; medir duración y cuotas
- [ ] T032 [US5] Guion de traslado en `backend-node/traslado/`: copia de la base local, restauración en Amplify,
  `users.id = 1` con `username = 'auth:<id de Amplify>'` (lo exige el adaptador, T003) y reconciliación de
  recuentos por tabla. **El traslado real solo con permiso
  expreso del propietario**
- [ ] T033 [US5] Una sola fuente de escritura durante el cambio y vuelta atrás documentada

**Punto de control**: listo para el cambio real, pendiente del permiso del propietario

---

## Fase 8: Registro y cierre (fija)

**Objetivo**: proceso SDD y coherencia (reglas `sdd.md` y `coherencia.md`)

- [ ] T034 `comprobar.py coherencia` y las comprobaciones que toque el cambio, en OK
- [ ] T035 Pasar `comprobar.py ci`, las pruebas de `backend-node/` y las de `frontend/` con todo en OK, **sin
  sincronizar Garmin**
- [ ] T036 Revisar en el navegador las 10 pestañas, en escritorio y a 375 px: consola sin errores y sin scroll
  horizontal
- [ ] T037 `ARQUITECTURA.md` (y el README si cambia el uso) con cada fichero, función, pestaña o tarea nueva
- [ ] T038 `CHANGELOG.md`: entrada con la spec, ficheros y verificación
- [ ] T039 `docs/criterios.md` (una fila por `SC-`/`FR-` con veredicto y prueba), `docs/fuente/historial.json` y
  `python docs/generar.py`; `comprobar.py specs` y `docs` en OK
- [ ] T040 Pendientes fuera de alcance revisados en spec.md
- [ ] T041 `**Estado**: cerrada` en spec.md y línea de cierre en su «Registro de cambios de la spec»

---

## Dependencias y orden

- **Fase 1**: sin dependencias
- **Fase 2**: después de la 1; T042 y T043 esperan a la enmienda aprobada (T030); T007–T010 y T044 no
- **US1 y US2**: después de la base; US1 primero porque protege todo lo demás
- **US2 (Lambda)**: T047–T050 en local primero; T051–T052 después; T053 antes del despliegue; T054 al final y
  con permiso del propietario
- **US3**: después de T042; **US4**: después de US2
- **US5**: T030 y T046 primero (las decide el propietario); T031–T033 al final
- **Registro y cierre**: con todas las historias hechas

## Notas

- Commits pequeños en `feature/0103-migracion-amplify` al terminar cada tarea verificada (regla `git.md`); push,
  PR y merge solo con el «pásalo» del propietario
- Nada en Garmin Connect sin confirmación; ninguna prueba contra Garmin real
- Ningún dato personal en pruebas, commits ni documentos: solo datos sintéticos
- El modo local con Python sigue funcionando durante todo el cambio
