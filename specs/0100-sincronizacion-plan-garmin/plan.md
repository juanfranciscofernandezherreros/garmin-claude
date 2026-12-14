# Plan de implementación: descargar y sincronizar el plan con Garmin

**Carpeta**: `specs/0100-sincronizacion-plan-garmin/` | **Fecha**: 2026-12-13 | **Spec**: [spec.md](spec.md)

**Estado**: aprobado por el propietario el 2026-12-13

## Resumen

Se separan dos flujos: descargar el calendario de Garmin como copia local de solo lectura y comparar/aplicar cambios mediante una sincronización explícita. La descarga conserva una instantánea identificable; la comparación produce diferencias y conflictos; la aplicación requiere selección y confirmación, mantiene idempotencia y deja los resultados inciertos bloqueados para no duplicar sesiones.

## Contexto técnico

**Lenguaje/versión**: Python 3 del `.venv`; React y TypeScript en `frontend/`.

**Dependencias principales**: FastAPI, pg8000 y garminconnect; sin recursos externos en la web.

**Almacenamiento**: PostgreSQL local, esquema `garmin`; los repositorios son la única puerta y todo se filtra por `usuario_actual()`.

**Pruebas**: `comprobar.py`, pruebas backend con dobles y PostgreSQL desechable, Vitest, tipos, lint, compilación, Playwright, axe y revisión a 375 px.

**Objetivos de rendimiento**: descarga y comparación en menos de 5 segundos con 1.000 sesiones sintéticas; aplicación por operaciones individuales sin mantener bloqueos durante llamadas a Garmin.

**Restricciones**: sin escrituras en Garmin sin confirmación; sin sincronizar al abrir o regenerar; sin datos personales en git, specs, logs o servicios externos.

**Alcance**: PLAN y nueva vista/estado de sincronización; API local, repositorios, migración, integración Garmin simulable, contratos y pruebas. No incluye actividades, objetivos, nutrición, peso ni notas.

## Comprobación de la constitución

- I. Cumple: conserva la media maratón como objetivo y no recalcula el plan.
- II. Cumple: datos locales, aislamiento por usuario, sin credenciales ni datos personales en artefactos.
- III. Cumple: las escrituras externas requieren decisión explícita.
- IV. Cumple: documentación y mensajes en español.
- V. Cumple: identidad estable y clasificación única evitan contradicciones.
- VI. Cumple: la única interfaz sigue siendo React conectado a la API local.
- VII. Cumple: se prevén pruebas sintéticas; lo real queda pendiente y explícito.
- VIII. Cumple: rama propia, commits por fase y sin push o merge sin permiso.
- IX. Cumple: Codex especifica y planifica; Claude Code implementará y verificará tras las aprobaciones.

## Fases de diseño

### Fase 0: investigación

- Separar descarga, comparación y aplicación.
- Usar identidad externa cuando exista y reglas conservadoras en su ausencia.
- Tratar interrupciones posteriores a una escritura como resultado incierto.
- Guardar solo el resumen necesario para recuperación e idempotencia.

### Fase 1: diseño

- `research.md`: decisiones y alternativas.
- `data-model.md`: copia Garmin, diferencias, operaciones y estados.
- `contracts/plan-garmin.md`: operaciones de lectura, comparación, aplicación y resolución.
- `quickstart.md`: validación con datos sintéticos, PostgreSQL desechable y Garmin simulado.

## Estructura prevista

```text
specs/0100-sincronizacion-plan-garmin/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/plan-garmin.md
└── tasks.md

backend/app/api/                 # endpoints de descarga, comparación y aplicación
backend/app/services/            # casos de uso y estados
backend/app/repositories/        # persistencia filtrada por usuario
backend/app/integrations/        # adaptador Garmin y doble de pruebas
backend/db/                      # esquema y migración
backend/tests/                   # pruebas sintéticas e integración efímera
frontend/src/                    # PLAN, diferencias, confirmación y estado
frontend/tests/                  # unitarias, navegador y accesibilidad
```

**Decisión de estructura**: la consulta, comparación y aplicación serán capas separadas. Abrir PLAN nunca escribirá en Garmin. La integración externa quedará aislada para que todas las pruebas usen Garmin simulado. La aplicación operará por diferencias seleccionadas y solo podrá crear, actualizar o marcar como cancelada; no habrá borrado físico automático.

## Puertas

- La spec queda en `aprobada` tras la aprobación explícita del propietario.
- Este plan queda aprobado y permite generar `tasks.md`.
- La implementación no comienza con este plan; requiere aprobación de spec y plan.
