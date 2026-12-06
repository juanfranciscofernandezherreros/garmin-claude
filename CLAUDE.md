# garmin-claude — instrucciones para Claude

Panel personal de entrenamiento a partir de Garmin Connect. Antes de tocar nada, lee [ARQUITECTURA.md](ARQUITECTURA.md): tiene el mapa completo del proyecto.

## Reglas por tema

Las reglas específicas están en `.claude/rules/`. Algunas se aplican siempre; otras solo cuando tocas el fichero que les corresponde.

| Regla | Se aplica a | Qué cubre |
|---|---|---|
| [privacidad.md](.claude/rules/privacidad.md) | siempre | Datos de salud, credenciales, repositorio privado. |
| [sdd.md](.claude/rules/sdd.md) | siempre | Proceso de spec con Spec Kit (`/speckit-*`, desde la 0077), aprobación, pendientes, tareas y registro; formato antiguo de las 0001–0076. |
| [python.md](.claude/rules/python.md) | los `.py` de la raíz (por nombre) y `scripts/**/*.py` | `.venv`, UTF-8, escrituras en Garmin, pausas de la API. |
| [plan.md](.claude/rules/plan.md) | `plan_bd.py`, `build_dashboard.py` | Formato del plan (semanas y carreras con nombre), cambios del plan, fechas, índices posicionales. |
| [interfaz.md](.claude/rules/interfaz.md) | `ui/**`, `build_dashboard.py`, `android/**` | Español, sin recursos externos, móvil y tema; web, APK y app nativa. |
| [resumen.md](.claude/rules/resumen.md) | `coach.py` | Textos del entrenador y umbrales. |
| [lanzadores.md](.claude/rules/lanzadores.md) | `run_sync.bat`, `Actualizar dashboard.bat`, `apk/compilar.ps1`, `android/compilar.ps1`, `connectiq/compilar.ps1` | Rutas, pausas y logs de los lanzadores. |
| [connectiq.md](.claude/rules/connectiq.md) | `connectiq/**` | App del reloj: sin red ni permisos, datos de `datos_reloj()`, fuera de git, memoria. |
| [peso.md](.claude/rules/peso.md) | siempre | Apuntar el peso o la báscula siempre igual: `datos_bd.py bascula`, lectura antes de guardar, regenerar sin sincronizar. |
| [coherencia.md](.claude/rules/coherencia.md) | siempre | Todas las pestañas dicen lo mismo: un solo sitio para cada dato, `comprobar.py coherencia` y revisión tras cada cambio. |
| [revision-media.md](.claude/rules/revision-media.md) | siempre | «Haz la revisión de la media»: sincronizar, preguntar lo que falte, señales y recomendación sobre el objetivo, sin cambiar el plan. |
| [revision-pestanas.md](.claude/rules/revision-pestanas.md) | siempre | «Revisa todas las pestañas»: las 10, cruces fijos, contradicciones importantes y menores, sin cambiar nada. |
| [git.md](.claude/rules/git.md) | siempre | Rama por cambio antes de tocar nada, commits con Conventional Commits, autorización para integrar, etiquetas y sin comandos destructivos. |
| [pasar-a-main.md](.claude/rules/pasar-a-main.md) | siempre | «Pásalo»: ficheros uno a uno, PR a main, carpeta principal al día, regenerar y reiniciar el dashboard. |

## Idioma

- Responde **siempre en español**, también en los resúmenes, los cierres y los textos de las tarjetas de sesión. Aunque las herramientas o el sistema estén en inglés.
- Los nombres de ficheros, funciones y variables se mantienen como están en el código.

## Objetivo de la temporada

Todo el entrenamiento va pensado para la **Media Maratón de Madrid del 4 de abril de 2027**. El objetivo de tiempo y su ritmo salen de `textos.objetivo` del plan (`plan_bd.resolver()`); no los copies aquí ni en el código.

- Cada sesión, análisis, propuesta o cambio de plan se valora por lo que aporta a la media: ritmo de media, umbral, tiradas largas y volumen.
- Las series y las carreras intermedias (10K, 12K, 16K) son preparación para la media, no objetivos propios. No propongas trabajo pensado solo para mejorar un 10K.
- Al explicar una sesión, di qué aporta a la media. Si no aporta, dilo también.
- Los cambios del plan siguen igual: se proponen y los aprueba el usuario (`plan.md`).

## Entorno

- Sistema: Windows 11, PowerShell y Git Bash.
- Rutas: en Windows, con `\` en PowerShell y `/c/...` en Git Bash.

## Cambios

- Verifica en el navegador, en escritorio y en móvil, antes de dar algo por hecho: consola sin errores, pestañas con contenido y, a 375 px, sin scroll horizontal.
- Documenta el cambio en `ARQUITECTURA.md` **en la misma sesión**. Cada fichero, función, pestaña o tarea nueva debe aparecer allí. Si el cambio afecta a la arquitectura (ficheros, flujo de datos, `PL`, pestañas, comprobaciones, skills o reglas), actualiza también sus fuentes en `docs/fuente/` y regenera con `python docs/generar.py` (nunca edites `docs/ingenieria-inversa.html` a mano).
- Si cambia el flujo de uso, actualiza también el README.
- Todo cambio sigue el proceso SDD de la regla `sdd.md`.

## Commits y GitHub

La política completa está en la regla [git.md](.claude/rules/git.md) (spec 0078).

- Antes de tocar nada, `git status` y la rama activa; avisa si hay cambios pendientes ajenos a la tarea.
- Cada cambio, en su propia rama desde `main`, creada **antes** del primer fichero: `<prefijo>/<NNNN>-<nombre>` (`feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `chore/`). Nunca sobre `main`.
- Commits pequeños durante el trabajo, en esa rama, sin pedirlos. Push, PR, merge, etiquetas y despliegues, **solo** con la autorización del usuario para ese cambio («pásalo»).
- Mensajes con Conventional Commits: tipo en inglés y descripción en español (`fix(0079): …`). Termina el mensaje con la línea `Co-Authored-By` que indique el sistema.
- Añade los ficheros uno a uno. Nunca `git add .` sin mirar la lista.
- Antes de pedir autorización, enseña ficheros modificados, commits y resultado de las comprobaciones.
- Nada de comandos destructivos de Git ni de reescribir el historial sin autorización expresa.

## Rutina manual

Todo se ejecuta a mano, cuando el usuario lo pide. No hay nada programado que dependa de Claude. El proyecto tiene **un solo skill propio**, `dashboard-al-dia`: trae el código, sincroniza Garmin, regenera, comprueba y abre el dashboard. Los comandos `/speckit-*` de las specs son del usuario, no del proyecto (spec 0076).

- Si el usuario pide solo ver o regenerar el dashboard, no sincronices con Garmin.
- Para el resto de tareas se siguen las reglas: el plan, `plan.md`; el proceso de cambios, `sdd.md`; el Resumen, `resumen.md`; escrituras en Garmin, `python.md` y `scripts/entrenamientos/README.md`.

## Ficheros clave

- `plan_bd.py`: lee y guarda el plan de entrenamiento, que vive en Supabase (`garmin.plan`). Un cambio de plan se hace con él, no en el código. Necesita `SUPABASE_DB_URL` en `.env`.
- `datos_bd.py`: lee y guarda en Supabase los datos de Garmin y los pesajes a mano.
- `notas_local.py` y `Abrir dashboard.bat`: abren el dashboard en el ordenador y guardan las notas de la pestaña Notas.
- `build_dashboard.py`: plantilla del HTML y generación de la copia estática y de las apps. Contiene toda la interfaz; los datos los calcula `datos_dashboard.py`, que también usa `notas_local.py` para servir el dashboard al día.
- `coach.py`: textos y reglas del Resumen. Cambiar un umbral aquí cambia lo que dice el entrenador.
- `ui/mobile.js` y `ui/mobile.css`: se incrustan en el HTML en cada generación.
- `run_sync.bat`: ya no está programado. Se conserva sin ventana ni pausas.
- `Actualizar dashboard.bat`: el que usa el usuario con doble clic.
- `scripts/entrenamientos/`: scripts de referencia para crear entrenamientos en Garmin. Úsalos como plantilla; no los ejecutes con `--ejecutar` sin confirmación.
- `apk/`: APK de Android (Cordova). `build_dashboard.py` escribe `apk/www/index.html` en cada generación y `apk/compilar.ps1` la compila (paso 6 de los lanzadores). Todo cambio del dashboard llega a la web y a la APK.
- `android/`: app nativa en Kotlin y Compose (spec 0033). Sus datos los exporta `ui/exportar_app.js` desde `build_dashboard.py`; la lógica del plan está en `ui/plan.js` (común con el dashboard). Las pantallas se mantienen a mano: un cambio de tarjeta en el dashboard se lleva también a Kotlin en el mismo cambio y a `android/paridad.json` (spec 0034); `comprobar.py android` lo exige. La única diferencia querida entre la app nativa y la de Cordova es el menú (abajo en la nativa, spec 0035).
- `connectiq/`: app del reloj en Monkey C para el Forerunner 255 (spec 0059). Sus datos los escribe `datos_reloj()` de `build_dashboard.py` a partir de `datos.json` de la app nativa, en `connectiq/resources/jsonData/` (fuera de git). Se compila solo cuando el usuario lo pide, con `connectiq/compilar.ps1`; no escribe nada en Garmin Connect.
- `scripts/material/`: scripts de zapatillas y material en Garmin (`assign_novablast.py`). Misma protección `--ejecutar` y misma regla.
- `.specify/`: Spec Kit (spec 0076). Plantillas en español en `templates/overrides/`, constitución en `memory/constitution.md` (resume este fichero y las reglas: si cambian, se revisa) y numeración de 4 cifras en `scripts/powershell/create-new-feature.ps1`. Los comandos `/speckit-*` son los skills del usuario; no se copian al proyecto.

## Lo que no hay que tocar sin preguntar

- La zapatilla y los entrenamientos ya cargados en Garmin.
- La carpeta antigua `C:\Develop\garmin-apk`, que ya no se usa (spec 0032). La APK de este proyecto está en `apk/` y sí se mantiene con cada cambio.
- Los datos de Garmin de Supabase: se escriben solo con la sincronización y `datos_bd.py`. La carpeta `data/` ya no se usa, pero no la borres sin preguntar.
