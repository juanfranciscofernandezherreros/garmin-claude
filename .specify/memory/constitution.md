<!--
Informe de sincronización
- Versión: 1.0.0 → 1.1.0 (menor: principio nuevo, spec 0078)
- Principios cambiados: III. Decide el usuario (la frase de commits y push remite al VIII, por decisión del usuario).
- Añadido: VIII. Control de versiones con Git; paso 0 (la rama) en «Flujo de trabajo»; regla git.md en «Gobierno».
- Quitado: nada.
- Origen: CLAUDE.md y .claude/rules/ (git.md, nueva). Si cambian, se revisa esta constitución en el mismo cambio.
- Plantillas alineadas: .specify/templates/overrides/tasks-template.md (nota de commits). Spec, plan y checklist no cambian.
- Pendiente: nada.
-->

# Constitución de garmin-claude

Panel personal de entrenamiento a partir de Garmin Connect. Esta constitución resume los principios que ya están en `CLAUDE.md` y en `.claude/rules/`; **no los sustituye**. Si alguna vez no coinciden, mandan `CLAUDE.md` y las reglas, y se corrige esta constitución.

## Principios

### I. La media maratón manda

Todo el entrenamiento va pensado para la media maratón objetivo de la temporada. El objetivo de tiempo y su ritmo salen **solo** de `textos.objetivo` del plan (`plan_bd.resolver()`).

- Cada spec DEBE decir qué aporta a la media: ritmo de media, umbral, tiradas largas o volumen. Si no aporta, lo DEBE decir.
- Las series y las carreras intermedias son preparación, no objetivos propios. NO se propone trabajo pensado solo para mejorar una distancia corta.
- Ninguna spec, plan, tarea ni código copia fechas, tiempos, ritmos o pesos del plan: se usan los huecos (`{objetivo_media}`, `{ritmo_media}`, `{peso_meta}`, `{peso_limite}`) o se leen del plan.

### II. Privacidad de los datos de salud (NO NEGOCIABLE)

- NUNCA van datos personales concretos (peso, salud, resultados con nombre) a commits, specs, backlog, changelog, README ni servicios externos. Se habla de lógica y de números agregados.
- NUNCA se suben a git `data/`, `.garmin_tokens`, `.env`, `dashboard.html`, logs, `connectiq/resources/jsonData/` ni ficheros con credenciales.
- La contraseña de Garmin no se pide, no se lee y no se guarda.
- Supabase, esquema `garmin`: RLS sin políticas, sin exponerlo en la API; toda lectura o escritura nueva filtra por `usuario_actual()`.
- `notas_local.py` solo escucha en `127.0.0.1`, con rutas fijas, y no registra el texto de las notas ni de las comidas.

### III. Decide el usuario

- Sin la aprobación del usuario de la spec y del plan, NO se implementa. Si aparece algo nuevo, se vuelve a la spec.
- Los cambios del plan de entrenamiento (kilómetros, series, descansos, objetivos) se proponen; NO se cambian por cuenta propia.
- Commits solo en la rama del cambio; push, PR, merge, etiquetas y despliegues, solo con su autorización (principio VIII). Para pasar a main, la regla `pasar-a-main.md`.
- NADA se escribe en Garmin Connect (entrenamientos, material) sin confirmación explícita (`--ejecutar`).
- Los datos de Garmin en Supabase se escriben solo con la sincronización y `datos_bd.py`.

### IV. En español

Todo en español: textos visibles, specs, planes, tareas, listas, commits y respuestas, con fechas y decimales con coma. Los nombres de ficheros, funciones y variables se quedan como están en el código.

### V. Un solo sitio para cada dato

Cada dato vive en un sitio (carreras, objetivo, fases, bloques, semana tipo, artículos: secciones del plan) y todas las pestañas dicen lo mismo. Tras cambiar el plan, las carreras, el objetivo o la interfaz, DEBE pasar `comprobar.py coherencia` y se revisan las pestañas afectadas. Un cambio no se da por terminado con contradicciones.

### VI. Una interfaz, todas las salidas

- El dashboard es un único HTML sin recursos externos (librerías, fuentes, scripts), con tema claro y oscuro y usable a 375 px sin scroll horizontal.
- Web y APK de Cordova son el mismo HTML. La app nativa replica cada tarjeta en el mismo cambio (`android/paridad.json`); la única diferencia querida es el menú. La lógica común va en `ui/*.js` sin DOM.
- El reloj no calcula nada del plan, no usa red ni permisos y se compila solo cuando se pide.

### VII. Verificado y documentado

- Nada se da por hecho sin verificarlo: las comprobaciones de `comprobar.py` que toquen en OK, la regeneración (`build_dashboard.py`, sin sincronizar) en OK y revisión en el navegador, en escritorio y a 375 px, con la consola sin errores.
- Cada cambio se documenta en la misma sesión: `ARQUITECTURA.md` (y `docs/fuente/` + `python docs/generar.py` si afecta a la arquitectura), `CHANGELOG.md`, `docs/criterios.md` y el README si cambia el uso.

### VIII. Control de versiones con Git

Todo cambio de ficheros, del tamaño que sea, sigue la regla `git.md` (spec 0078):

- Se conserva todo el historial: NUNCA se reescribe ni se borra, y NUNCA se sobrescriben ni se borran cambios del usuario.
- NUNCA se desarrolla sobre `main`. Antes de modificar nada se comprueban el estado de Git y la rama activa; si hay cambios pendientes ajenos a la tarea, se dice antes de seguir.
- Cada cambio va en su propia rama, creada desde `main` **antes** de tocar ningún fichero, con prefijo y número de spec (`feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `chore/` + `NNNN-nombre`), y sin mezclar cambios de otras funcionalidades. Si la extensión `git` de Spec Kit está instalada, la rama la crea ella, sin duplicarla.
- Durante la implementación, commits pequeños, coherentes y descriptivos en esa rama, con Conventional Commits: tipo en inglés y descripción en español (`docs(0078): …`).
- Antes de integrar: pruebas y comprobaciones en OK, y se enseñan los ficheros modificados, los commits y el resultado.
- Push, PR, merge en `main`, etiquetas y despliegues, SOLO con la autorización del usuario para ese cambio («pásalo»).
- Cada paso a `main` es una versión publicada y lleva su etiqueta anotada `vAAAA.MM.DD-N`.
- NINGÚN comando destructivo de Git (`reset --hard`, `push --force`, `rebase` o `--amend` de lo subido, `clean`, borrar ramas o etiquetas…) sin autorización expresa.

Flujo obligatorio de cada petición: estado del repositorio → rama base → rama del cambio → spec → plan → tareas → análisis → implementación → commits → pruebas → resumen → autorización → integración.

## Restricciones técnicas

- Python siempre con `.venv\Scripts\python.exe`; JSON con `encoding="utf-8"` y `ensure_ascii=False`.
- `plan_bd.py` es el único que lee y escribe el plan, y `datos_bd.py` la única puerta a los datos de Garmin (`pg8000`, escrituras *upsert*).
- Entre llamadas a la API de Garmin en bucle se mantiene la pausa existente.
- Windows 11, PowerShell y Git Bash; los `.bat` con CRLF y rutas relativas.

## Flujo de trabajo

0. Estado de Git y **rama del cambio** desde `main` (principio VIII, regla `git.md`).
1. `/speckit-specify` crea `specs/NNNN-nombre/spec.md` (4 cifras) en estado `borrador`.
2. `/speckit-clarify` si quedan `[NEEDS CLARIFICATION]`.
3. **Aprobación del usuario** de la spec: pasa a `aprobada`.
4. `/speckit-plan` y `/speckit-tasks`; `/speckit-analyze` antes de implementar. El plan también lo aprueba el usuario.
5. `/speckit-implement`: `en curso`, tarea a tarea, marcando `[X]` solo lo verificado.
6. Fase fija de **Registro y cierre** de `tasks.md` y estado `cerrada`, con commits en la rama.
7. Resumen (ficheros, commits y pruebas), autorización del usuario e integración con `pasar-a-main.md`, con su etiqueta.

Excepciones sin spec (se registran como «sin spec» en `CHANGELOG.md`): erratas de una línea, cambios del plan dictados en el chat (`plan.md`) y apuntes de peso (`peso.md`).

## Gobierno

- Esta constitución se cambia con una spec, como cualquier otro cambio, y se sube la versión: mayor si se quita o cambia un principio, menor si se añade uno, parche si es redacción.
- `/speckit-analyze` trata como crítico cualquier incumplimiento de un principio.
- La política de Git está en la regla `git.md`; si cambia, se revisa el principio VIII en el mismo cambio.
- `comprobar.py specs` comprueba el formato y el cierre de las specs; `comprobar.py reglas` y `docs`, que reglas e ingeniería inversa estén al día.

**Versión**: 1.1.0 | **Aprobada**: 2026-12-06 | **Último cambio**: 2026-12-06
