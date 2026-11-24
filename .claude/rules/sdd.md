# Proceso SDD

Todo cambio del proyecto (código, plan, interfaz, documentación o configuración) sigue [specs/README.md](../../specs/README.md).

1. **Carpeta de spec primero:** `specs/NNNN-nombre/` con `spec.md`, `backlog.md` y `tareas.md`, a partir de `specs/_plantilla/`.
2. **Aprobación del usuario** de `spec.md` y del plan. Sin su sí, no se implementa. Si durante el trabajo aparece algo nuevo, se vuelve a la spec.
3. **Implementación tarea a tarea** y verificación de cada criterio.
4. **Backlog al día:** si una tarea resuelve un ítem de backlog (columna «Backlog» de `tareas.md`), ese ítem pasa a `en curso (spec NNNN, Tn)` cuando la tarea empieza y a `hecho (spec NNNN, Tn)` cuando la tarea queda `hecha`. Se cambia **en el backlog de la spec de origen y en ese momento**, no al final.
5. **Registro:** entrada en `CHANGELOG.md` y actualización de `ARQUITECTURA.md` (y del README si cambia el uso).
5b. **Ingeniería inversa alineada (spec 0024):** los criterios de la spec, con su veredicto y prueba, en `docs/criterios.md`; su resumen en `docs/fuente/historial.json`; y `python docs/generar.py`. `comprobar.py specs` falla si `docs/ingenieria-inversa.html` no coincide con lo generado, así que specs e ingeniería inversa quedan alineadas en cada cambio.
6. **Revisión al cierre:** comprobar el estado de cada ítem del backlog y rellenar la sección con la fecha. Sin esto, la spec no se cierra.

No hay backlog global: cada spec tiene el suyo.

Las únicas excepciones al proceso son las erratas de una línea y los cambios de plan dictados en el chat (cubiertos por `cambiar-plan`). Aun así se registran con «sin spec».

El skill `cambio-sdd` lleva el proceso paso a paso.
