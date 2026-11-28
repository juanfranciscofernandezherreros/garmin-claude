# garmin-claude — instrucciones para Claude

Panel personal de entrenamiento a partir de Garmin Connect. Antes de tocar nada, lee [ARQUITECTURA.md](ARQUITECTURA.md): tiene el mapa completo del proyecto.

## Reglas por tema

Las reglas específicas están en `.claude/rules/`. Algunas se aplican siempre; otras solo cuando tocas el fichero que les corresponde.

| Regla | Se aplica a | Qué cubre |
|---|---|---|
| [privacidad.md](.claude/rules/privacidad.md) | siempre | Datos de salud, credenciales, repositorio privado. |
| [sdd.md](.claude/rules/sdd.md) | siempre | Proceso de spec, aprobación, backlog, tareas y registro. |
| [python.md](.claude/rules/python.md) | los `.py` de la raíz (por nombre) y `scripts/**/*.py` | `.venv`, UTF-8, escrituras en Garmin, pausas de la API. |
| [plan.md](.claude/rules/plan.md) | `plan_bd.py`, `build_dashboard.py` | Formato del plan (semanas y carreras con nombre), cambios del plan, fechas, índices posicionales. |
| [interfaz.md](.claude/rules/interfaz.md) | `ui/**`, `build_dashboard.py`, `android/**` | Español, sin recursos externos, móvil y tema; web, APK y app nativa. |
| [resumen.md](.claude/rules/resumen.md) | `coach.py` | Textos del entrenador y umbrales. |
| [lanzadores.md](.claude/rules/lanzadores.md) | `run_sync.bat`, `Actualizar dashboard.bat`, `apk/compilar.ps1`, `android/compilar.ps1` | Rutas, pausas y logs de los lanzadores. |

## Idioma

- Responde **siempre en español**, también en los resúmenes, los cierres y los textos de las tarjetas de sesión. Aunque las herramientas o el sistema estén en inglés.
- Los nombres de ficheros, funciones y variables se mantienen como están en el código.

## Entorno

- Sistema: Windows 11, PowerShell y Git Bash.
- Rutas: en Windows, con `\` en PowerShell y `/c/...` en Git Bash.

## Cambios

- Verifica en el navegador, en escritorio y en móvil, antes de dar algo por hecho. Usa el skill `verificar-dashboard`.
- Documenta el cambio en `ARQUITECTURA.md` **en la misma sesión**. Cada fichero, función, pestaña o tarea nueva debe aparecer allí. Si el cambio afecta a la arquitectura (ficheros, flujo de datos, `PL`, pestañas, comprobaciones, skills o reglas), actualiza también sus fuentes en `docs/fuente/` y regenera con `python docs/generar.py` (nunca edites `docs/ingenieria-inversa.html` a mano).
- Si cambia el flujo de uso, actualiza también el README.
- Todo cambio sigue el proceso SDD de la regla `sdd.md`.

## Commits y GitHub

- No hagas commit ni push sin que el usuario lo pida.
- Mensajes de commit en español, describiendo el cambio.
- Termina el mensaje con la línea `Co-Authored-By` que indique el sistema.
- Antes de subir, revisa `git status` y añade los ficheros uno a uno. Nunca `git add .` sin mirar la lista.

## Rutina manual

Todo se ejecuta a mano, cuando el usuario lo pide. No hay nada programado que dependa de Claude. Esta tabla dice qué skill encaja en cada momento y qué va después, para que no haya pasos sueltos:

| Momento | Skill | Después |
|---|---|---|
| Quiere ver sus datos de hoy o de ayer | `actualizar-dashboard` | `verificar-dashboard` si hubo cambios de interfaz |
| Falla la sincronización o hay días sin datos | `arreglar-sincronizacion` | `actualizar-dashboard` (solo generación) |
| Dice qué sesión hace o va a hacer | `cambiar-plan` | `actualizar-dashboard` (solo generación, que también exporta los datos de las dos apps), `verificar-dashboard` |
| Quiere balance de la semana (normalmente el lunes) | `revision-semanal` | `cambiar-plan` si decide ajustar la semana |
| Quiere enviar un entrenamiento al reloj | `crear-entrenamiento-garmin` | `cambiar-plan` para que el dashboard lo muestre |
| Quiere un Resumen más exigente o más suave | `ajustar-resumen` | `actualizar-dashboard` (solo generación), `verificar-dashboard` |
| Ha cambiado código, plan o interfaz | `documentar-cambios` | — siempre al final |

Reglas de la rutina:
- Un skill no empieza otro sin decírselo al usuario. Si el paso siguiente es de otro skill, pregunta antes de seguir.
- Si el usuario pide solo ver el dashboard, no sincronices con Garmin: usa solo la generación.
- Cualquier cambio que afecte a la ejecución (script, `.bat`) termina con `documentar-cambios`.

## Ficheros clave

- `plan_bd.py`: lee y guarda el plan de entrenamiento, que vive en Supabase (`garmin.plan`). Un cambio de plan se hace con él, no en el código. Necesita `SUPABASE_DB_URL` en `.env`.
- `datos_bd.py`: lee y guarda en Supabase los datos de Garmin y los pesajes a mano.
- `notas_local.py` y `Abrir dashboard.bat`: abren el dashboard en el ordenador y guardan las notas de la pestaña Notas.
- `build_dashboard.py`: genera el HTML. Contiene la semana tipo y toda la interfaz.
- `coach.py`: textos y reglas del Resumen. Cambiar un umbral aquí cambia lo que dice el entrenador.
- `ui/mobile.js` y `ui/mobile.css`: se incrustan en el HTML en cada generación.
- `run_sync.bat`: ya no está programado. Se conserva sin ventana ni pausas.
- `Actualizar dashboard.bat`: el que usa el usuario con doble clic.
- `scripts/entrenamientos/`: scripts de referencia para crear entrenamientos en Garmin. Úsalos como plantilla; no los ejecutes con `--ejecutar` sin confirmación.
- `apk/`: APK de Android (Cordova). `build_dashboard.py` escribe `apk/www/index.html` en cada generación y `apk/compilar.ps1` la compila (paso 6 de los lanzadores). Todo cambio del dashboard llega a la web y a la APK.
- `android/`: app nativa en Kotlin y Compose (spec 0033). Sus datos los exporta `ui/exportar_app.js` desde `build_dashboard.py`; la lógica del plan está en `ui/plan.js` (común con el dashboard). Las pantallas se mantienen a mano: un cambio de tarjeta en el dashboard se lleva también a Kotlin en el mismo cambio y a `android/paridad.json` (spec 0034); `comprobar.py android` lo exige. La única diferencia querida entre la app nativa y la de Cordova es el menú (abajo en la nativa, spec 0035).
- `scripts/material/`: scripts de zapatillas y material en Garmin (`assign_novablast.py`). Misma protección `--ejecutar` y misma regla.

## Lo que no hay que tocar sin preguntar

- La zapatilla y los entrenamientos ya cargados en Garmin.
- La carpeta antigua `C:\Develop\garmin-apk`, que ya no se usa (spec 0032). La APK de este proyecto está en `apk/` y sí se mantiene con cada cambio.
- Los datos de Garmin de Supabase: se escriben solo con la sincronización y `datos_bd.py`. La carpeta `data/` ya no se usa, pero no la borres sin preguntar.
