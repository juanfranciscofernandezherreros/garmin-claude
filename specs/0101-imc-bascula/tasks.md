# Tareas: IMC en la báscula

**Entrada**: documentos de diseño de `specs/0101-imc-bascula/`

**Pruebas**: datos inventados; sin base real ni Garmin. Una tarea se marca `[X]` solo después de verificarla.

## Fase 1: Preparación

- [X] T001 Actualizar la rama con `origin/main` (con la 0100 si ya está dentro) y comprobar que `spec.md` y el plan constan aprobados.

## Fase 2: Base (bloquea las historias)

- [X] T002 Añadir `garmin.bascula.imc` (`data-model.md`) a `backend/db/schema.sql` y crear `backend/db/migrations/0101_imc_bascula.sql` (idempotente).
- [X] T003 Probar en PostgreSQL desechable, en `backend/tests/integration/test_repositories.py`, la migración sobre una tabla sin `imc` con filas, dos veces, sin que cambien sus valores.

## Fase 3: Historia 1 - Apuntar el IMC con la medición (P1) 🎯 Mínimo viable

**Prueba independiente**: guardar y leer una medición inventada con IMC.

- [X] T004 [US1] Añadir `"imc": (10, 80, 1)` detrás de `peso` a `BASCULA` en `backend/app/repositories/garmin_data.py` (límites de `garmin.bascula.imc`, `data-model.md`).
- [X] T005 [US1] Añadir `imc` a `BasculaCambio` y `Medicion` en `backend/app/schemas/bascula.py` y a `Bascula` en `backend/app/schemas/formas.py`.
- [X] T006 [US1] Nombrar el campo en la ayuda de `backend/app/cli/datos.py`.
- [X] T007 [US1] Cubrir guardar solo el IMC, coma decimal, redondeo, conservación y rechazo fuera de rango en `backend/tests/contract/test_peso_plan.py`.
- [X] T008 [US1] Regenerar `docs/openapi-v1.json` (`comprobar.py contrato actualizar`) y `frontend/src/api/generated/schema.d.ts` (`npm run api:types`).
- [X] T009 [US1] Añadir `imc` a los campos de `.claude/rules/peso.md` (FR-007).

## Fase 4: Historia 2 - Verlo en la pestaña Peso (P2)

**Prueba independiente**: Peso con mediciones inventadas, unas con IMC y otras sin él.

- [X] T010 [US2] Añadir `("imc", "IMC", "", 1, "menos")` detrás de `peso` a `CAMPOS` en `backend/app/domain/calculations/bascula.py`.
- [X] T011 [US2] En `backend/tests/unit/test_bascula.py`, quitar la columna `imc` al comparar con `casos_bascula.json` y probar diferencia, mejora al bajar, primera medición y mediciones sin IMC.
- [X] T012 [US2] Añadir IMC inventado a `frontend/tests/fixtures/completo/` y cubrir tarjeta e historial en las pruebas de la web, sin scroll horizontal a 375 px.

## Fase 5: Registro y cierre (fija)

- [X] T013 `comprobar.py coherencia` y `comprobar.py contrato` en OK.
- [ ] T014 `comprobar.py ci` y las pruebas de `frontend/` en OK, sin sincronizar Garmin.
- [X] T015 Revisar Peso en el navegador con datos inventados, escritorio y 375 px, sin errores de consola ni scroll horizontal.
- [X] T016 Actualizar `ARQUITECTURA.md` (migración y campo).
- [X] T017 Actualizar `CHANGELOG.md`, con el orden del paso a la base real de `plan.md`.
- [ ] T018 `docs/criterios.md` (SC-001 a SC-004), `docs/fuente/historial.json`, `python docs/generar.py`; `comprobar.py specs` y `docs` en OK.
- [X] T019 Revisar los pendientes de `spec.md`.
- [ ] T020 `**Estado**: cerrada` y línea de cierre en el registro de `spec.md`.

## Verificación (2026-12-14, datos inventados)

- `comprobar.py ci`: 17 de 18 obligatorias en OK. Falla `git` (`core.hooksPath` está como ruta absoluta, ajeno a
  este cambio); `docs`, opcional, falla por la ingeniería inversa atrasada desde la 0099 y la 0100.
- Web: tipos, lint, compilación y Playwright (59) en OK; Vitest, 117 de 118. El que falla (pestaña Plan) falla
  igual en `main` sin este cambio. `format:check` avisa en 138 ficheros de esta copia; no se ha investigado.
- T014 y T018 quedan sin marcar por esos fallos ajenos, y la spec no se cierra (T020).

## Dependencias y orden

- T001 → T002–T003 → US1 → US2 → cierre.
- T008 después de T005. T011 y T012 después de T010.
- Sin tareas en paralelo: el cambio es pequeño y lo hace un solo agente.

## Después del «pásalo» (fuera de estas tareas, con permiso)

Copia verificada de la base, migración `0101`, actualizar la carpeta principal, reiniciar el dashboard y apuntar
el IMC pendiente.
