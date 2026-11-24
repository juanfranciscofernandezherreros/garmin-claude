# Especificaciones (SDD)

Cada cambio del proyecto es una carpeta en `specs/` con tres ficheros:

```
specs/NNNN-nombre-corto/
├── spec.md      SDD: problema, objetivo, alcance, criterios, diseño y verificación
├── backlog.md   pendientes que surgen fuera del alcance
└── tareas.md    plan de tareas con su estado
```

La plantilla está en [_plantilla/](_plantilla/). Sin spec aprobada no se escribe código.

## Flujo

1. **Spec:** copiar `_plantilla/` a `specs/NNNN-nombre-corto/` (`NNNN` es el siguiente número libre) y rellenar `spec.md`.
2. **Aprobación:** el usuario revisa `spec.md`. Solo se implementa cuando dice que sí. Si pide cambios, se actualiza primero.
3. **Plan de tareas:** desglosar la spec en `tareas.md`, cada tarea ligada a sus criterios. Se revisa junto con la spec.
4. **Implementación:** tarea a tarea, marcando su estado. Si aparece algo que la spec no contempla, se para, se actualiza `spec.md` y se vuelve a pedir aprobación.
5. **Backlog:** lo que surge fuera de alcance va a `backlog.md`, no al código.
6. **Verificación:** se comprueba cada criterio de `spec.md`. Lo que no se pueda comprobar se dice explícitamente.
7. **Registro:** entrada en [CHANGELOG.md](../CHANGELOG.md), actualización de `ARQUITECTURA.md` y del README si aplica.
8. **Revisión del backlog (obligatoria):** cada ítem de `backlog.md` recibe su decisión (`pasa al backlog global`, `pasa a spec NNNN`, `hecho`, `descartado`). Los que siguen abiertos se añaden a [BACKLOG.md](../BACKLOG.md) con un ID global `BL-NNN`. Se rellena la sección «Revisión al cierre» con la fecha.
9. **Cierre:** solo con el paso 8 hecho, `spec.md` pasa a `cerrada` y las tareas quedan `hecha` o justificadas.

Si una spec resuelve un ítem del backlog global, al abrirla ese ítem pasa a `en spec NNNN`, y al cerrarla a `hecho`.

## Estados de la spec

| Estado | Significado |
|---|---|
| `borrador` | Escrita, pendiente de aprobación. |
| `aprobada` | El usuario la ha aceptado. Se puede implementar. |
| `en curso` | Implementación en marcha. |
| `cerrada` | Implementada, verificada y registrada. |
| `descartada` | No se hace. Se deja la carpeta con el motivo. |

## Reglas

- `spec.md` describe **qué** y **por qué**, con criterios comprobables. El «cómo» va en su sección de diseño, en pocas líneas.
- Cada tarea de `tareas.md` cubre al menos un criterio. Ninguna se marca `hecha` sin verificarla.
- **Ninguna spec se cierra sin la «Revisión al cierre» de su backlog** y sin sincronizar [BACKLOG.md](../BACKLOG.md). Es el criterio fijo `CA-cierre` de la plantilla.
- Las specs no se borran nunca. Si quedan obsoletas, se marcan `descartada` o se sustituyen por otra spec que lo indique.
- Los cambios pequeños también llevan las tres partes, pero cortas.
- Ni las specs, ni los backlogs, ni el changelog contienen datos personales concretos (peso, resultados con nombre, datos de salud).
