# Especificación: La comprobación de reglas no mira las copias de trabajo

**Carpeta**: `specs/0077-reglas-sin-worktrees/`

**Creada**: 2026-12-06

**Estado**: cerrada

**Petición**: lo que pidió el usuario: "comprobar.py reglas (y por tanto comprobar.py specs) falla cuando se ejecuta desde la carpeta principal C:\Develop\garmin-claude porque recorre también las copias de trabajo de .claude/worktrees/ (worktrees de git creados por las sesiones de Claude, ignorados en .git/info/exclude) y exige declarar en python.md cada .py de esas copias. La función _ficheros() de comprobar.py solo excluye .venv, .git, node_modules y __pycache__. Hay que excluir .claude/worktrees para que la comprobación solo mire los ficheros del propio proyecto, desde la carpeta principal y desde una copia de trabajo, sin dejar de detectar un .py o .bat nuevo del proyecto sin regla. Nombre corto: reglas-sin-worktrees."

**Qué aporta a la media**: nada directamente. Es mantenimiento del proceso: que las comprobaciones den un resultado fiable en la carpeta del usuario para que los cambios del plan y del dashboard se cierren bien.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Comprobar desde la carpeta principal (Prioridad: P1)

El usuario, o Claude al pasar un cambio a main, ejecuta la comprobación de reglas (o la de specs, que la incluye) en `C:\Develop\garmin-claude`. Hoy, si hay copias de trabajo de otras sesiones en `.claude/worktrees/`, salen cientos de errores de ficheros que no son del proyecto y la comprobación falla.

**Por qué esta prioridad**: es el fallo que se ha visto; mientras exista, un error real queda escondido entre los falsos y la comprobación pierde su valor.

**Prueba independiente**: en la carpeta principal, con copias de trabajo presentes, la comprobación de reglas sale en OK.

**Escenarios de aceptación**:

1. **Dado** que hay una o más copias de trabajo en `.claude/worktrees/`, **cuando** se comprueban las reglas desde la carpeta principal, **entonces** no aparece ningún fichero de esas copias y el resultado es OK.
2. **Dado** lo mismo, **cuando** se comprueban las specs desde la carpeta principal, **entonces** la parte de reglas no falla por las copias.

---

### Historia 2 - Seguir detectando lo que falta (Prioridad: P1)

Un `.py` o `.bat` nuevo del proyecto sin su regla sigue haciendo fallar la comprobación, tanto desde la carpeta principal como desde una copia de trabajo.

**Por qué esta prioridad**: es el motivo de existir de la comprobación (specs 0011 y 0020); el arreglo no puede apagarla.

**Prueba independiente**: un fichero `.py` nuevo, sin regla, en la raíz del proyecto hace fallar la comprobación; al quitarlo vuelve a OK.

**Escenarios de aceptación**:

1. **Dado** un `.py` nuevo del proyecto que ninguna regla nombra, **cuando** se comprueban las reglas, **entonces** sale como error, desde la carpeta principal y desde una copia de trabajo.
2. **Dado** un `.bat` nuevo sin regla, **cuando** se comprueban las reglas, **entonces** sale como error.

---

### Casos límite

- ¿Qué pasa si no hay ninguna copia de trabajo? Todo igual que hoy.
- ¿Qué pasa si la comprobación se ejecuta **dentro** de una copia de trabajo? Esa copia es el proyecto: sus ficheros se comprueban como hoy (no se excluye a sí misma).
- ¿Y otra carpeta de Claude, como `.claude/rules/` o `.claude/skills/`? Se siguen mirando; solo se dejan fuera las copias de trabajo.
- ¿Y el resto de exclusiones (`.venv`, `.specify`, compilados de la APK y de la app nativa)? No cambian.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La comprobación de reglas DEBE dejar fuera todo lo que haya bajo `.claude/worktrees/` de la carpeta que se comprueba.
- **FR-002**: La comprobación DEBE seguir dando error por cada `.py` o `.bat` del proyecto que ninguna regla nombra.
- **FR-003**: El aviso de «un patrón de regla no coincide con nada» DEBE calcularse solo con los ficheros del proyecto, sin las copias de trabajo.
- **FR-004**: El resultado DEBE ser el mismo ejecutando desde la carpeta principal y desde una copia de trabajo del mismo commit.
- **FR-005**: Las demás exclusiones de la comprobación DEBEN seguir igual.
- **FR-006** *(añadido al planificar)*: La comprobación de specs NO DEBE dar error a una spec de Spec Kit que no esté cerrada porque aún no tenga `plan.md` o `tasks.md`; esos ficheros solo se exigen al cerrarla.
- **FR-007** *(añadido tras implementar)*: La comprobación de documentación DEBE reconocer como cerradas las specs de los dos formatos (`**Estado:** cerrada` y `**Estado**: cerrada`) al exigir que el historial y la auditoría de `docs/ingenieria-inversa.html` las mencionen.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Desde la carpeta principal, con al menos una copia de trabajo presente, la comprobación de reglas sale en OK con 0 errores y el mismo número de ficheros del proyecto que desde una copia de trabajo del mismo commit.
- **SC-002**: Un `.py` de prueba sin regla en la raíz provoca exactamente 1 error, desde la carpeta principal y desde una copia de trabajo; al quitarlo, 0.
- **SC-003**: La comprobación de specs y la de documentación salen en OK desde la carpeta principal.
- **SC-004**: La generación del dashboard, sin sincronizar, sigue con todo en OK.
- **SC-005**: Una spec de Spec Kit en curso con `spec.md` y `plan.md`, sin `tasks.md`, no da ningún error; la misma spec cerrada sin `tasks.md` da 1.
- **SC-006**: La comprobación de documentación cuenta las mismas specs cerradas que la de specs, y una spec de Spec Kit cerrada que falte en el historial da error.

## Supuestos

- Las copias de trabajo de Claude siempre están en `.claude/worktrees/` (es donde las crea la aplicación y lo que ignora `.git/info/exclude`).
- Ningún fichero del proyecto vive bajo `.claude/worktrees/`.
- El cambio no toca el dashboard: no hace falta reiniciarlo ni revisar pestañas, más allá de que la generación siga en OK.

## Datos sensibles *(obligatorio)*

- No toca datos personales: solo qué rutas mira una comprobación.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Valorar si otras comprobaciones que recorren carpetas (`docs/generar.py` usa git y no le afecta) necesitan la misma exclusión | Análisis de la spec 0077 | baja | descartado (2026-12-06): no es urgente; el usuario decide no seguir con él |

## Registro de cambios de la spec

- 2026-12-06 — creada con `/speckit-specify` (primera spec con Spec Kit).
- 2026-12-06 — aprobada por el usuario.
- 2026-12-06 — al planificar, `comprobar.py specs` falló con esta misma spec («faltan tasks.md») estando en curso: fallo de la spec 0076. Se añaden FR-006 y SC-005.
- 2026-12-06 — plan aprobado por el usuario, con FR-006.
- 2026-12-06 — tras `/speckit-analyze`, a petición del usuario: SC-001, SC-003 y FR-004 se verifican también en la carpeta principal real antes de pasar a main (tareas T005 y T007).
- 2026-12-06 — implementada con `/speckit-implement`, verificada y cerrada. P1 sigue `pendiente`; no resuelve pendientes de otras specs.
- 2026-12-06 — al cerrar, `docs` contaba 71 specs cerradas y `specs` 72: `docs()` solo reconocía `**Estado:** cerrada` (otro fallo de la spec 0076). El usuario aprueba añadirlo como FR-007 y SC-006; la spec vuelve a `en curso`.
- 2026-12-06 — FR-007 implementado y verificado (T016–T017); cerrada de nuevo. P1 sigue `pendiente`.
- 2026-12-06 — P1 → `descartado` por decisión del usuario (no es urgente).
