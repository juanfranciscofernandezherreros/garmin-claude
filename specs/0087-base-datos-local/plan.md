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
# Plan de implementación: Base de datos local configurable

**Carpeta**: `specs/0087-base-datos-local/` | **Fecha**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificación `specs/0087-base-datos-local/spec.md`

## Resumen

La aplicación aceptará una cadena de conexión local desde configuración externa, validará su presencia y formato y ofrecerá un diagnóstico seguro. La conexión local quedará separada del acceso productivo y nunca se mostrará ni se versionará.

## Contexto técnico

**Lenguaje/versión**: Python 3 del `.venv`.

**Dependencias principales**: reutilizar las dependencias de acceso a datos existentes; no añadir una dependencia hasta confirmar el motor local.

**Almacenamiento**: una base local de pruebas, aislada de Supabase y de Garmin Connect.

**Pruebas**: pruebas automatizadas con configuración válida, ausente, inválida e inaccesible; `comprobar.py specs`, `comprobar.py reglas` y `comprobar.py git`.

**Plataforma**: Windows 11 y PowerShell.

**Tipo de proyecto**: panel personal de entrenamiento.

**Objetivos de rendimiento**: la comprobación de conexión debe terminar en un tiempo razonable para desarrollo local; no se fija un umbral de producción.

**Restricciones**: no leer ni modificar datos reales; no incluir credenciales; no usar conexión remota como respaldo silencioso; no sincronizar durante las pruebas.

**Alcance**: configuración local, módulo de conexión, validación y pruebas. Fuera de alcance quedan la provisión del motor y la migración de datos reales.

## Comprobación de la constitución

- I. La media maratón manda: no aplica funcionalmente; el cambio solo habilita pruebas del panel.
- II. Privacidad: cumple; secretos y datos reales permanecen fuera del repositorio.
- III. Decide el usuario: cumple; no se implementa ni se conecta a servicios reales sin autorización.
- IV. En español: cumple.
- V. Un solo sitio para cada dato: cumple; la configuración local tendrá una fuente externa definida.
- VI. Una interfaz, todas las salidas: no aplica; no cambia la interfaz.
- VII. Verificado y documentado: cumple; incluye pruebas y documentación del uso local.
- VIII. Git: cumple; rama propia, hooks activos y commits por fase.
- IX. Colaboración: cumple; Codex prepara artefactos y Claude Code implementará tras aprobación del plan.

## Estructura

```text
specs/0087-base-datos-local/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

### Código previsto

```text
configuracion local no versionada # cadena de conexión
datos_bd.py o módulo aislado    # acceso según el motor confirmado
comprobar.py                     # validaciones sin datos reales
docs/                            # instrucciones de configuración segura
```

**Decisión de estructura**: mantener el acceso local encapsulado y no mezclarlo con el flujo productivo hasta que el motor y el esquema estén definidos.

## Seguimiento de la complejidad

No hay incumplimientos que justificar.
