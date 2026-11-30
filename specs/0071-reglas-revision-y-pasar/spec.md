# 0071 — Reglas de revisión de pestañas y de «pásalo» (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** documentación y configuración
- **Afecta a:** `.claude/rules/revision-pestanas.md` y `.claude/rules/pasar-a-main.md` (nuevas), `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/reglas.json`, README
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El 30/11 se hicieron a mano dos cosas que el usuario quiere que salgan siempre igual: la revisión de todas las pestañas buscando lo que no cuadra y el paso de un cambio a main y a su dashboard («pásalo»). Hoy solo están en la memoria de una sesión.

## Objetivo

Que «revisa todas las pestañas» y «pásalo» den siempre el mismo resultado, en cualquier sesión.

## Alcance

**Incluye:**

1. **Regla `revision-pestanas.md`** (siempre). Cuando el usuario pida revisar las pestañas:
   - **Dónde:** el dashboard que sirve `notas_local.py` (`http://127.0.0.1:5182`), con los datos de ese momento. Sin sincronizar, salvo que lo pida.
   - **Qué:** abrir y leer las 10 pestañas (Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso).
   - **Cruces fijos:** km hechos y previstos de la semana (Hoy, Resumen, Agenda, Plan); sesión clave, tirada larga y próxima carrera; objetivo de la media y ritmos (Plan, Artículos, Resumen); peso, meta y previsión (Resumen, Nutrición, Peso); predicción y VO2 (Resumen, Forma); textos de la Agenda («Hoy toca», «Mañana toca»); textos sin traducir o en inglés; y lo que digan las Notas frente a las actividades.
   - **Resultado:** lo que cuadra, en pocas líneas; después las contradicciones **importantes** (dos pestañas dicen cosas distintas del mismo dato, o un texto confunde) y las **menores** (etiquetas, periodos distintos, recuentos), y aparte lo que es decisión del plan, no un fallo.
   - **Límites:** no cambia nada; los arreglos llevan spec. Las notas del usuario no se tocan. Sin datos de salud fuera del chat.
2. **Regla `pasar-a-main.md`** (siempre). Cuando el usuario diga «pásalo» (o lo equivalente) sobre un cambio terminado:
   1. `git status` y añadir los ficheros **uno a uno** (nunca `git add .`), sin `.env`, tokens ni datos.
   2. Commit en español con la línea `Co-Authored-By`, y subida de la rama.
   3. PR contra `main` y mezclarla.
   4. En la carpeta principal (`C:\Develop\garmin-claude`): `git pull --ff-only` y `build_dashboard.py` sin sincronizar, con todo en OK.
   5. Reiniciar `notas_local.py` si se ha tocado código (cerrar el programa y abrir `Abrir dashboard.bat`) y comprobar que `http://127.0.0.1:5182` sirve lo nuevo.
   6. Decir en una frase que ya está en su dashboard, con el enlace a la PR. Sin hablar de «worktree».
   - **Antes de pasarlo:** si el cambio toca la sincronización, no se sincroniza desde el dashboard ni desde la carpeta principal hasta que esté en main.
   - **Límites:** solo con el «pásalo» del usuario para ese cambio (CLAUDE.md: no hay commit ni push sin que lo pida). No compila ni instala las apps del móvil. Si algo falla (conflicto, comprobación en rojo), se para y se dice.
3. Las dos reglas en la tabla de `CLAUDE.md`, en `ARQUITECTURA.md`, en `docs/fuente/reglas.json` y en el README.

**No incluye:**
- La comprobación automática de las contradicciones en `comprobar.py` (otra spec).
- Una rutina programada: todo se hace al pedirlo.

## Criterios de aceptación

- [x] CA1 — `revision-pestanas.md` recoge dónde, qué, los cruces fijos, el formato del resultado y los límites.
- [x] CA2 — `pasar-a-main.md` recoge los seis pasos, la condición de la sincronización y los límites.
- [x] CA3 — Las dos reglas están en `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/reglas.json` y el README; `comprobar.py reglas`, `specs` y `docs` en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Dos ficheros de regla como `revision-media.md` (spec 0066). Sin código nuevo.
- Descartado: meter el paso a main en el skill `dashboard-al-dia`; son cosas distintas (ese skill no cambia código).

## Riesgos y datos sensibles

- `pasar-a-main.md` no da permiso general para subir: cada cambio necesita su «pásalo».
- La revisión enseña datos de salud solo en el chat.

## Verificación

Lectura de las reglas contra el alcance y `comprobar.py reglas`, `specs` y `docs`.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario, escrita y comprobada.
