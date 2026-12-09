# 0033 — App Android nativa en Kotlin y Jetpack Compose, fase 1: Hoy, Agenda y Plan (SDD)

- **Estado:** sustituida (retirada por la spec 0095)
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** carpeta nueva `android/` (proyecto Gradle en Kotlin); `ui/plan.js` y `ui/exportar_app.js` (nuevos), `build_dashboard.py`, `comprobar.py`, `Actualizar dashboard.bat`, `run_sync.bat`, `.gitignore`, `CLAUDE.md`, reglas `interfaz.md`, `lanzadores.md` y `python.md`, skill `actualizar-dashboard`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La APK de Cordova (spec 0032) es el dashboard web dentro de un WebView: funciona, pero no se ve ni se maneja como una app de Android. Quieres una app nativa, con pantallas en Kotlin, que conviva con la de Cordova.

## Objetivo

Una segunda app, «Entrenamientos», hecha en Kotlin con Jetpack Compose (Material 3), que enseña con pantallas nativas lo que más se consulta desde el móvil: qué toca hoy, la agenda y el plan. Los **datos** le llegan solos en cada generación; las **pantallas** se mantienen a mano en Kotlin.

## Alcance

**Incluye:**
- **Proyecto en `android/`:** Gradle con *wrapper*, Kotlin, Compose y Material 3, `minSdk 26`, `targetSdk 36`. Id `com.misentrenamientos.nativa`, distinto del de Cordova: las dos apps se instalan a la vez. Icono propio (el pulso sobre azul, con otro tono para distinguirla).
- **Una sola lógica del plan (refactor sin cambio visible):** `dayPlan()`, `steps()`, `nutDay()` y sus constantes (`COL`, `ICO`, `TX`, `TS`, `TF`, `FR`, `TPL`) salen de `build_dashboard.py` a `ui/plan.js`, que se incrusta en el HTML en el mismo sitio que ahora (como `ui/mobile.js`). El dashboard funciona igual.
- **Exportación de datos:** `ui/exportar_app.js` ejecuta `ui/plan.js` con Node sobre los mismos datos del dashboard y escribe `android/app/src/main/assets/datos.json`. Lo llama `build_dashboard.py` al terminar. Contiene:
  - `version` del formato y fecha de generación;
  - `agenda`: cada día del plan con tipo, color, icono, título, km, semana, fase, pasos de «Qué hacer» y alimentación;
  - `hechas`: actividades por día (tipo, nombre, distancia, duración, FC media);
  - `semanas` y `carreras` del plan;
  - `resumen`: veredicto y frases de `coach.py` (`PL.coach`).
- **Pantallas nativas** con barra de navegación inferior de Material 3:
  - **Hoy:** sesión del día con sus pasos, lo que ya está hecho, próxima carrera con cuenta atrás, km de la semana frente al plan y el veredicto del Resumen.
  - **Agenda:** semanas desplegables (las dos primeras abiertas), cada día con su color y su icono; al tocar un día, su ficha (Qué hacer, alimentación y hecho).
  - **Plan:** fases, semanas con km y sesión clave, y carreras.
  - Tema claro y oscuro del sistema, en español, sin conexión.
- **Compilación al actualizar:** `android/compilar.ps1`, igual que el de Cordova: comprueba Java y el SDK (sale con 3 si faltan), comprueba `datos.json`, compila con `gradlew assembleDebug`, deja `android/dist/Entrenamientos.apk` y la instala con `adb` si hay un móvil conectado. Paso [7/7] en `Actualizar dashboard.bat` y al final de `run_sync.bat`; si falla, avisan y siguen.
- **Comprobación:** modo `comprobar.py android`: `datos.json` existe, es de la última generación, tiene la `version` que espera la app y los apartados completos, no tiene recursos externos y no está en git.
- **Privacidad:** a `.gitignore`, `android/app/src/main/assets/datos.json`, `android/dist/`, `android/build/`, `android/app/build/`, `android/.gradle/` y `android/local.properties`.
- **Reglas y documentación:** `interfaz.md` (un cambio en Hoy, Agenda o Plan del dashboard se lleva también a la app nativa, o va a su backlog), `lanzadores.md` (paso 7), `CLAUDE.md`, skill `actualizar-dashboard`, README, ARQUITECTURA e ingeniería inversa.

**No incluye (fases siguientes, en el backlog):**
- Pantallas Resumen completo, Forma (gráficas), Actividad (lista y detalle) y Nutrición.
- Franja «Cómo estás» (sueño, VFC, pulso y Body Battery), que hoy calcula `recovery()` en JavaScript.
- Widget de pantalla de inicio y notificaciones.
- Retirar la app de Cordova.

## Criterios de aceptación

- [x] CA1 — Tras sacar la lógica a `ui/plan.js`, el dashboard es igual: `comprobar.py dashboard` y `navegador` OK y la agenda y las fichas de una semana coinciden con las de antes.
- [x] CA2 — `build_dashboard.py` escribe `datos.json` y `comprobar.py android` da OK; sus días y pasos coinciden con los que pinta el dashboard.
- [x] CA3 — `android/compilar.ps1` genera `android/dist/Entrenamientos.apk`.
- [x] CA4 — Las pantallas Hoy, Agenda (con ficha de día) y Plan muestran los datos de `datos.json`, en claro y en oscuro, sin conexión (comprobado en el emulador o en el móvil con capturas).
- [x] CA5 — La app nativa y la de Cordova se instalan a la vez (ids distintos).
- [x] CA6 — `Actualizar dashboard.bat` hace los siete pasos; sin Java o sin SDK, avisa, salta el paso 7 y termina con código 0.
- [x] CA7 — `git status` no muestra `datos.json`, `build` ni `dist`; ningún fichero subido lleva datos personales.
- [x] CA8 — `comprobar.py reglas`, `specs` y `docs` OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Por qué `ui/plan.js`:** la decisión de qué toca cada día (`dayPlan()`) y sus textos (`steps()`) solo existen en JavaScript. Reescribirlos en Kotlin daría dos versiones que se separarían con el primer cambio del plan. Con un único fichero, el dashboard lo incrusta y Node lo ejecuta para la app: un cambio de plan llega a las dos sin tocar Kotlin.
- **Datos en `assets`:** la app es una instantánea, como la de Cordova. Se lee `datos.json` con `kotlinx.serialization` al abrir.
- **Estructura Kotlin:** `MainActivity` → `App()` con `NavigationBar` (Hoy, Agenda, Plan) y `NavHost`; `datos/Datos.kt` (modelos y carga), `ui/HoyPantalla.kt`, `ui/AgendaPantalla.kt`, `ui/FichaDia.kt`, `ui/PlanPantalla.kt`, `ui/Tema.kt` (colores del dashboard, `dynamicColor` desactivado para que coincidan).
- **Versión del formato:** `datos.json` lleva `version`; si la app espera otra, muestra un aviso en vez de fallar.
- **Alternativa descartada:** que la app lea los JSON de `data/` y rehaga el cálculo en Kotlin. Duplicaría `build_dashboard.py` y `coach.py`.
- Gradle descarga la primera vez Compose y el plugin de Android (varios cientos de MB). El SDK 36 y el JDK 21 ya están instalados.

## Riesgos y datos sensibles

- `datos.json` y la APK llevan datos de salud: `.gitignore` y `comprobar.py android` (falla si entran en git).
- El refactor de `ui/plan.js` toca el corazón de la Agenda: se compara la salida de `dayPlan()` y `steps()` de todas las fechas antes y después (CA1).
- Las pantallas nativas no se actualizan solas con un cambio de interfaz del dashboard: la regla `interfaz.md` obliga a llevarlo o a apuntarlo en el backlog.
- Sin móvil ni emulador no se puede ver la app: CA4 se comprueba con el emulador del SDK si está, o con tu móvil.

## Verificación

- CA1: volcar `dayPlan()` y `steps()` de todas las fechas con Node antes y después del refactor y compararlos; `comprobar.py dashboard` y `navegador`.
- CA2: `build_dashboard.py` + `comprobar.py android`; comparar tres fechas con la ficha del dashboard.
- CA3, CA6: `android/compilar.ps1` y `Actualizar dashboard.bat`, también sin Java en el `PATH`.
- CA4, CA5: emulador o móvil, con capturas de las tres pantallas en claro y oscuro y la lista de apps instaladas.
- CA7: `git status --ignored`, `git check-ignore`.
- CA8: `comprobar.py reglas`, `specs`, `docs`.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — Navegación con estado (`rememberSaveable`) en vez de `NavHost`: tres pestañas y una ficha no necesitan la librería de navegación. Mismo comportamiento, una dependencia menos.
- 2026-11-25 — `comprobar.py plan` lee `ui/plan.js` además de `build_dashboard.py`; `comprobar.py reglas` salta el `gradlew.bat` generado y los compilados de `android/`.
- 2026-11-25 — Probada en el emulador (Pixel 7, Android 16). Dos correcciones vistas en las capturas: la franja de color de las tarjetas se dibuja con `drawBehind` (con `IntrinsicSize` dejaba un hueco grande), y «Esta semana» suma los km de los días como `hero()` del dashboard (antes usaba el objetivo semanal y no coincidía). Cerrada.
- 2026-12-09 — retirada por la spec 0095: la aplicación que describe se eliminó del producto; esta spec se conserva como historia sin reescribir.
