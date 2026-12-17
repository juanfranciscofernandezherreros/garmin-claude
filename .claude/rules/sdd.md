# Proceso SDD

**Excepción aprobada, solo 0096:** consultar la sección «Excepción temporal aprobada: programa 0096» de la constitución y `specs/0096-auditoria-rendimiento/planificacion-futura/DECISIONES-DEFINITIVAS.md`. En esa rama se amplía la spec activa y se ejecuta A–N sin crear nuevas ramas ni pedir otra vez las aprobaciones. Pruebas de aceptación agrupadas al final de todas las implementaciones; no se aplazan hooks, seguridad, diagnósticos previos imprescindibles, validaciones focalizadas necesarias ni auditorías obligatorias. Commits locales y registro de decisiones; corrección autónoma dentro de alcance, objetivos de rendimiento no alcanzados se registran, nuevos defectos fuera de alcance al backlog. No se relajan privacidad, equivalencia, verificación ni puerta de auditoría. No push de implementación ni merge sin permiso específico. Las instrucciones ordinarias de abajo se aplican salvo esta excepción expresa, que caduca al cerrar 0096.


**Excepción aprobada, solo 0106:** en `feature/0106-amplify-multiusuario` Codex y Claude Code pueden implementar y verificar las tareas aprobadas, alternándose mediante handoff y sin escribir simultáneamente. La auditoría independiente del candidato corresponde a un agente que no haya implementado sus cambios; si ambos han contribuido a la implementación, se requiere un tercer auditor independiente autorizado por el propietario. Ver la excepción temporal 0106 de la constitución. Caduca con el cierre de esa spec; el reparto ordinario y todas las demás garantías se conservan.

Todo cambio del proyecto (código, plan, interfaz, documentación o configuración) lleva su spec. **Desde la spec 0077 se hace con Spec Kit** (spec 0076); las specs 0001–0076 siguen con el formato antiguo, que se describe en [specs/README.md](../../specs/README.md) y no se convierte.

## Con Spec Kit (specs nuevas)

0. **Rama:** antes de nada, estado de Git, `HEAD` en `origin/main` y `GIT_BRANCH_NAME=<prefijo>/<NNNN>-<nombre>`, con el número que tendrá la spec: la extensión `git` de Spec Kit crea la rama al lanzar `/speckit-specify` (regla `git.md`, spec 0080). Todo lo que sigue se hace en ella, con commits por el camino; los hooks rechazan lo que se salga de la política.
1. **Spec:** `/speckit-specify` crea `specs/NNNN-nombre/spec.md` (**4 cifras**) con la plantilla en español de `.specify/templates/overrides/`, en estado `borrador`. Si quedan `[NEEDS CLARIFICATION]`, `/speckit-clarify`.
2. **Aprobación del usuario** de `spec.md`: pasa a `aprobada`. Sin su sí, no se sigue. Si durante el trabajo aparece algo nuevo, se vuelve a la spec.
3. **Plan y tareas:** `/speckit-plan` (`plan.md`, con la comprobación de la constitución) y `/speckit-tasks` (`tasks.md`). `/speckit-analyze` antes de implementar. El plan también lo aprueba el usuario.
4. **Implementación:** `/speckit-implement` o a mano, tarea a tarea (`en curso`). Una tarea se marca `[X]` solo después de verificarla.
5. **Pendientes:** lo que surge fuera de alcance va a la tabla «Pendientes fuera de alcance» de `spec.md` (no hay `backlog.md`). Si una tarea resuelve un pendiente de otra spec, lo cita (`0075/B1` en las antiguas, `0077/P2` en las nuevas) y, al marcarla `[X]`, ese pendiente pasa a `hecho (spec NNNN, Tnnn)` **en ese momento** en su spec de origen.
6. **Registro y cierre:** la última fase de `tasks.md` es fija: comprobaciones, regenerar sin sincronizar, navegador, `ARQUITECTURA.md` (y README si cambia el uso), `CHANGELOG.md`, `docs/criterios.md` (una fila por cada `SC-`) con `docs/fuente/historial.json` y `python docs/generar.py`, y la sección «Estado del producto» de `specs/README.md` si cambia lo que hace el producto o lo que está en curso. Después, `**Estado**: cerrada` y la línea de cierre en «Registro de cambios de la spec».

## Reparto entre agentes (spec 0082)

El reparto siguiente es el ordinario; únicamente 0106 permite que cualquiera de los dos agentes ejecute los pasos 4 a 6, con las garantías de su excepción.

El proceso es el mismo con Codex y con Claude Code; quién hace cada paso lo fija `AGENTS.md` (principio IX de la constitución):

- **Codex**: pasos 1 a 3 (`$speckit-specify`, `$speckit-clarify`, `$speckit-plan`, `$speckit-tasks` y `$speckit-analyze`). No implementa.
- **Claude Code**: pasos 4 a 6. Antes de implementar o de reanudar comprueba que `spec.md` está `aprobada` o `en curso` y que su registro recoge la aprobación de la spec y la del plan (en `en curso`, sigue por la primera tarea sin `[X]`); si no, no toca código de producción y lo dice. No cambia requisitos aprobados: si hace falta, vuelve a la spec y pide la aprobación.
- **El usuario**: las aprobaciones de los pasos 2 y 3 y el «pásalo».
- Los estados de la spec no cambian (`borrador`, `aprobada`, `en curso`, `cerrada`, `descartada`, `sustituida`) y cada aprobación se apunta en su «Registro de cambios de la spec».
- Al pasar de un agente a otro, la transferencia de `AGENTS.md`: rama y artefactos commiteados, nunca la conversación. Desde la spec 0084, se deja `handoff.md` y se ejecuta `comprobar.py transferencia <handoff.md>` antes de editar. Si Codex no está, Claude hace todos los pasos.

Las reglas de producto viven en la constitución (`.specify/memory/constitution.md`); estas reglas las desarrollan, `AGENTS.md` es el contrato común de los agentes (spec 0082) y `CLAUDE.md` es la memoria técnica. Si no coinciden, manda la constitución y se corrige el otro fichero en el mismo cambio (spec 0079).

## Specs antiguas (0001–0076)

Tienen `spec.md`, `backlog.md` y `tareas.md` (plantilla en `specs/_plantilla/`). No hay backlog global: cada spec tiene el suyo. Si se toca una de ellas, sus ítems siguen su ciclo: `en curso (spec NNNN, Tn)` al empezar la tarea que los resuelve y `hecho (spec NNNN, Tn)` al terminarla, en el backlog de origen; y ninguna se cierra sin su «Revisión al cierre».

## Lo que comprueba `comprobar.py specs`

- Número de 4 cifras en cada carpeta y `create-new-feature.ps1` con `{0:0000}` (una actualización de Spec Kit lo devolvería a 3).
- Specs antiguas cerradas: criterios marcados, tareas `hecha`, backlog citado en `hecho` y «Revisión al cierre».
- Specs de Spec Kit cerradas: `spec.md`, `plan.md` y `tasks.md`; ninguna tarea sin `[X]`; ningún `[NEEDS CLARIFICATION]`; línea de cierre en el registro; pendientes citados en `hecho`.
- Las reglas (spec 0020). `docs/ingenieria-inversa.html` atrasado (spec 0024) **avisa sin bloquear** (spec 0099): se regenera cuando el propietario lo pida.

## Excepciones

Además de la excepción temporal 0096 indicada al inicio, las únicas excepciones ordinarias al proceso son las erratas de una línea, los cambios de plan dictados en el chat (ver `plan.md`) y los apuntes de peso (ver `peso.md`). Aun así se registran en `CHANGELOG.md` con «sin spec».
