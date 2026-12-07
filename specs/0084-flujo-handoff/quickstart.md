# Guía rápida de validación — Spec 0084

## Preparación

1. Abrir la copia oficial de una spec en su rama de cambio.
2. Confirmar que no hay cambios pendientes y que los hooks están activos.
3. Leer el `handoff.md` versionado de la spec.

## Handoff válido

Ejecutar el comprobador de transferencia. Resultado esperado: salida `OK`, rama y copia coincidentes, aprobaciones presentes y siguiente tarea sin completar identificada.

## Escenarios negativos

- Rama distinta de la indicada: debe fallar sin modificar archivos.
- Cambios pendientes ajenos: debe fallar y conservarlos.
- Hook inexistente o `core.hooksPath` incorrecto: debe fallar con la ruta concreta.
- Falta de aprobación: debe fallar antes de editar.
- Otro worktree usando la misma rama: debe fallar indicando la ruta.
- Handoff con tarea ya completada: debe fallar y pedir actualizarlo.

## Cierre

Ejecutar `comprobar.py specs`, `comprobar.py docs` y `comprobar.py git`. No hacer push, PR ni merge sin decir «pásalo».
