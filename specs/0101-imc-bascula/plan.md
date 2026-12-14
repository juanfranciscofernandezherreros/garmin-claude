# Plan de implementación: IMC en la báscula

**Carpeta**: `specs/0101-imc-bascula/` | **Fecha**: 2026-12-14 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificación `specs/0101-imc-bascula/spec.md` (aprobada)

## Resumen

El IMC es un campo opcional más de la medición: una columna nueva `imc` en `garmin.bascula`, con sus límites en el
mismo sitio que los demás, y una fila más en la lista de campos de la pestaña Peso. La página ya pinta los campos y
las columnas que le manda el backend, así que no cambia código de React: solo los tipos generados.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Python 3.14 del `.venv`; React y TypeScript en `frontend/`

**Dependencias principales**: las que hay (`fastapi`, `pydantic`, `pg8000`); ninguna nueva

**Almacenamiento**: PostgreSQL local, `garmin.bascula` ([data-model.md](data-model.md))

**Pruebas**: unitarias y de contrato del backend con dobles, integración con PostgreSQL desechable, pruebas de la web y revisión en el navegador ([quickstart.md](quickstart.md))

**Plataforma**: Windows 11; API en `127.0.0.1:5182` y página en `127.0.0.1:5180`

**Tipo de proyecto**: panel personal de entrenamiento (backend local + web)

**Objetivos de rendimiento**: N/A (una columna más en una tabla de una fila por semana)

**Restricciones**: sin datos reales en pruebas, git ni specs; sin Garmin; sin recursos externos

**Alcance**: pestaña Peso, orden `datos.py`, API de la báscula y regla `peso.md`

## Comprobación de la constitución (Constitution Check)

- I (la media): cumple; no aporta entrenamiento, es seguimiento de composición corporal.
- II (privacidad): cumple; base local, filtrado por usuario, pruebas con datos inventados.
- III (decide el usuario): cumple; plan pendiente de aprobación y migración real solo con permiso.
- IV (español): cumple.
- V (un solo sitio): cumple; el IMC se guarda como lo da la báscula y no se calcula en ningún sitio.
- VI (una interfaz): cumple; React solo pinta.
- VII (verificado y documentado): cumple; fase fija de cierre en `tasks.md`.
- VIII (Git): cumple; rama `feature/0101-imc-bascula-plan`, sin push.
- IX (agentes): cumple; Claude Code hace el flujo completo.

Repasada tras el diseño: sin cambios ni incumplimientos.

## Estructura

### Documentación (de este cambio)

```text
specs/0101-imc-bascula/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/bascula.md
└── tasks.md
```

### Código (raíz del repositorio)

```text
backend/db/schema.sql                              # columna imc
backend/db/migrations/0101_imc_bascula.sql         # nueva
backend/app/repositories/garmin_data.py            # BASCULA: límites
backend/app/domain/calculations/bascula.py         # CAMPOS: pestaña Peso
backend/app/schemas/bascula.py                     # BasculaCambio y Medicion
backend/app/schemas/formas.py                      # Bascula
backend/app/cli/datos.py                           # ayuda de la orden
backend/tests/                                     # pruebas nuevas y equivalencia
docs/openapi-v1.json, frontend/src/api/generated/schema.d.ts
frontend/tests/                                    # datos inventados con IMC
.claude/rules/peso.md                              # campo imc
```

**Decisión de estructura**: se amplía lo que hay; no hay rutas, servicios ni componentes nuevos.

## Paso a la base real y despliegue

El código nuevo pide la columna `imc` al leer: sin ella, el dashboard entero deja de cargar. Por eso, cuando el
usuario diga «pásalo» y **antes** de actualizar la carpeta principal: copia verificada de la base, aplicar
`0101_imc_bascula.sql` (es aditiva: el código anterior sigue funcionando) y después `git pull` y reinicio.
Hasta entonces no se ejecuta esta rama contra la base real.

## Relación con la 0100

La 0100 (sin integrar al escribir este plan) toca `schema.sql`, `docs/openapi-v1.json` y `schema.d.ts`. Antes de
implementar se actualiza desde `origin/main`; si la 0100 ya está dentro, se parte de ella y los ficheros
generados se vuelven a generar en lugar de resolver sus conflictos a mano.

## Seguimiento de la complejidad

Sin incumplimientos.
