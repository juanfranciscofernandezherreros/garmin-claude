# 0059 — App del reloj en Connect IQ (SDD)

- **Estado:** descartada (retirada por la spec 0095)
- **Fecha:** 2026-11-29
- **Tipo:** funcionalidad
- **Afecta a:** carpeta nueva `connectiq/` (Monkey C), `build_dashboard.py` (exporta los datos del reloj), `.gitignore`, `comprobar.py` (comprobación `connectiq`), regla `lanzadores.md` y regla nueva `connectiq.md`, `CLAUDE.md`, README, ARQUITECTURA, CHANGELOG, `docs/criterios.md` y `docs/fuente/`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El plan, el Resumen del entrenador y los datos de forma solo se ven en el dashboard, la APK y la app nativa, es decir, en el ordenador o en el móvil. Lo que se lleva encima durante el día y al salir a correr es el reloj, y en él no hay nada de eso: hay que sacar el móvil para saber qué toca hoy, qué dice el entrenador, cómo va la semana o cuánto falta para la carrera.

## Objetivo

En el Forerunner 255 hay una app propia, «Plan», hecha en Monkey C (Connect IQ) dentro de este repositorio, con todos los datos de entrenamiento que caben en el reloj: la sesión de hoy en las vistas rápidas (glances) y, al abrir la app, el Resumen del entrenador, la semana del plan con los pasos de cada sesión, la próxima carrera y la forma (recuperación, sueño, VO2máx y predicciones). Funciona sin móvil ni red: los datos van dentro de la app y se renuevan al volver a compilar e instalar.

## Alcance

**Incluye:**
- **Carpeta `connectiq/`** con la estructura estándar de Connect IQ:
  ```
  connectiq/
  ├── manifest.xml        tipo watch-app con vista rápida (glance), productos fr255 y fr255m
  ├── monkey.jungle       proyecto para el compilador monkeyc
  ├── compilar.ps1        compila el .prg con el SDK y la clave de desarrollador
  ├── README.md           requisitos, compilación e instalación por USB
  ├── source/             App.mc, Datos.mc, VistaRapida.mc (glance), Menu.mc y una vista por pantalla
  └── resources/
      ├── strings/strings.xml     textos fijos en español
      ├── drawables/              icono del lanzador
      └── jsonData/reloj.json     datos (generado, fuera de git)
  ```
- **Lo que enseña la app** (pantalla redonda MIP de 260 × 260, 64 colores). Al abrirla, un menú con estas pantallas:
  1. **Vista rápida (glance):** la sesión de hoy en una o dos líneas (tipo con su color, título y km) y si ya está hecha. Si hoy es descanso, «Descanso».
  2. **Hoy:** la sesión del día con título, km, fase y semana del plan, si está hecha, y debajo sus pasos (se desplaza con arriba/abajo).
  3. **Resumen:** el veredicto del entrenador (título y color), sus frases, prioridades y lo que hay que vigilar, tal como los da `coach.py` (sin lógica nueva en el reloj).
  4. **Semana:** con arriba/abajo, los días de la semana del plan (lunes a domingo) con tipo, km y marca de hecho; km hechos frente a previstos; con START, los pasos del día.
  5. **Sesión:** los pasos de la sesión (los mismos textos que la ficha del dashboard, `steps()` de `ui/plan.js`), con desplazamiento.
  6. **Carreras:** la próxima carrera con nombre, distancia y días que faltan, y las siguientes en lista; fase actual del plan.
  7. **Forma:** recuperación y pasos de hoy, sueño de los últimos 7 días, VO2máx y predicciones de carrera, como en la pestaña Forma.
- **Datos incrustados al compilar:** `build_dashboard.py` escribe `connectiq/resources/jsonData/reloj.json` a partir del `datos.json` que ya exporta `ui/exportar_app.js` (misma lógica que el dashboard): días desde el lunes de la semana actual hasta 4 semanas después, Resumen, cumplimiento de la semana, carreras futuras y forma. Solo los campos que pinta el reloj, para no pasar de su memoria. No lleva la lista de actividades ni el peso.
- **Compilación a mano:** `connectiq/compilar.ps1` busca el SDK de Connect IQ instalado con el SDK Manager y la clave de desarrollador, compila con `monkeyc -d fr255 -f monkey.jungle -y <clave> -o connectiq/bin/Plan.prg` y dice dónde ha quedado el `.prg`. La instalación es copiar el `.prg` a `GARMIN\APPS` del reloj por USB; el README de la carpeta lo explica paso a paso.
- **Fuera de git** (`.gitignore`): `connectiq/bin/`, `*.prg`, `*.prg.debug.xml`, `*.iq`, `*.der`, `*.pem` y `connectiq/resources/jsonData/` entera (`reloj.json` y `hoy.json` llevan el plan y datos de salud). La clave se guarda fuera del repositorio (por defecto `%USERPROFILE%\.connectiq\developer_key.der`).
- **Comprobación `comprobar.py connectiq`:** que la estructura y el `manifest.xml` están (tipo, productos, sin permisos), que `reloj.json` tiene el formato esperado, que no lleva peso ni actividades, que su tamaño está por debajo del límite fijado y que está en `.gitignore`. No compila (no hay SDK en todas las máquinas).
- **Reglas:** `compilar.ps1` entra en `paths:` de `lanzadores.md` (lo exige `comprobar.py reglas`); regla nueva `connectiq.md` para `connectiq/**` (español, sin red ni permisos, datos solo desde `reloj.json`, textos de `coach.py` tal cual, la app no escribe nada en Garmin Connect).
- **Documentación:** `CLAUDE.md` (fichero clave y regla nueva), README del proyecto, ARQUITECTURA, CHANGELOG, `docs/criterios.md`, `docs/fuente/` y `python docs/generar.py`.

**No incluye:**
- **Mandar la sesión al reloj como entrenamiento nativo de Garmin** (el que guía serie a serie en la actividad de carrera). Connect IQ no puede crear entrenamientos nativos: solo llegan desde Garmin Connect, escribiendo con `scripts/entrenamientos/`, y eso no se toca sin confirmación (regla `python.md`). Va al backlog (B5) como spec aparte.
- Pedir los datos por internet o a través del móvil (`makeWebRequest`): `notas_local.py` solo escucha en `127.0.0.1` y no se abre a la red (regla de privacidad). Backlog B1.
- Campo de datos durante la carrera ni esfera de reloj (backlog B2 y B3).
- Otros relojes (255S, 955, Fēnix…): el `manifest.xml` solo lleva `fr255` y `fr255m` (backlog B4).
- Actividades, récords, zapatillas, nutrición y notas: no caben con holgura en la memoria del reloj y no son de entrenamiento del día (backlog B6).
- Publicar en la Connect IQ Store: la app es personal y se instala por USB.
- Compilar la app desde `Actualizar dashboard.bat` ni desde la skill `dashboard-al-dia`: actualizar el dashboard sigue sin tocar móvil ni reloj. Solo se compila cuando el usuario lo pide.
- Escribir nada en Garmin Connect, ni tocar los entrenamientos ni la zapatilla cargados.
- `android/paridad.json`: la app del reloj no replica las tarjetas del dashboard, enseña un subconjunto propio.

## Criterios de aceptación

- [x] CA1 — Existe `connectiq/` con `manifest.xml`, `monkey.jungle`, `source/`, `resources/`, `compilar.ps1` y `README.md`; el manifiesto es de tipo watch-app con glance, para `fr255` y `fr255m`, sin permisos.
- [x] CA2 — `python build_dashboard.py` escribe `connectiq/resources/jsonData/reloj.json` con los días de la semana actual a +4, el Resumen, el cumplimiento, las carreras futuras y la forma, y solo los campos previstos; `git status` no lo enseña.
- [x] CA3 — Con el SDK instalado, `connectiq/compilar.ps1` genera `connectiq/bin/Plan.prg` sin errores ni avisos del compilador; sin SDK o sin clave, dice qué falta y cómo conseguirlo, sin pedir datos ni contraseñas.
- [x] CA4 — En el simulador de Connect IQ (`fr255`), la vista rápida enseña la sesión de hoy, y la app enseña Hoy, Resumen, Semana (con arriba/abajo y START), Sesión (con desplazamiento), Carreras y Forma, todo en español, con decimales con coma y sin textos cortados en la pantalla redonda.
- [x] CA5 — Los textos del Resumen y de los pasos son los mismos que en el dashboard para ese día.
- [ ] CA6 — Un día de descanso, un día sin plan, sin Resumen, sin datos de forma y sin carreras futuras se enseñan con un texto claro, sin que la app se cierre.
- [x] CA7 — La app cabe en memoria en el simulador (vista rápida y app) con el `reloj.json` real; el uso queda anotado.
- [x] CA8 — Instalada en el reloj por USB, la app aparece en la lista de apps y en las vistas rápidas, y enseña la sesión de hoy correcta. (Lo comprueba el usuario con su reloj.)
- [x] CA9 — `.gitignore` excluye `connectiq/bin/`, `*.prg`, `*.prg.debug.xml`, `*.iq`, `*.der`, `*.pem` y `connectiq/resources/jsonData/`; ningún fichero con datos ni la clave aparece en `git status`.
- [ ] CA10 — `comprobar.py` (incluidos `connectiq`, `reglas`, `docs` y `specs`) da OK.
- [ ] CA11 — `CLAUDE.md`, README, ARQUITECTURA, CHANGELOG, `docs/criterios.md` y `docs/fuente/` recogen la carpeta nueva, y `docs/ingenieria-inversa.html` está regenerado.
- [ ] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Una sola fuente de lógica:** el reloj no calcula nada. `build_dashboard.py` ya ejecuta `ui/exportar_app.js` (lógica de `ui/plan.js`, `ui/salud.js`, `ui/forma.js` y el Resumen de `coach.py`); una función nueva, `datos_reloj()`, lee ese `datos.json` y escribe `reloj.json` recortado y con claves cortas: `{"v": 1, "gen": "AAAA-MM-DDTHH:MM", "dias": [{"f", "t", "ti", "km", "w", "fa", "h", "p": [[título, texto], …]}], "res": {"ti", "c", "fr", "pr", "vi"}, "sem": {…cumplimiento}, "car": [{"f", "n", "d"}], "forma": {"rec", "pasos", "sueno": [7 días], "vo2", "pred"}}`. Los números ya van formateados como texto con coma (`fN()`), para que el reloj solo pinte. Sin fichero `.py` nuevo.
- **Monkey C:** `Datos.mc` carga el JSON con `WatchUi.loadResource(Rez.JsonData.reloj)` y busca el día por la fecha del reloj (`Time.Gregorian`). La vista rápida usa un recurso aparte y mínimo (`hoy.json`, solo la sesión de cada día) porque el límite de memoria de los glances es pequeño. Las vistas usan `Dc` con fuentes del sistema; los colores de los tipos y del veredicto se reducen a la paleta de 64 colores. Navegación con `Menu2` y `BehaviorDelegate` (arriba, abajo, START, BACK).
- **Versión de la API:** la que admite el Forerunner 255 con el SDK actual (se fija en T1 tras comprobarlo en el SDK Manager); `minApiLevel` en el manifiesto.
- **Compilación:** `compilar.ps1` lee la ruta del SDK de `%APPDATA%\Garmin\ConnectIQ\current-sdk.cfg`, necesita Java (JDK 17 o posterior) y la clave en `%USERPROFILE%\.connectiq\developer_key.der` o en `$env:CIQ_CLAVE`. Si no hay clave, explica cómo generarla con `openssl` (no la crea él). Escribe un log sin datos.
- **Datos «del día de compilar»:** la marca de hecho, el Resumen y la forma son los de la última generación; el reloj no sabe de nada posterior hasta la siguiente compilación. Cada pantalla lo dice con «datos del DD/MM».
- **Por qué incrustado y no por internet:** el reloj solo puede pedir datos a un servicio HTTPS público a través del móvil; eso obligaría a exponer el plan y la salud en la red con autenticación. Incrustado no sale nada del ordenador.
- **Por qué `connectiq/`:** como `apk/` y `android/`, la carpeta lleva el nombre de la plataforma.
- **Alternativa descartada:** widget clásico. En los relojes con Connect IQ 4 o posterior los widgets pasan a ser vistas rápidas; una watch-app con glance cubre las dos cosas.

## Riesgos y datos sensibles

- **`reloj.json` lleva el plan, nombres de carreras y datos de salud (recuperación, sueño, VO2máx):** fuera de git, como `datos.json` de la app nativa, y no sale del ordenador salvo al copiarlo al reloj por USB. No lleva peso ni actividades; `comprobar.py connectiq` lo vigila. Ni la spec, ni el changelog, ni las capturas de verificación que se guarden llevan valores concretos.
- **Clave de desarrollador:** fuera del repositorio y en `.gitignore` (`*.der`, `*.pem`). Si se pierde, hay que crear otra y reinstalar la app.
- **Memoria del reloj:** demasiadas semanas, pasos o frases largas pueden no caber, sobre todo en la vista rápida. Se limita a 4 semanas, la vista rápida usa su propio recurso mínimo, se mide en el simulador (CA7) y `comprobar.py` avisa si `reloj.json` pasa del tamaño fijado.
- **Fechas:** el día se busca por la fecha local del reloj; si el plan se queda sin días, se enseña «Sin plan para hoy» en lugar de fallar.
- **Índices posicionales:** el reloj no usa índices del plan, solo fechas; los cambios de plan llegan al recompilar.
- **Garmin Connect:** la app no tiene permisos (`Communications`, `Fit`, etc.) y no escribe nada.

## Verificación

- CA1, CA9 — revisar la carpeta, `manifest.xml` y `git status` tras generar y compilar.
- CA2 — `python build_dashboard.py` y `comprobar.py connectiq`.
- CA3 — `.\connectiq\compilar.ps1` con SDK y clave, y una vez renombrando la clave para ver el mensaje.
- CA4, CA5, CA6, CA7 — simulador de Connect IQ con `fr255`: capturas de cada pantalla (en el scratchpad, no en el repositorio); para CA5, comparar con la pestaña Hoy y la ficha de la sesión del dashboard; para CA6, un `reloj.json` de prueba con los casos vacíos; para CA7, *File → View Memory*.
- CA8 — el usuario copia `Plan.prg` a `GARMIN\APPS` y confirma.
- CA10 — `python comprobar.py`.
- CA11 — revisar los documentos y `python docs/generar.py`.

## Registro de cambios de la spec

- 2026-11-29 — creada. Decisiones del usuario: Forerunner 255 (y 255 Music); datos incrustados al compilar; carpeta `connectiq/`.
- 2026-11-29 — aprobada por el usuario.
- 2026-11-29 — ajustes de diseño al implementar, sin cambiar el alcance: los datos van en siete ficheros (`hoy.json` para la vista rápida, `sem0`…`sem4.json` con los días y pasos de cada semana y `reloj.json` con lo demás), para cargar solo lo necesario; en Hoy los pasos van debajo de la sesión, en la misma pantalla, en lugar de tras START; `minApiLevel` 3.2.0 (vista rápida y `Menu2`), pendiente de confirmar con el SDK. La comprobación de tamaño (`RELOJ_MAX_BYTES`, 24 KB por fichero) está en `comprobar.py`.
- 2026-11-29 — SDK 9.3.0 instalado: compila sin errores ni avisos para `fr255` y `fr255m` (126 KB); `minApiLevel` 3.2.0 válido. En el simulador del Forerunner 255 la vista rápida funciona (6,8 de 59,9 KB); en el del vivoactive 5, la pantalla Hoy (25 de 763 KB).
- 2026-11-29 — el usuario instala `Plan.prg` en su Forerunner 255 y confirma que funciona. Queda sin comprobar CA6 (casos sin datos en el reloj; la exportación sí se probó con datos vacíos).
- 2026-11-29 — el usuario pide «todos los datos de entrenamiento posibles» con el Resumen: se añaden Resumen, cumplimiento de la semana, carreras y Forma (salud incluida). Pide también que la sesión llegue como entrenamiento nativo de Garmin: Connect IQ no puede hacerlo y exige escribir en Garmin Connect, así que queda fuera (backlog B5).
- 2026-12-09 — descartada por la spec 0095: la app del reloj se eliminó del producto; esta spec se conserva como historia sin reescribir.
