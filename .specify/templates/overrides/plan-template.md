# Plan de implementación: [CAMBIO]

**Carpeta**: `specs/[NNNN-nombre-corto]/` | **Fecha**: [FECHA] | **Spec**: [enlace]

**Entrada**: la especificación `specs/[NNNN-nombre-corto]/spec.md`

**Nota**: la rellena `/speckit-plan`. Todo en español; los nombres de ficheros, funciones y variables, como están en el código.

## Resumen

[El requisito principal y cómo se resuelve, en pocas líneas]

## Contexto técnico (Technical Context)

<!-- Valores de este proyecto; cambia solo lo que no aplique. Lo que no se sepa: NEEDS CLARIFICATION. -->

**Lenguaje/versión**: Python 3 del `.venv` (nunca el global); JavaScript sin dependencias externas en `ui/`; Kotlin y Compose en `android/`; Monkey C en `connectiq/`

**Dependencias principales**: `pg8000` (Supabase), `garminconnect`; sin recursos externos en el HTML

**Almacenamiento**: Supabase, esquema `garmin` (`datos_bd.py` y `plan_bd.py` son las únicas puertas; RLS sin políticas; todo filtrado por `usuario_actual()`)

**Pruebas**: `comprobar.py` (`plan`, `coherencia`, `dashboard`, `navegador`, `servidor`, `specs`, `docs`, `reglas`, `android`, `connectiq`, `entrenamientos`) y revisión en el navegador en escritorio y a 375 px

**Plataforma**: Windows 11 (PowerShell y Git Bash); dashboard servido por `notas_local.py` en `127.0.0.1:5182`; APK de Cordova; app nativa; reloj Forerunner 255

**Tipo de proyecto**: panel personal de entrenamiento (generador de HTML + programa local + apps)

**Objetivos de rendimiento**: [si aplica, o N/A]

**Restricciones**: sin escrituras en Garmin Connect sin confirmación; sin sincronizar al regenerar; sin datos personales en git, specs ni servicios externos

**Alcance**: [pestañas, ficheros y apps a los que llega]

## Comprobación de la constitución (Constitution Check)

*PUERTA: debe pasar antes de la investigación (fase 0) y otra vez después del diseño (fase 1).*

[Una línea por principio de `.specify/memory/constitution.md`: cumple / no aplica / incumple (y por qué, en «Seguimiento de la complejidad»)]

## Estructura

### Documentación (de este cambio)

```text
specs/[NNNN-nombre-corto]/
├── spec.md              # /speckit-specify
├── plan.md              # este fichero (/speckit-plan)
├── research.md          # fase 0 (/speckit-plan), si hace falta
├── data-model.md        # fase 1 (/speckit-plan), si cambian datos
├── quickstart.md        # fase 1 (/speckit-plan), cómo comprobarlo
├── contracts/           # fase 1 (/speckit-plan), si cambia la API de notas_local.py (docs/openapi.json)
└── tasks.md             # fase 2 (/speckit-tasks, no /speckit-plan)
```

### Código (raíz del repositorio)

<!-- Deja solo lo que toque este cambio, con rutas reales. -->

```text
build_dashboard.py      # plantilla del HTML y generación (web, APK y apps)
datos_dashboard.py      # cálculo de los datos
notas_local.py          # programa local: dashboard, notas, comidas, sincronizar
coach.py                # textos y umbrales del Resumen
plan_bd.py / datos_bd.py  # Supabase (plan y datos)
comprobar.py            # comprobaciones
ui/                     # JavaScript y CSS incrustados (plan.js común con la app nativa)
android/                # app nativa (paridad.json)
connectiq/              # app del reloj
docs/                   # ingeniería inversa (docs/fuente/ + generar.py)
```

**Decisión de estructura**: [qué ficheros cambian y por qué]

## Seguimiento de la complejidad

> **Solo si la comprobación de la constitución tiene incumplimientos que haya que justificar**

| Incumplimiento | Por qué hace falta | Alternativa más simple descartada porque |
|---|---|---|
| [principio] | [necesidad] | [motivo] |
