---
name: cambio-sdd
description: Guía cualquier cambio del proyecto con SDD completo: crea la carpeta de spec (spec.md, backlog.md y tareas.md), espera la aprobación, implementa tarea a tarea, verifica y registra en CHANGELOG.md. Úsalo siempre que el usuario pida añadir, cambiar, arreglar o quitar algo del código, del plan, de la interfaz o de la documentación.
---

# Cambio con SDD

## Regla

Ningún cambio se implementa sin spec aprobada. Cada spec es una carpeta con `spec.md`, `backlog.md` y `tareas.md`. Y ningún cambio queda sin registro. El proceso completo está en [specs/README.md](../../../specs/README.md).

## Excepciones

Solo se salta la spec en dos casos, y se registra como «sin spec» con el motivo:
- Una errata de una sola línea.
- Un cambio de plan dictado en el chat, que lo cubre `cambiar-plan`.

## Pasos

### 1. Entender la petición

Lee lo que pide el usuario y, si hace falta, mira el código afectado. Si no está claro qué quiere, pregunta antes de escribir la spec.

### 2. Crear la carpeta de la spec

1. Busca el siguiente número libre en `specs/` (`0001`, `0002`…).
2. Copia `specs/_plantilla/` a `specs/NNNN-nombre-corto/`.
3. Rellena `spec.md`: problema, objetivo, alcance, criterios de aceptación comprobables, diseño, riesgos y verificación. Estado `borrador`.
4. Deja `backlog.md` con lo que ya sepas que queda fuera de alcance (puede estar vacío).
5. Desglosa `tareas.md`: cada tarea ligada a sus criterios. Si una tarea resuelve un ítem de backlog de cualquier spec, indícalo en la columna «Backlog» (`0002/B2`). Antes de escribir el plan, revisa los backlogs de las specs anteriores por si la petición resuelve alguno.

### 3. Pedir aprobación

Enseña al usuario un resumen corto: objetivo, qué incluye y qué no, criterios y número de tareas. Pregunta si aprueba `spec.md` y el plan de tareas.

**No implementes hasta que diga que sí.** Si pide cambios, actualiza los ficheros y vuelve a preguntar. Al aprobar, `spec.md` pasa a `aprobada`.

### 4. Implementar tarea a tarea

- `spec.md` pasa a `en curso`. En `tareas.md`, la tarea activa pasa a `en curso`.
- Si esa tarea resuelve un ítem de backlog, en el **mismo paso** cambia el ítem a `en curso (spec NNNN, Tn)` en el backlog de su spec de origen.
- Al terminar una tarea, márcala `hecha` solo si la has comprobado. Si resuelve un ítem de backlog, en el **mismo paso** cambia el ítem a `hecho (spec NNNN, Tn)`. No lo dejes para el cierre.
- Si una tarea no se puede hacer como está escrita, márcala `bloqueada` con el motivo y vuelve a la spec.
- Si aparece algo que no estaba contemplado: si es necesario para el objetivo, para, actualiza la spec y pide aprobación. Si no lo es, va a `backlog.md`.
- Usa los skills de apoyo cuando encajen: `cambiar-plan` para sesiones, `ajustar-resumen` para reglas del Resumen, `actualizar-dashboard` para regenerar.

### 5. Verificar

- Comprueba cada criterio de aceptación con el método de la spec. Marca `[x]` solo los comprobados.
- Para cambios de interfaz, usa `verificar-dashboard`.
- Si algún criterio no se puede comprobar, déjalo sin marcar y dilo.

### 6. Registrar y cerrar

1. **Changelog:** entrada al principio de `CHANGELOG.md` con fecha, título, spec, qué, por qué, ficheros, verificación y commit.
2. **Documentación:** `ARQUITECTURA.md` con el skill `documentar-cambios`, y el README si cambia el uso.
3. **Revisión al cierre del backlog (obligatoria):**
   - Comprueba el estado de cada ítem del `backlog.md` de esta spec: `pendiente`, `en curso (…)`, `hecho (…)` o `descartado` con motivo.
   - Comprueba que cada tarea `hecha` con un ítem en la columna «Backlog» tiene ese ítem marcado `hecho` en su spec de origen.
   - Rellena la sección «Revisión al cierre» con la fecha. Si no hubo ítems, «Sin pendientes».
   - Marca el criterio `CA-cierre` de `spec.md`.
4. **Spec:** solo después del paso 3, `spec.md` pasa a `cerrada` con su línea en el registro de cambios.
4b. **Ingeniería inversa alineada (spec 0024):**
   - Añade a `docs/criterios.md` una fila por cada criterio de esta spec, con su veredicto (`Cumple`, `Cumple, ampliado por NNNN`, `Histórico`, `No cumple → corregido` o `No cumple → backlog`) y la prueba concreta.
   - Añade su resumen de una línea a `docs/fuente/historial.json`.
   - Si el cambio afecta a la arquitectura, actualiza el texto de `docs/fuente/` (y `docs/fuente/ficheros.json` si hay ficheros nuevos).
   - Ejecuta `.\.venv\Scripts\python.exe docs\generar.py`. Si dice «No se ha generado», añade lo que pide y repite.
5. **Comprobación automática:** ejecuta `.\.venv\Scripts\python.exe comprobar.py specs`. Debe dar `specs: OK`. Comprueba en todas las specs cerradas que no quedan criterios sin marcar ni tareas sin hacer, que existe la «Revisión al cierre» y que cada ítem de backlog resuelto por una tarea hecha está en `hecho`. Al final ejecuta también `comprobar.py reglas` (spec 0020), que avisa si un `.py` o `.bat` nuevo no está en `paths:` de su regla, y `comprobar.py docs` (specs 0023 y 0024), que falla si `docs/ingenieria-inversa.html` no es exactamente lo que genera `docs/generar.py`: la spec no se cierra con la ingeniería inversa desalineada. Si da `ERROR`, corrígelo antes de dar la spec por cerrada.
6. Resume al usuario: qué cambió, qué criterios se verificaron, cuáles no, y dónde está el registro. Pregunta si quiere subir a GitHub; no hagas commit ni push sin su permiso.

## Reglas

- Ni la spec, ni el backlog, ni el changelog contienen datos personales concretos.
- Nunca borres una spec. Si queda obsoleta, márcala `descartada` con el motivo o `sustituida por NNNN`.
- No hay backlog global. Cada ítem vive en el backlog de la spec donde surgió.
- Nombres de carpeta en minúsculas y con guiones: `0007-agenda-filtro-tipo`.
