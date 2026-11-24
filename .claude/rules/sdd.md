# Proceso SDD

Todo cambio del proyecto (código, plan, interfaz, documentación o configuración) sigue [specs/README.md](../../specs/README.md).

1. **Carpeta de spec primero:** `specs/NNNN-nombre/` con `spec.md`, `backlog.md` y `tareas.md`, a partir de `specs/_plantilla/`.
2. **Aprobación del usuario** de `spec.md` y del plan. Sin su sí, no se implementa. Si durante el trabajo aparece algo nuevo, se vuelve a la spec.
3. **Implementación tarea a tarea** y verificación de cada criterio.
4. **Registro:** entrada en `CHANGELOG.md`, backlog clasificado y actualización de `ARQUITECTURA.md` (y del README si cambia el uso).

Las únicas excepciones son las erratas de una línea y los cambios de plan dictados en el chat (cubiertos por `cambiar-plan`). Aun así se registran con «sin spec».

El skill `cambio-sdd` lleva el proceso paso a paso.
