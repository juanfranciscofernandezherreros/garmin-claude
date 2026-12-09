# 0032 — APK Android con Cordova dentro del proyecto, al día con cada cambio (SDD)

- **Estado:** sustituida (retirada por la spec 0095)
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** carpeta nueva `apk/` (proyecto Cordova); `build_dashboard.py`, `Actualizar dashboard.bat`, `run_sync.bat`, `comprobar.py`, `.gitignore`, `CLAUDE.md`, skill `actualizar-dashboard`, reglas `interfaz.md` y `lanzadores.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La APK existe, pero vive fuera del repositorio (`C:\Develop\garmin-apk`, sin git) y solo se actualiza si alguien ejecuta su `build-apk.ps1` a mano. La última se compiló el 23/11, antes de los menús y mejoras de las specs 0026–0030, así que la app del móvil y la web ya no coinciden. Además, su comprobación (`test-www.mjs`) busca la barra inferior `#bnav`, que ya no existe: hoy fallaría.

## Objetivo

Que el proyecto tenga su propia APK (Cordova, WebView, sin conexión) y que cualquier cambio del dashboard llegue a la vez a la web y a la app, sin pasos sueltos.

## Alcance

**Incluye:**
- **Proyecto Cordova en `apk/`**, dentro de este repositorio, a partir del de `garmin-apk`: `config.xml` (mismo id `com.misentrenamientos.dashboard`, así se instala encima de la app actual), `package.json` (cordova 12, cordova-android 15), icono `res/` y `res/build-extras.gradle` (la APK se llama `GarminAPK.apk`). Textos en UTF-8 bien codificados.
- **Copia en cada generación:** `build_dashboard.py`, al terminar, escribe `apk/www/index.html` = `dashboard.html` + `<script src="cordova.js">`. Así, aunque solo se regenere, la web y el `www` de la APK son el mismo HTML.
- **Compilación al actualizar:** `apk/compilar.ps1` hace `npm install` (solo si falta `node_modules`), comprueba el `www`, compila con Cordova y deja `apk/dist/GarminAPK.apk`. Si hay un móvil conectado por USB con depuración activada (`adb devices`), la instala encima con `adb install -r`.
  - `Actualizar dashboard.bat` añade el paso **[6/6] APK** tras generar el dashboard. Si faltan Node, Java o el SDK de Android, avisa y sigue (el dashboard ya está generado).
  - `run_sync.bat` hace lo mismo, con la salida en `sync_output.log`.
- **Comprobación:** modo nuevo `comprobar.py apk`: `apk/www/index.html` es exactamente `dashboard.html` + `cordova.js`, sin recursos externos y con viewport. Sustituye a `test-www.mjs` (que buscaba `#bnav`). Se ejecuta antes de compilar.
- **Privacidad:** a `.gitignore` van `apk/www/index.html` (contiene tus datos), `apk/node_modules/`, `apk/platforms/`, `apk/plugins/`, `apk/dist/` y las claves (`*.keystore`, `*.jks`). No se trae el workflow de GitHub de `garmin-apk`: en GitHub no hay datos, así que compilaría una app vacía.
- **Reglas y documentación:** `CLAUDE.md` (la APK ya no está «fuera del repositorio»; la carpeta `apk/` sí se toca con los cambios del dashboard), regla `interfaz.md` (todo cambio de interfaz se ve igual en la APK), `lanzadores.md` (paso 6), skill `actualizar-dashboard`, `.claude/launch.json` (`apk-www` apunta a `apk/www`), README, ARQUITECTURA e ingeniería inversa.

**No incluye:**
- Borrar o modificar `C:\Develop\garmin-apk`. Queda como estaba; cuando veas que la nueva funciona, puedes borrarla tú (backlog B1).
- APK firmada para publicar en Google Play (versión *release* con clave): se compila la de depuración, como ahora (backlog B2).
- Que la app descargue datos por sí misma: sigue siendo una instantánea del último dashboard generado.

## Criterios de aceptación

- [x] CA1 — `apk/` tiene el proyecto Cordova y `git status` no muestra `apk/www/index.html`, `node_modules`, `platforms` ni `dist`.
- [x] CA2 — Tras `build_dashboard.py`, `apk/www/index.html` es `dashboard.html` más `cordova.js`, y `comprobar.py apk` da OK.
- [x] CA3 — `apk/compilar.ps1` genera `apk/dist/GarminAPK.apk` con el dashboard actual (menú ☰, franja «Cómo estás»).
- [x] CA4 — `Actualizar dashboard.bat` hace los seis pasos y deja la web y la APK con el mismo dashboard.
- [x] CA5 — Sin Node o sin SDK de Android, el lanzador avisa, salta la APK y termina con código 0.
- [x] CA6 — Con un móvil conectado, la APK se instala encima de la actual (mismo id); sin móvil, lo dice y sigue.
- [x] CA7 — La app abre sin conexión y se ve como la web en móvil (comprobado con el `www` en el panel `apk-www` a 375 px; en el teléfono, si está conectado).
- [x] CA8 — `comprobar.py reglas`, `specs` y `docs` OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec (0026/B1) están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Por qué dentro del repo y no seguir con `garmin-apk`:** así el código de la app (config, icono, scripts) se versiona con el dashboard y cada spec de interfaz la cubre sin «no se toca». Lo que tiene datos personales no se sube.
- **Por qué copiar en `build_dashboard.py` y compilar en el lanzador:** copiar es instantáneo y deja el `www` siempre igual que la web; compilar tarda (Gradle, ~1 min tras la primera vez), así que va en el lanzador, que es cuando quieres los datos nuevos.
- `compilar.ps1` reutiliza lo que ya funcionaba en `garmin-apk/build-apk.ps1` (arreglo de `CORDOVA_JAVA_HOME`, Cordova desde `node_modules`), en español y sin `pause`.
- Alternativa descartada: Capacitor. El usuario pide Cordova y la app actual ya lo usa.

## Riesgos y datos sensibles

- `apk/www/index.html` y la APK contienen datos de salud: van a `.gitignore` y `comprobar.py apk` falla si `git ls-files` los encuentra.
- La primera compilación descarga Gradle y dependencias (varios cientos de MB, una vez).
- Mismo id de app: la instalación sustituye a la actual sin perder nada (la app no guarda datos propios).
- Si Cordova falla, el dashboard web ya está generado: el lanzador no se para.

## Verificación

- CA1: `git status --ignored` y `git check-ignore`.
- CA2: `build_dashboard.py` + `comprobar.py apk`.
- CA3–CA6: ejecutar `apk/compilar.ps1` y `Actualizar dashboard.bat`; repetir con Node fuera del `PATH`; `adb devices`.
- CA7: panel `apk-www` (puerto 8766) con `verificar-dashboard` a 375 px.
- CA8: `comprobar.py reglas`, `specs`, `docs`.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — `comprobar.py reglas` salta `apk/node_modules`, `platforms`, `plugins` y `dist` (código de terceros que se regenera). `apk/compilar.ps1` añadido a `paths:` de `lanzadores.md`.
- 2026-11-25 — implementada y verificada salvo CA6 con móvil: no había ningún teléfono conectado por USB. Queda abierta hasta instalarla en el móvil.
- 2026-11-25 — CA6 verificado en el emulador del SDK (Android 16): `compilar.ps1` detecta el dispositivo y la instala; `adb install -r` encima de la ya instalada da «Success». Cerrada.
- 2026-12-09 — retirada por la spec 0095: la aplicación que describe se eliminó del producto; esta spec se conserva como historia sin reescribir.
