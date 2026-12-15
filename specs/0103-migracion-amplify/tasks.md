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
- **US3 (P2)** La sincronización recupera la sesión sola, no duplica y avisa si hay que autenticar de nuevo.
- **US4 (P3)** Las escrituras en Garmin piden la misma confirmación; el PDF con Ollama sigue en local.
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

- [ ] T005 Viabilidad de Garmin en Node 24 (decisión D1 del mapa): comprobar si existe el acceso por clave
  personal de `backend-node/garmin.mts`; si no, prototipo del flujo de tokens de `garth` con almacenamiento
  cifrado en servidor. Sin llamadas de escritura. **Si no hay vía gratuita, se para y se consulta al propietario**.
  Resultado: la API personal existe pero es de solo lectura y no cubre todo; **parada, pendiente de la decisión
  D1** (opciones A–D en [research.md](research.md))
- [X] T006 Verificar el plan gratuito de Amplify (D5): tamaño de la base con índices, límites de ejecución y
  margen de crecimiento; anotado en [research.md](research.md) (37 MB frente a 1 GB; pausa por inactividad a
  medir en T031)
- [ ] T007 Arnés de equivalencia en `backend-node/equivalencia/`: carga los casos de `backend/tests/golden/` y
  `backend/tests/fixtures/`, los pasa por Python (FastAPI con base sintética) y por TypeScript (PGlite) y compara
  las respuestas JSON
- [ ] T008 Validación de contrato: cada respuesta TypeScript se valida contra `docs/openapi-v1.json`
- [ ] T009 Servir el React de `frontend/` en `/` desde Next.js (`app/`, `next.config.mjs`) y mostrar el login solo
  sin sesión (D7); retirar la página provisional `app/page.jsx` y la ruta `/api/v1/resumen` (D6)
- [ ] T010 Añadir `POST /api/v1/login` a `docs/openapi-v1.json` y regenerar `frontend/src/api/generated/schema`
  (D6; cambio de contrato pendiente de aprobación)

**Punto de control**: Garmin viable y gratuito, arnés listo, el panel de siempre se ve en `/`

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

**Objetivo**: las 22 operaciones que faltan, con la misma salida que Python

**Prueba independiente**: el arnés de T007 en verde para cada operación

- [ ] T014 [P] [US2] Báscula (operaciones 14–16) en `backend-node/bascula.mts`, desde `bascula_service.py` y
  `calculations/bascula.py`
- [ ] T015 [P] [US2] Seguimiento (17–19) en `backend-node/seguimiento.mts`, desde `repositories/seguimiento.py`
- [ ] T016 [US2] Plan: lectura y escrituras (20–23) en `backend-node/plan/`, desde `plan_service.py`,
  `plan_validacion.py` y `plan_formato.py`, con su historial
- [ ] T017 [US2] Cálculos de dominio en `backend-node/calculos/`, uno por fichero de
  `backend/app/domain/calculations/` (formato en español, salud, forma, agenda, resumen, nutrición, peso,
  actividad, comparar, coherencia, plan diario, semanal y pasos)
- [ ] T018 [US2] Vistas (27) y ficha de actividad (28) en `backend-node/vistas.mts`, desde `vistas_service.py` y
  `proyeccion_vistas.py` (depende de T017)
- [ ] T019 [US2] Dashboard (26) con ETag y caché, y estado (30), desde `dashboard_service.py` y
  `dashboard_cache.py` (depende de T018)
- [ ] T020 [US2] Comparación (29) desde `calculations/comparar.py` (depende de T017)
- [ ] T021 [US2] Recálculo (24–25) desde `recalculo_service.py` (depende de T016 y T017)
- [ ] T022 [US2] Las 10 pestañas en el navegador contra la API TypeScript con datos sintéticos: escritorio y
  375 px, consola sin errores, mismas cifras que con Python

**Punto de control**: 34 de 35 operaciones equivalentes (la 32 se trata en US4)

---

## Fase 5: Historia 3 - Sincronización (Prioridad: P2)

**Objetivo**: `POST /api/v1/sync` hace lo mismo que `garmin_sync.py` y `garmin_details.py`

**Prueba independiente**: respuestas de Garmin simuladas; mismas filas que Python y ningún duplicado

- [ ] T023 [US3] Métricas diarias (stats, sueño, pulso, estrés, body battery, VFC, respiración, pasos,
  disposición) en `backend-node/sync.mts`, desde `sync_service.py`
- [ ] T024 [US3] Detalles de actividad (parciales, zonas, series, detalle, tiempo) y relleno de huecos
- [ ] T025 [US3] Material, estado de entrenamiento, umbral de lactato, predicciones y VO2 máx.
- [ ] T026 [US3] Renovación de sesión y aviso de «hay que autenticar de nuevo» sin exponer tokens al navegador

**Punto de control**: la sincronización equivale a la de Python sin tocar Garmin real en las pruebas

---

## Fase 6: Historia 4 - Escrituras en Garmin y PDF (Prioridad: P3)

**Objetivo**: mismas confirmaciones; PDF solo en local

**Prueba independiente**: cliente de Garmin simulado; ninguna llamada real

- [ ] T027 [US4] Sincronización del plan con Garmin (31) desde `sincronizacion_plan.py` y `garmin_plan.py`, con
  la misma confirmación
- [ ] T028 [US4] Publicaciones (33–35) desde `publicacion_entrenamiento.py`, con idempotencia
- [ ] T029 [US4] Interpretar PDF (32): en la nube responde «no disponible» con el error del contrato; en local
  sigue Python con Ollama (D3)

**Punto de control**: 35 de 35 operaciones tratadas; la 32 con su excepción anotada

---

## Fase 7: Historia 5 - Capacidad, despliegue y traslado (Prioridad: P2)

**Objetivo**: publicar sin coste y trasladar los datos sin pérdidas

**Prueba independiente**: despliegue de prueba con datos sintéticos; recuentos iguales tras el traslado

- [ ] T030 [US5] Enmienda de la constitución (principio II) y de `.claude/rules/privacidad.md` para la variante
  nube, sin debilitar el modo local (D4). **Requiere aprobación del propietario**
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
- **Fase 2**: después de la 1; T005 y T006 deciden si se sigue
- **US1 y US2**: después de la base; US1 primero porque protege todo lo demás
- **US3**: después de T005; **US4**: después de US2 y US3
- **US5**: T030 puede ir en cualquier momento; T031–T033 al final
- **Registro y cierre**: con todas las historias hechas

## Notas

- Commits pequeños en `feature/0103-migracion-amplify` al terminar cada tarea verificada (regla `git.md`); push,
  PR y merge solo con el «pásalo» del propietario
- Nada en Garmin Connect sin confirmación; ninguna prueba contra Garmin real
- Ningún dato personal en pruebas, commits ni documentos: solo datos sintéticos
- El modo local con Python sigue funcionando durante todo el cambio
