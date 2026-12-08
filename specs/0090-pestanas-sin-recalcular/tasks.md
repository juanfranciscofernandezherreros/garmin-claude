# Tareas: Cambiar de pestaña sin recalcular cuando nada ha cambiado

**Entrada**: [spec.md](spec.md) y [plan.md](plan.md)

Se marcan `[X]` solo después de verificarlas.

## Fase 1: Historia 1 - Sin trabajo repetido (P1)

- [X] T001 [US1] Crear `backend/tests/unit/test_pestanas.py` con el servidor de `notas_local.py` en un puerto libre, `huella()` y `construir()` falsos y datos inventados: marca de versión; `304` sin cuerpo y sin calcular vistas; vistas calculadas una sola vez aunque pidan sin marca; defensas igual que antes (FR-001, FR-002, FR-005; SC-001, SC-002). Debe fallar antes de T002.
- [X] T002 [US1] En `notas_local.py`, versión y vistas en `_cache`, `ETag`, `If-None-Match` y `304`.
- [X] T003 [US1] En `ACTUALIZACION_WEB` de `notas_local.py`, enviar la marca, tratar `304`, repintar filtros en Actividad y recargar con `?fresco=1` (FR-004).

## Fase 2: Historia 2 - Los cambios se siguen viendo (P1)

- [X] T004 [US2] En la misma prueba: al cambiar la huella, al cambiar el día, con `?fresco=1`, tras una sincronización y tras «reiniciar», respuesta completa con versión nueva (FR-003, FR-004; SC-004).
- [X] T005 [US2] Documentar en `docs/openapi.json` `If-None-Match`, `ETag` y `304` de `/api/datos`.
- [X] T006 [US2] En el navegador, con datos inventados: cambios de pestaña sin datos nuevos y con ellos, botón de recargar, error y «Reintentar», escritorio y 375 px, sin errores de consola. Las diez pestañas con el mismo texto que antes del cambio.

## Fase 3: Registro y cierre

- [X] T007 Añadir la prueba nueva a `.claude/rules/python.md` y `docs/fuente/ficheros.json`; actualizar `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md` (una fila por `SC-`), `docs/fuente/historial.json` y `specs/README.md`; `python docs/generar.py`.
- [X] T008 `comprobar.py ci` en OK; generación con datos inventados sin sincronizar.
- [X] T009 Cerrar la spec. SC-003 y la generación con datos reales de SC-005 se miden en la carpeta principal tras el «pásalo» y quedan anotados como pendientes hasta entonces (hecho el 2026-12-08 con datos inventados).

## Dependencias

T001 → T002 → T003 → T004–T006 → T007–T009.
