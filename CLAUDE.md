# garmin-claude — instrucciones para Claude

Panel personal de entrenamiento a partir de Garmin Connect. Antes de tocar nada, lee [ARQUITECTURA.md](ARQUITECTURA.md): tiene el mapa completo del proyecto.

## Idioma

- Responde **siempre en español**, también en los resúmenes, los cierres y los textos de las tarjetas de sesión. Aunque las herramientas o el sistema estén en inglés.
- Los nombres de ficheros, funciones y variables se mantienen como están en el código.

## Datos personales y privacidad

- Este proyecto maneja datos de salud, peso y entrenamiento. **Nunca** los incluyas en peticiones a servicios externos, en mensajes de commit ni en el README.
- Nunca subas a git: `data/`, `.garmin_tokens`, `dashboard.html`, `sync.log`, `sync_output.log` ni ningún fichero con credenciales. El `.gitignore` ya lo excluye; no lo quites.
- No pidas ni guardes la contraseña de Garmin. El inicio de sesión lo hace `garmin_login.py` en la terminal del usuario.
- El repositorio es **privado** (`juanfranciscofernandezherreros/garmin-claude`). No lo cambies a público.

## Entorno

- Sistema: Windows 11, PowerShell y Git Bash.
- Python: siempre el del entorno virtual, `.venv\Scripts\python.exe`. Nunca el Python global.
- Rutas: en Windows, con `\` en PowerShell y `/c/...` en Git Bash.
- No ejecutes nada que escriba en Garmin Connect (`create_*.py`, `assign_novablast.py`) sin confirmación explícita del usuario. Modifican su cuenta y pueden duplicar entrenamientos.

## Cómo se trabaja en este proyecto

### Cuando cambie el plan

Si el usuario dice qué sesión hace un día (p. ej. «hoy toca Strong + Spinning»), **no basta con aconsejarle en el chat**: hay que reflejarlo en el dashboard.

1. Cambio puntual: `M['AAAA-MM-DD'] = {t, label, km, w, st: [[título, texto], ...]}` dentro de `dayPlan()` en `build_dashboard.py`.
2. Cambio de semana: `PL.weeks` y `PL.detail`, en la misma función o en las constantes de plan.
3. Regenera con `build_dashboard.py` (o con el skill `actualizar-dashboard`).
4. Añade en `st` los consejos del entrenador para esa sesión.

### Cuando cambie el código

- Verifica en el navegador, en escritorio y en móvil, antes de dar algo por hecho. Usa el skill `verificar-dashboard`.
- Documenta el cambio en `ARQUITECTURA.md` **en la misma sesión**. Cada fichero, función, pestaña o tarea programada nueva debe aparecer allí.
- Si cambia el flujo de uso, actualiza también el README.

### Commits y GitHub

- No hagas commit ni push sin que el usuario lo pida.
- Mensajes de commit en español, describiendo el cambio.
- Termina el mensaje con la línea `Co-Authored-By` que indique el sistema.
- Antes de subir, revisa `git status` y añade los ficheros uno a uno. Nunca `git add .` sin mirar la lista.

## Cambios: SDD y registro obligatorio

Todo cambio del proyecto (código, plan, interfaz, documentación o configuración) sigue el proceso de [specs/README.md](specs/README.md):

1. **Carpeta de spec primero:** `specs/NNNN-nombre/` con tres ficheros, a partir de `specs/_plantilla/`:
   - `spec.md`: el SDD, con criterios de aceptación comprobables.
   - `backlog.md`: pendientes que quedan fuera de alcance.
   - `tareas.md`: plan de tareas, cada una ligada a sus criterios.
2. **Aprobación del usuario** de `spec.md` y del plan. Sin su sí, no se implementa. Si durante el trabajo aparece algo nuevo, se vuelve a la spec.
3. **Implementación tarea a tarea y verificación** de cada criterio.
4. **Registro:** entrada en `CHANGELOG.md`, backlog clasificado, y actualización de `ARQUITECTURA.md` (y del README si cambia el uso).

El skill `cambio-sdd` lleva el proceso paso a paso. Las únicas excepciones son las erratas de una línea y los cambios de plan dictados en el chat (cubiertos por `cambiar-plan`); aun así se registran con «sin spec».

## Rutina manual

Todo se ejecuta a mano, cuando el usuario lo pide. No hay nada programado que dependa de Claude. Esta tabla dice qué skill encaja en cada momento y qué va después, para que no haya pasos sueltos:

| Momento | Skill | Después |
|---|---|---|
| Quiere ver sus datos de hoy o de ayer | `actualizar-dashboard` | `verificar-dashboard` si hubo cambios de interfaz |
| Falla la sincronización o hay días sin datos | `arreglar-sincronizacion` | `actualizar-dashboard` (solo generación) |
| Dice qué sesión hace o va a hacer | `cambiar-plan` | `actualizar-dashboard` (solo generación), `verificar-dashboard` |
| Quiere balance de la semana (normalmente el lunes) | `revision-semanal` | `cambiar-plan` si decide ajustar la semana |
| Quiere enviar un entrenamiento al reloj | `crear-entrenamiento-garmin` | `cambiar-plan` para que el dashboard lo muestre |
| Quiere un Resumen más exigente o más suave | `ajustar-resumen` | `actualizar-dashboard` (solo generación), `verificar-dashboard` |
| Ha cambiado código, plan o interfaz | `documentar-cambios` | — siempre al final |

Reglas de la rutina:
- Un skill no empieza otro sin decírselo al usuario. Si el paso siguiente es de otro skill, pregunta antes de seguir.
- Si el usuario pide solo ver el dashboard, no sincronices con Garmin: usa solo la generación.
- Cualquier cambio que afecte a la ejecución (script, tarea, `.bat`) termina con `documentar-cambios`.

## Ficheros clave

- `build_dashboard.py`: genera el HTML. Contiene el plan y toda la interfaz.
- `coach.py`: textos y reglas del Resumen. Cambiar un umbral aquí cambia lo que dice el entrenador.
- `ui/mobile.js` y `ui/mobile.css`: se incrustan en el HTML en cada generación. No los edites en el HTML generado.
- `run_sync.bat`: ya no está programado. Se conserva sin ventana ni pausas, por si algún día se programa de nuevo.
- `Actualizar dashboard.bat`: el que usa el usuario con doble clic. Sí puede abrir el navegador y pausarse si hay error.

## Lo que no hay que tocar sin preguntar

- La zapatilla y los entrenamientos ya cargados en Garmin.
- La APK (`garmin-apk`), que vive fuera de este repositorio. Solo se toca si el usuario la nombra.
- Los datos de `data/`. Se regeneran desde Garmin; no los borres ni los edites a mano.

## Fechas

- Hoy se calcula en el navegador con la zona horaria del equipo. Si cambias fechas, comprueba que las comparaciones usan `YYYY-MM-DD`.
- Las excepciones de `dayPlan()` tienen fechas fijas: revísalas al cambiar de semana.
