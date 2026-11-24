# Proceso SDD

Todo cambio del proyecto (código, plan, interfaz, documentación o configuración) sigue [specs/README.md](../../specs/README.md).

1. **Carpeta de spec primero:** `specs/NNNN-nombre/` con `spec.md`, `backlog.md` y `tareas.md`, a partir de `specs/_plantilla/`.
2. **Aprobación del usuario** de `spec.md` y del plan. Sin su sí, no se implementa. Si durante el trabajo aparece algo nuevo, se vuelve a la spec.
3. **Implementación tarea a tarea** y verificación de cada criterio.
4. **Registro:** entrada en `CHANGELOG.md` y actualización de `ARQUITECTURA.md` (y del README si cambia el uso).
5. **Backlog al cierre (obligatorio):** cada ítem del `backlog.md` de la spec recibe su decisión, los abiertos pasan a `BACKLOG.md` (raíz) con un ID `BL-NNN`, y se rellena la «Revisión al cierre» con la fecha. **Sin esto, la spec no se cierra.**
6. Si la spec resuelve un ítem de `BACKLOG.md`, márcalo `en spec NNNN` al empezar y `hecho` al cerrar.

Las únicas excepciones son las erratas de una línea y los cambios de plan dictados en el chat (cubiertos por `cambiar-plan`). Aun así se registran con «sin spec».

El skill `cambio-sdd` lleva el proceso paso a paso.
