---

description: "Tareas de la spec 0107"
---

# Tareas: Sincronización del propietario con la API personal de Garmin

**Entrada**: `specs/0107-api-personal-garmin/` (spec.md, plan.md)

**Pruebas**: por decisión del propietario, las pruebas de aceptación van todas al final (fase 6). La comprobación de conexión (T004) y la medición de formas (T005) no son pruebas de aceptación: son diagnósticos previos imprescindibles. Las dudas que surjan se preguntan al propietario de forma interactiva.

**Organización**: por historia. Se marca `[X]` solo después de verificar.

## Fase 1: Preparación

- [X] T001 `.env.example` con `GARMIN_PERSONAL_API_KEY=` y `GARMIN_PERSONAL_API_KEY_CADUCA=` (sin valores reales) y `.gitignore` con `specs/0107-api-personal-garmin/formas/`
- [X] T002 Esqueleto de `backend/app/integrations/garmin_personal.py`: `ClientePersonal` con `_token()` (POST con `Authorization: ApiKey`, token en memoria, renovar una vez ante 401) y errores `ClaveRechazada`, `Limitado` y `FalloPersonal` sin texto de Garmin

---

## Fase 2: Historia 1 - Comprobar que la clave conecta (P1) 🎯

**Objetivo**: saber que la clave sirve y qué devuelve Garmin antes de tocar la sincronización.

- [X] T003 [US1] `backend/app/cli/garmin_personal.py comprobar`: token + actividades de 7 días, «Conexión correcta: N actividades» o el fallo; sin abrir la base
- [X] T003b [US1] Nube: `POST /api/v1/garmin-personal/comprobacion` (solo propietario: `security.py`, `autorizacion.mjs`, matriz de 0106), clave en `CLAVE_PERSONAL` (`lambda_handler.py`, `route.js`, `settings.con_clave_personal_garmin`) y tarjeta «Comprobar Garmin» en Cuenta (`GarminPersonal.tsx`)
- [ ] T004a Recrear el entorno de preview de Amplify (consola de AWS, con el propietario) y desplegar la rama
- [ ] T004 [US1] **Propietario**: crear la clave en Garmin Connect, ponerla como secretos `GARMIN_PERSONAL_API_KEY` y `GARMIN_PERSONAL_API_KEY_CADUCA` en Amplify y pulsar «Comprobar Garmin»; apuntar el resultado (sin la clave) en `research.md`
- [ ] T005 [US1] Formas (nombres y tipos de campos, nunca valores) de cada endpoint, en la respuesta de «Comprobar Garmin» (en el PC, `garmin_personal.py formas`); `research.md` recoge la correspondencia con lo que guarda la base y qué apartados se quedan en el método actual (FR-005)

**Punto de control**: la clave conecta y la correspondencia de campos está decidida (preguntas al propietario si algo no encaja)

---

## Fase 3: Historia 2 - Sincronización mixta (P1)

- [ ] T006 [US2] Métodos de `ClientePersonal` para los apartados de `CUBIERTOS` según `research.md`, con la adaptación a la forma actual, en `backend/app/integrations/garmin_personal.py`
- [ ] T007 [US2] `ClienteMixto` (enrutado por `CUBIERTOS`, cliente actual abierto al primer uso, `ApartadoNoDisponible`, `saltados`) en el mismo fichero
- [ ] T008 [US2] `garmin_client.conectar_mixto(tokens)` y su uso en `backend/app/cli/garmin_sync.py` y `garmin_details.py`; sin clave, `conectar()` como hoy (FR-007)
- [ ] T009 [US2] `backend/app/services/sync_service.py`: «Saltado: …» en el resumen y paro sin reintentos ante `ClaveRechazada` o `Limitado` (FR-006, FR-009)
- [ ] T010 [US2] Nube: `app/api/v1/[...path]/route.js` añade `clave_personal_garmin` y `caducidad_clave_garmin` solo en `POST /api/v1/sync` del propietario; `backend/app/lambda_handler.py` y `backend/app/services/sync_nube.py` construyen el cliente mixto con el actual por usuario y contraseña
- [ ] T011 [US2] `infra/README.md`: los secretos `GARMIN_PERSONAL_API_KEY` y `GARMIN_PERSONAL_API_KEY_CADUCA` de Amplify, que pone el propietario

**Punto de control**: con y sin clave, la sincronización termina; los saltados se listan

---

## Fase 4: Historia 3 - Aviso de caducidad (P2)

- [ ] T012 [US3] Marca `_clave_garmin` en `garmin.metricas` (estado, caduca, cuando) escrita en cada sincronización con la API personal
- [ ] T013 [US3] `garmin_clave` en `cuenta_service.perfil()` y `backend/app/schemas/cuenta.py` solo para el propietario; regenerar `docs/openapi-v1.json` y los tipos de `frontend/`
- [ ] T014 [US3] Aviso en `frontend/src/components/layout/AppLayout.tsx` (7 días o menos, caducada o rechazada) con el enlace para renovarla

---

## Fase 5: Revisión del propietario con sus datos

- [ ] T015 **Propietario**: sincronizar desde el PC con la clave y revisar Hoy, Forma, Actividad y Peso frente a lo de antes; luego, tras el despliegue autorizado, la sincronización de la nube

---

## Fase 6: Pruebas (al final, por decisión del propietario)

- [ ] T016 [P] `backend/tests/unit/test_garmin_personal_0107.py`: token y renovación, errores sin texto, adaptaciones con respuestas sintéticas, `ClienteMixto` (enrutado, saltados, sin reintentar), sin clave igual que hoy (SC-002, SC-003)
- [ ] T017 [P] Prueba de que la clave y el token no aparecen en registros, errores ni respuestas (SC-005)
- [ ] T018 [P] `app/_lib/`: la clave personal solo va en `POST /api/v1/sync` de la cuenta propietaria
- [ ] T019 [P] Vitest y Playwright del aviso (a 7 días, caducada, otra cuenta sin aviso; escritorio y 375 px) (SC-004)

---

## Fase 7: Registro y cierre (fija)

- [ ] T020 `comprobar.py coherencia` y las comprobaciones que toque el cambio, en OK
- [ ] T021 `comprobar.py ci`, las pruebas de `frontend/` y `node --test app/_lib/` con todo en OK, **sin sincronizar Garmin** (SC-006)
- [ ] T022 Revisar en el navegador la cabecera con el aviso, en escritorio y a 375 px: consola sin errores y sin scroll horizontal
- [ ] T023 `ARQUITECTURA.md` (y el README por la clave en `.env`) con los ficheros y funciones nuevos
- [ ] T024 `CHANGELOG.md`: entrada con la spec, ficheros y verificación
- [ ] T025 `docs/criterios.md` (una fila por `SC-`), `docs/fuente/historial.json` y `python docs/generar.py`; `comprobar.py specs` y `docs` en OK
- [ ] T026 Pendientes fuera de alcance revisados en spec.md
- [ ] T027 `**Estado**: cerrada` en spec.md y línea de cierre en su «Registro de cambios de la spec»

---

## Dependencias y orden

- Fase 1 → Fase 2 (T004 y T005 necesitan al propietario) → Fases 3 y 4 → Fase 5 → Fase 6 → Fase 7
- T006 depende de T005 (la correspondencia de campos)
- T010 depende de T007; T013 de T012; T014 de T013

## Notas

- Commits en `feature/0107-api-personal-garmin` al terminar cada fase; push, PR y merge solo con el «pásalo»
- Nada se escribe en Garmin Connect; nunca `--borrar-eliminadas`
- La clave no se pega en el chat: la pone el propietario en `.env` y en Amplify
