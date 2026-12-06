# Especificación: Política de Git en la constitución

**Carpeta**: `specs/0078-politica-git/`

**Creada**: 2026-12-06

**Estado**: cerrada

**Petición**: el usuario pide incorporar a la constitución una política obligatoria de control de versiones con Git: conservar el historial; no desarrollar sobre `main`; comprobar estado y rama antes de modificar; una rama por cambio, creada antes de tocar ficheros, con prefijo (`feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `chore/`) y sin mezclar cambios; commits pequeños con Conventional Commits; pruebas antes de integrar; enseñar ficheros, commits y pruebas; su autorización para fusionar, hacer push o desplegar; nada de comandos destructivos sin autorización; etiquetas para las versiones publicadas; no sobrescribir cambios suyos; usar la gestión de ramas de Spec Kit si está disponible; avisar de cambios pendientes ajenos. Y un flujo fijo para cada petición (estado → rama base → rama → spec → plan → tareas → análisis → implementación con commits → pruebas → resumen → autorización → integración). Sin quitar los principios anteriores, conservando el historial y sin cambiar el comportamiento de la aplicación.

**Decisiones del usuario** (2026-12-06), donde la petición chocaba con `CLAUDE.md`:

| Choque | Decisión |
|---|---|
| «No hagas commit ni push sin que el usuario lo pida» frente a commits durante el desarrollo | Commits sí, en la rama del cambio, sin pedirlos; push, PR, merge y etiquetas solo con autorización («pásalo» lo es) |
| Ramas `claude/…` de la sesión frente a una rama con prefijo por cambio | Una rama nueva desde `main` por cambio, con prefijo y número de spec: `docs/0078-politica-git` |
| Conventional Commits frente a mensajes en español | Tipo estándar en inglés y descripción en español: `docs(0078): política de Git en la constitución` |
| Qué es una «versión publicada» | Cada paso a `main`: una etiqueta tras cada merge |

**Qué aporta a la media**: nada directamente. Es mantenimiento del proceso: cada cambio queda aislado, se puede revisar y deshacer, y lo que llega al dashboard queda identificado.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Cada cambio en su rama (Prioridad: P1)

Cuando el usuario pide un cambio, Claude mira el estado de Git, avisa de cambios ajenos y crea una rama desde `main` con el prefijo del tipo de cambio y el número de su spec, **antes** de tocar ningún fichero. Nunca trabaja sobre `main` ni reutiliza la rama de otro cambio.

**Por qué esta prioridad**: es la base de toda la política; sin ella las demás reglas no tienen dónde aplicarse.

**Prueba independiente**: leer la constitución, `CLAUDE.md` y las reglas y comprobar que dicen lo mismo sobre cuándo y cómo se crea la rama; este mismo cambio se hace en `docs/0078-politica-git`.

**Escenarios de aceptación**:

1. **Dado** un cambio nuevo, **cuando** Claude empieza, **entonces** enseña la rama activa y si hay cambios pendientes, y crea `<prefijo>/<NNNN>-<nombre>` desde `main` antes del primer fichero.
2. **Dado** que hay cambios pendientes que no son de la tarea, **cuando** Claude va a empezar, **entonces** lo dice y espera antes de seguir.
3. **Dado** un cambio sin spec (errata de una línea), **cuando** se hace, **entonces** también va en su rama (`fix/errata-…`).

---

### Historia 2 - Commits durante el trabajo, integración con autorización (Prioridad: P1)

Mientras implementa, Claude hace commits pequeños con Conventional Commits en español. Al terminar, enseña ficheros modificados, commits y resultado de las pruebas, y pide autorización. Solo con ella (el «pásalo») sube la rama, abre la PR, la mezcla y crea la etiqueta.

**Por qué esta prioridad**: cambia una regla de `CLAUDE.md` que hoy prohíbe los commits sin pedirlos; tiene que quedar igual en todos los sitios.

**Prueba independiente**: los ficheros del proceso dicen lo mismo; este cambio se hace con commits durante la implementación y se integra solo tras el «pásalo».

**Escenarios de aceptación**:

1. **Dado** un cambio en curso, **cuando** se termina una tarea verificada, **entonces** se puede hacer commit en la rama sin pedirlo, con mensaje `tipo(NNNN): descripción en español`.
2. **Dado** un cambio terminado, **cuando** Claude lo da por hecho, **entonces** enseña ficheros, commits y pruebas y pide autorización; no hace push sin ella.
3. **Dado** el «pásalo», **cuando** se mezcla en `main`, **entonces** se crea y se sube una etiqueta para esa versión.

---

### Historia 3 - Nada se pierde (Prioridad: P1)

El historial de Git y los cambios del usuario no se sobrescriben ni se borran: nada de comandos destructivos (`reset --hard`, `push --force`, `rebase` de ramas publicadas, `stash` y `checkout --` sobre cambios ajenos, borrar ramas o etiquetas) sin autorización expresa.

**Por qué esta prioridad**: es la regla que protege el trabajo del usuario.

**Prueba independiente**: la lista de comandos destructivos aparece en la regla y la constitución la cita.

**Escenarios de aceptación**:

1. **Dado** un conflicto o un `git pull --ff-only` que no avanza, **cuando** pasa, **entonces** se para y se dice, sin ningún comando destructivo.

---

### Casos límite

- ¿Y la rama `claude/…` que crea la aplicación para cada sesión? Es la copia de trabajo, no la rama del cambio: dentro de ella se crea la rama del cambio desde `main`.
- ¿Y los cambios que no tocan git (apuntes de peso, cambios del plan dictados en el chat)? Se guardan en Supabase, no en ficheros: no necesitan rama. Si tocan ficheros, sí.
- ¿Y la extensión `git` de Spec Kit? No está instalada (0076/B2, descartado). Si algún día se instala, las ramas las crea ella y no se duplican.
- ¿Qué pasa con el historial existente? No se reescribe: los commits antiguos no siguen Conventional Commits y se quedan así.
- ¿Dos cambios a la vez? Cada uno en su rama; no se mezclan.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La constitución DEBE incluir un principio nuevo de control de versiones con las 18 reglas pedidas, adaptadas con las decisiones del usuario, y el flujo obligatorio de 13 pasos, sin quitar ni cambiar el sentido de los principios I–VII.
- **FR-002**: Una regla nueva, `.claude/rules/git.md`, que se aplica siempre, DEBE desarrollar la política: comprobación previa, nombre de rama (`<prefijo>/<NNNN>-<nombre>`), commits, autorización, etiquetas, comandos destructivos y cambios ajenos.
- **FR-003**: `CLAUDE.md` DEBE dejar de prohibir los commits sin pedirlos (siguen prohibidos push, PR, merge y etiquetas sin autorización), pedir Conventional Commits en español y listar la regla nueva.
- **FR-004**: `pasar-a-main.md` DEBE añadir la etiqueta tras el merge y los mensajes con Conventional Commits, y enseñar ficheros, commits y pruebas antes de pedir el «pásalo».
- **FR-005**: `sdd.md` DEBE poner la creación de la rama como primer paso del proceso, antes de `/speckit-specify`.
- **FR-006**: La constitución DEBE subir a la versión 1.1.0 (principio nuevo) con su informe de sincronización, y su sección de gobierno DEBE seguir diciendo que mandan `CLAUDE.md` y las reglas.
- **FR-007**: El cambio NO DEBE tocar código de la aplicación ni el comportamiento del dashboard, de las apps ni de la sincronización, ni reescribir el historial de Git.
- **FR-008**: La documentación de las reglas (`docs/fuente/reglas.json`, `ARQUITECTURA.md`, la ingeniería inversa) DEBE incluir la regla nueva.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: La constitución tiene los 7 principios anteriores con el mismo sentido más el nuevo, versión 1.1.0, y ningún `[…]` sin rellenar.
- **SC-002**: Constitución, `CLAUDE.md`, `git.md`, `sdd.md` y `pasar-a-main.md` no se contradicen sobre commits, push, ramas, mensajes ni etiquetas (lectura cruzada, 0 contradicciones).
- **SC-003**: `comprobar.py specs` (con `reglas` y `docs`) sale en OK con la regla nueva.
- **SC-004**: `git diff main` del cambio no toca ningún `.py`, `.js`, `.bat`, `.kt` ni `.mc`, y la generación del dashboard sin sincronizar sigue con todo en OK.
- **SC-005**: Este mismo cambio cumple la política: rama `docs/0078-politica-git`, commits con Conventional Commits durante la implementación, resumen antes de pedir autorización y, tras el «pásalo», etiqueta en `main`.

## Supuestos

- «Versión publicada» = cada merge en `main`. Formato de la etiqueta: `vAAAA.MM.DD-N` (N empieza en 1 cada día), anotada, con el título del cambio.
- La rama se crea desde `origin/main` actualizado, aunque la sesión esté en una copia de trabajo `claude/…`.
- Las PR se siguen mezclando con commit de merge, como hasta ahora.
- «Despliegue en producción» = pasar a `main` y regenerar el dashboard, y compilar o instalar las apps, que ya se piden aparte.

## Datos sensibles *(obligatorio)*

- No toca datos personales: solo texto del proceso. Los mensajes de commit y las etiquetas siguen sin datos de salud (`privacidad.md`).

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Que `comprobar.py` avise si un commit nuevo no sigue Conventional Commits o si se trabaja sobre `main` | Diseño de la spec 0078 | baja | hecho (spec 0080, T008) |

## Registro de cambios de la spec

- 2026-12-06 — creada con `/speckit-specify`, en la rama `docs/0078-politica-git`, con las cuatro decisiones del usuario sobre los choques con `CLAUDE.md`.
- 2026-12-06 — aprobada por el usuario.
- 2026-12-06 — plan aprobado por el usuario.
- 2026-12-06 — implementada en `docs/0078-politica-git` con commits por fase, verificada y cerrada. P1 sigue `pendiente`; no resuelve pendientes de otras specs. T017: resumen enseñado y autorización pedida; la integración y la etiqueta, con el «pásalo».
