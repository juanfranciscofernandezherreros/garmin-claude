# Especificaciones (SDD)

Cada cambio del proyecto es una carpeta en `specs/NNNN-nombre-corto/`, con **4 cifras**. Desde la spec 0077 se hacen con **Spec Kit** (spec 0076). Las 0001–0076 siguen con el formato antiguo (más abajo) y no se convierten.

## Estado del producto

*Al día a 2026-12-13 (spec 0099). Se actualiza al cerrar una spec que cambie lo que hace el producto o lo que está en curso.*

**Qué hace hoy:** descarga Garmin Connect al PostgreSQL local, que es la única base (spec 0091; `backend/app/cli/garmin_sync.py` y `garmin_details.py`, también desde el botón «Sincronizar con Garmin»), guarda en él el plan de entrenamiento hacia la Media Maratón de Madrid y enseña un dashboard en React y TypeScript de 11 pestañas con diseño premium, barra lateral y tema claro u oscuro con fuente Inter local (specs 0093 y 0094; Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas, Peso y Entrenamientos) en `http://127.0.0.1:5180`, que lee y escribe solo por la API local `/api/v1/` (127.0.0.1:5182): notas, agenda de comidas, peso, báscula, plan, comparación de dos entrenamientos y sincronización. Todo el Python de producto está en `backend/` y la página, en `frontend/`. Es la única interfaz (spec 0095): se retiraron las apps del móvil, la del reloj, el HTML sin conexión y los snapshots; la sincronización solo trae datos de Garmin. Las comprobaciones de `comprobar.py` vigilan plan, coherencia entre pestañas, topología, contrato, interfaz, specs, reglas, documentación y la política de Git. Pendiente de probar con la base y los datos reales (0091/P3).

**Proceso:** Spec Kit desde la 0077, con la política de Git de la 0078 (rama por cambio, Conventional Commits, etiqueta en cada paso a `main`), que desde la 0080 se cumple sola: la extensión `git` de Spec Kit crea la rama, Claude Code no edita fuera de ella, los hooks de `.githooks/` rechazan lo que incumple y `comprobar.py git` avisa del resto. Desde la 0082, dos agentes con el mismo proceso: Codex analiza y planifica, Claude Code implementa y verifica, con el contrato común de `AGENTS.md` y la constitución 5.0.0; desde la 0084, cada transferencia deja `handoff.md` y se valida con `comprobar.py transferencia` antes de editar. Desde la 0085, cada PR contra `main` pasa en GitHub Actions la matriz de `comprobar.py ci` (check «CI / calidad obligatoria»), la misma que en local; el ruleset de `main` aún no la exige (0085/P1).

La 0106 (acceso multiusuario en Amplify) está **en curso**: implementada en su rama (identidad verificada, aislamiento por usuario en la base, lista positiva, panel vacío y vistas sin plan, cuotas con fallo cerrado, cuenta propia y aviso de cuenta sin Garmin) y desplegada solo en el preview de la rama, donde el registro está abierto. En producción no hay nada hasta integrarla: entonces el registro quedará abierto por decisión del propietario, pero el panel para cuentas nuevas seguirá cerrado (sin conexión con Garmin) hasta la evidencia de coste. Faltan las comprobaciones en Windows y CI, el coste y los textos de privacidad, y la revisión del propietario (sin tercer auditor, constitución 13.0.0).

La 0098 está cerrada: la pestaña «Entrenamientos» (la undécima) importa el PDF mensual, lo lee en este ordenador (reglas fijas e IA local de respaldo) y crea y programa en Garmin Connect solo la sesión revisada y confirmada; quedan pendientes los PDF escaneados, medir el modelo local y avisar de sesiones repetidas (0098/P1, P5 y P6).

La 0099 está cerrada: PLAN, Hoy y Agenda enseñan varias sesiones por día, incluidas las creadas desde «Entrenamientos», y la misma sesión no se publica dos veces; quedan pendientes los cambios hechos en Garmin Connect y la equivalencia con la previsión base (0099/P1 y P3). Necesita la migración `backend/db/migrations/0099_plan_sesiones.sql`.

La 0096 (auditoría de rendimiento hasta 20 000 actividades) está cerrada e integrada: lectura incremental y detalle compacto en la base, vistas sin la ficha de cada actividad (`GET /api/v1/vistas/actividad/{id}`, `GET /api/v1/estado`), conexiones reutilizadas y copia de seguridad (`backend/app/cli/copia.py`). Con 20 000 actividades el arranque en frío (22 s) y la memoria (5,3 GB) no mejoran.

La spec 0088 (PostgreSQL local seleccionable por entorno) está cerrada e integrada; sus tareas, comprobaciones y auditoría independiente constan en su carpeta.

Las specs 0037 y 0086 están descartadas por decisión del propietario y se conservan solo como histórico.

**Pendientes abiertos:** unos 80, repartidos en las specs 0025–0085 (en `backlog.md` las antiguas y en la tabla de `spec.md` las nuevas). Para verlos:

```powershell
git grep -n -E "\| pendiente \|\s*$" -- "specs/*/backlog.md" "specs/*/spec.md"
```

La historia completa, spec a spec, está en `docs/ingenieria-inversa.html` (historial y auditoría) y en `CHANGELOG.md`.

## Con Spec Kit (desde la 0077)

```
specs/NNNN-nombre-corto/
├── spec.md      /speckit-specify: historias, requisitos FR-, criterios SC-, estado, datos sensibles,
│                pendientes fuera de alcance (sustituye a backlog.md) y registro de cambios
├── plan.md      /speckit-plan: contexto técnico y comprobación de la constitución
├── tasks.md     /speckit-tasks: tareas T001… por historia y la fase fija de registro y cierre
└── research.md, data-model.md, quickstart.md, contracts/, checklists/   si hacen falta
```

1. `/speckit-specify «qué quiero»` → `spec.md` en `borrador`. Si quedan `[NEEDS CLARIFICATION]`, `/speckit-clarify`.
2. **El usuario aprueba** la spec (`aprobada`).
3. `/speckit-plan`, `/speckit-tasks` y `/speckit-analyze`. El usuario aprueba el plan.
4. `/speckit-implement` (`en curso`): tarea a tarea, `[X]` solo lo verificado.
5. Fase de **registro y cierre** de `tasks.md` y `**Estado**: cerrada`, con su línea en el registro de cambios.

- **Plantillas** en español: `.specify/templates/overrides/`. **Constitución**: `.specify/memory/constitution.md`, donde viven las reglas de producto; manda sobre `CLAUDE.md` y `.claude/rules/` (spec 0079).
- **Numeración:** Spec Kit numera con 3 cifras de serie; el proyecto lo cambia a 4 en `.specify/scripts/powershell/create-new-feature.ps1`, y `comprobar.py specs` avisa si una actualización lo deshace.
- **Pendientes:** en la tabla de `spec.md` (`P1`, `P2`…), con los mismos estados que los ítems de backlog. Una tarea que resuelve uno lo cita (`0077/P2`, o `0075/B1` si es de una spec antigua). Al marcarla `[X]`, el pendiente pasa a `hecho (spec NNNN, Tnnn)` en su spec de origen; `comprobar.py specs` lo exige.
- **Estados de la spec:** los mismos de la tabla de abajo.
- **Criterios en `docs/criterios.md`:** una fila por cada `SC-`.

## Formato antiguo (0001–0076)

Cada cambio era una carpeta en `specs/` con tres ficheros:

```
specs/NNNN-nombre-corto/
├── spec.md      SDD: problema, objetivo, alcance, criterios, diseño y verificación
├── backlog.md   pendientes que surgen fuera del alcance, con su estado
└── tareas.md    plan de tareas con su estado y el ítem de backlog que resuelve cada una
```

La plantilla antigua está en [_plantilla/](_plantilla/) y solo sirve para tocar una spec de ese formato. Sin spec aprobada no se escribe código. No hay backlog global: cada spec tiene el suyo.

## Flujo

1. **Spec:** copiar `_plantilla/` a `specs/NNNN-nombre-corto/` (`NNNN` es el siguiente número libre) y rellenar `spec.md`.
2. **Aprobación:** el usuario revisa `spec.md`. Solo se implementa cuando dice que sí. Si pide cambios, se actualiza primero.
3. **Plan de tareas:** desglosar la spec en `tareas.md`. Cada tarea indica sus criterios y, si resuelve un ítem de backlog de cualquier spec, cuál (`0002/B2`).
4. **Implementación:** tarea a tarea, marcando su estado. Si aparece algo que la spec no contempla, se para, se actualiza `spec.md` y se vuelve a pedir aprobación.
5. **Backlog al día:** cuando una tarea que resuelve un ítem de backlog cambia de estado, el ítem cambia **en ese momento** en el backlog de su spec de origen: `en curso (spec NNNN, Tn)` al empezar y `hecho (spec NNNN, Tn)` al terminar. Lo nuevo que surge fuera de alcance se añade al `backlog.md` de la spec actual.
6. **Verificación:** se comprueba cada criterio de `spec.md`. Lo que no se pueda comprobar se dice explícitamente.
7. **Registro:** entrada en [CHANGELOG.md](../CHANGELOG.md), actualización de `ARQUITECTURA.md` y del README si aplica.
8. **Revisión al cierre:** se comprueba que el estado de cada ítem del backlog es correcto y se rellena la sección «Revisión al cierre» con la fecha.
9. **Cierre:** solo con el paso 8 hecho, `spec.md` pasa a `cerrada`.

## Estados de la spec

| Estado | Significado |
|---|---|
| `borrador` | Escrita, pendiente de aprobación. |
| `aprobada` | El usuario la ha aceptado. Se puede implementar. |
| `en curso` | Implementación en marcha. |
| `cerrada` | Implementada, verificada y registrada. |
| `descartada` | No se hace. Se deja la carpeta con el motivo. |
| `sustituida por NNNN` | Otra spec la reemplaza. Se deja la carpeta como histórico. |

## Estados de un ítem de backlog

`pendiente` · `en curso (spec NNNN, Tn)` · `hecho (spec NNNN, Tn)` · `descartado` (con motivo).

Un ítem que una spec **descarta** (decide no hacerlo) no se pone en la columna «Backlog» de la tarea: esa columna es para los ítems que la tarea **resuelve**, y `comprobar.py specs` espera que queden en `hecho` (aclarado en la spec 0021).

## Reglas

- `spec.md` describe **qué** y **por qué**, con criterios comprobables. El «cómo» va en su sección de diseño, en pocas líneas.
- Cada tarea de `tareas.md` cubre al menos un criterio. Ninguna se marca `hecha` sin verificarla.
- **El estado de un ítem de backlog sigue a su tarea.** Nunca se cierra una tarea que resuelve un ítem sin actualizar ese ítem.
- Ninguna spec se cierra sin su «Revisión al cierre» (criterio fijo `CA-cierre`).
- Las specs no se borran nunca. Si quedan obsoletas, se marcan `descartada` o `sustituida por NNNN`.
- Los cambios pequeños también llevan las tres partes, pero cortas.
- Ni las specs, ni los backlogs, ni el changelog contienen datos personales concretos (peso, resultados con nombre, datos de salud).
