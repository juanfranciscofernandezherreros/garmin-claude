# Plan de implementación: Comparar entrenamientos y evolución del rendimiento

**Carpeta**: `specs/0081-comparar-entrenamientos/` | **Fecha**: 2026-12-06 | **Spec**: [spec.md](spec.md) | **Rama**: `feature/0081-comparar-entrenamientos`

**Entrada**: la especificación `specs/0081-comparar-entrenamientos/spec.md` (aprobada)

**Estado del plan**: aprobado por el usuario (2026-12-06)

## Resumen

Toda la lógica de la comparación va en un fichero nuevo sin DOM, `ui/comparar.js`: qué métricas tiene cada deporte, valores, diferencias absolutas y porcentuales respecto a la actividad más antigua, color de cada fila, avisos, resumen por reglas y texto para copiar. `build_dashboard.py` lo incrusta (como `ui/actividad.js`) y solo pinta: un modo de selección en la lista de la pestaña Actividad y la pantalla de comparación en el panel de detalle que ya existe (`#dr`). La lógica se prueba con Node en un modo nuevo, `comprobar.py comparar`, con los casos de la spec (6:00 → 5:30 = −30 s/km, −8,33 %). Nada se escribe: ni Supabase ni Garmin ni ficheros, y no cambian la sincronización, `datos_dashboard.py` ni `notas_local.py`.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: JavaScript sin dependencias en `ui/` (incrustado en el HTML); Python del `.venv` para `build_dashboard.py` y `comprobar.py`

**Dependencias principales**: ninguna nueva; `navigator.clipboard` del navegador para «Copiar para Claude», con alternativa de texto seleccionable

**Almacenamiento**: ninguno nuevo. Lee las actividades que el dashboard ya trae de Supabase (`D`); la comparación vive en memoria (`st.cmp`)

**Pruebas**: `comprobar.py comparar` (nuevo, Node), `dashboard`, `navegador`, `android`, `specs`, `docs`, `reglas`, `coherencia`; generación sin sincronizar; navegador en escritorio y a 375 px, claro y oscuro

**Plataforma**: dashboard servido por `notas_local.py` (127.0.0.1:5182), abierto como fichero y APK de Cordova (mismo HTML)

**Tipo de proyecto**: panel personal (generador de HTML)

**Objetivos de rendimiento**: la comparación se abre al instante (cálculo de dos actividades; sin red)

**Restricciones**: sin red ni servicios externos (opción C de la spec); decimales con coma (`fN`, `fR`, `fP`, `fT`); colores con `var(--ok|--bad|--neutral)`; sin dos declaraciones con el mismo nombre en el `<script>`

**Alcance**: pestaña Actividad (lista y panel de detalle) de la web y la APK; `android/paridad.json` (pendiente); comprobaciones y documentación

## Comprobación de la constitución (Constitution Check)

| Principio | Antes | Después del diseño |
|---|---|---|
| I. La media manda | Cumple: la spec dice qué aporta (evolución entre tiradas y rodajes parecidos); no copia ritmos ni fechas del plan | Cumple: no lee ni escribe el plan |
| II. Privacidad | Cumple: opción C, nada sale del ordenador; el texto para Claude lo copia el usuario y no lleva nombre, fecha exacta ni lugar | Cumple: sin red, sin registros, sin guardar la comparación |
| III. Decide el usuario | Cumple: spec aprobada; este plan espera su aprobación; comparar no modifica actividades | Cumple |
| IV. En español | Cumple: textos, avisos y resumen en español con coma decimal | Cumple |
| V. Un solo sitio para cada dato | Cumple: los valores salen de las mismas actividades que el detalle; umbrales en un solo sitio (`ui/comparar.js`) | Cumple; `comprobar.py coherencia` en OK al final |
| VI. Una interfaz | Cumple: lógica en `ui/*.js` sin DOM; mismo HTML en web y APK; la nativa queda **pendiente** en `android/paridad.json` por decisión del usuario (excepción aceptada en la spec, FR-018) | Cumple con esa excepción anotada |
| VII. Verificado y documentado | Cumple: pruebas con Node, generación, navegador a 375 px y documentación en la fase de cierre | Cumple |
| VIII. Git | Cumple: rama `feature/0081-comparar-entrenamientos` desde `origin/main`, commits `feat(0081)`/`docs(0081)` | Cumple |

## Estructura

### Documentación (de este cambio)

```text
specs/0081-comparar-entrenamientos/
├── spec.md          # aprobada
├── plan.md          # este fichero
├── research.md      # decisiones de diseño
├── data-model.md    # la «comparación» que devuelve ui/comparar.js
├── quickstart.md    # cómo comprobarlo
└── tasks.md         # /speckit-tasks
```

Sin `contracts/`: no cambia la API de `notas_local.py`.

### Código (raíz del repositorio)

```text
ui/comparar.js          # NUEVO: lógica sin DOM (métricas, diferencias, colores, avisos, resumen, texto para Claude)
ui/comparar_pruebas.js  # NUEVO: casos de prueba con Node (los de la spec y los límites)
build_dashboard.py      # incrusta ui/comparar.js; botón, modo de selección y pantalla de comparación; estilos
comprobar.py            # NUEVO modo «comparar»: ejecuta las pruebas con Node
android/paridad.json    # tarjetas de la comparación en «pendiente»
ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/, specs/README.md  # cierre
```

**Decisión de estructura**: un fichero de lógica propio en lugar de ampliar `ui/actividad.js`, porque la comparación tiene sus reglas (tabla de interpretación, umbrales y resumen) y así se prueba sola; la pantalla reutiliza el panel de detalle (`#dr`) para que «Volver» se comporte igual que en el detalle de una actividad. Ver [research.md](research.md).

## Seguimiento de la complejidad

| Incumplimiento | Por qué hace falta | Alternativa más simple descartada porque |
|---|---|---|
| VI: la app nativa no replica la comparación en este cambio | Decisión del usuario en la spec (FR-018, pendiente P4) | Replicar en Kotlin ahora: el usuario lo ha dejado para otra spec; `paridad.json` lo deja visible como «pendiente» |
