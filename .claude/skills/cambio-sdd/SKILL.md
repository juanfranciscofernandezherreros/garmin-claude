---
name: cambio-sdd
description: Guía cualquier cambio del proyecto con especificación previa (SDD): escribe la spec, espera la aprobación, implementa, verifica y registra en CHANGELOG.md. Úsalo siempre que el usuario pida añadir, cambiar, arreglar o quitar algo del código, del plan, de la interfaz o de la documentación.
---

# Cambio con SDD

## Regla

Ningún cambio se implementa sin spec aprobada. Y ningún cambio queda sin registro. La referencia del proceso está en [specs/README.md](../../../specs/README.md).

## Excepciones

Solo se salta la spec en dos casos, y se dice explícitamente en el registro:
- El usuario pide algo puntual que ya sabe que quiere, por ejemplo cambiar una sesión del plan que dictó en el chat (eso lo cubre `cambiar-plan`, que sí registra).
- Una corrección de una errata de una sola línea.

Aun así, se registra en `CHANGELOG.md` con «sin spec» y el motivo.

## Pasos

### 1. Entender la petición

Lee lo que pide el usuario y, si hace falta, mira el código afectado. Si no está claro qué quiere, pregunta antes de escribir la spec.

### 2. Escribir la spec

1. Busca el siguiente número libre en `specs/` (`0001`, `0002`…).
2. Copia [specs/_plantilla.md](../../../specs/_plantilla.md) a `specs/NNNN-nombre-corto.md`.
3. Rellena problema, objetivo, alcance, criterios de aceptación (comprobables), diseño, riesgos y verificación.
4. Deja el estado en `borrador`.

### 3. Pedir aprobación

Enseña al usuario un resumen corto de la spec: objetivo, qué incluye y qué no, y los criterios de aceptación. Pregunta si la aprueba.

**No implementes hasta que diga que sí.** Si pide cambios, actualiza la spec y vuelve a preguntar.

Cuando apruebe, cambia el estado a `aprobada`.

### 4. Implementar

- Cambia el estado a `en curso`.
- Sigue la spec. Si aparece algo que no estaba contemplado, **para**, actualiza la spec y vuelve al paso 3.
- Usa los skills de apoyo cuando encajen: `cambiar-plan` para sesiones, `ajustar-resumen` para reglas del Resumen, `actualizar-dashboard` para regenerar.

### 5. Verificar

- Comprueba cada criterio de aceptación con el método que indica la spec. Marca `[x]` solo los que hayas comprobado.
- Para cambios de interfaz, usa `verificar-dashboard`.
- Si algún criterio no se puede comprobar, déjalo sin marcar y dilo.

### 6. Registrar

1. **Changelog:** añade una entrada al principio de `CHANGELOG.md` con fecha, título, spec, qué, por qué, ficheros, verificación y commit (si lo hay).
2. **Documentación:** actualiza `ARQUITECTURA.md` (con el skill `documentar-cambios`) y el README si cambia el uso.
3. **Spec:** cambia el estado a `cerrada` y añade una línea en su registro de cambios con la fecha.

### 7. Cerrar

Resume al usuario en pocas líneas: qué se cambió, qué criterios se verificaron y cuáles no, y dónde está el registro. Pregunta si quiere subir el cambio a GitHub; no hagas commit ni push sin su permiso.

## Reglas

- La spec y el changelog no contienen datos personales concretos: ni peso, ni resultados con nombre, ni datos de salud.
- Una spec no se borra. Si queda obsoleta, se marca como `descartada` con el motivo, o se crea otra que la sustituya.
- Nombres de ficheros de spec en minúsculas y con guiones: `0007-agenda-filtro-tipo.md`.
