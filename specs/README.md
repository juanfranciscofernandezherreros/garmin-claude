# Especificaciones (SDD)

Cada cambio del proyecto empieza por una especificación. Sin spec aprobada no se escribe código.

## Flujo

1. **Spec:** crear `specs/NNNN-nombre-corto.md` a partir de [_plantilla.md](_plantilla.md). `NNNN` es el siguiente número libre (0001, 0002…).
2. **Aprobación:** el usuario revisa la spec. Solo se implementa cuando dice que sí. Si pide cambios, se actualiza la spec primero.
3. **Implementación:** se cambia el código siguiendo la spec. Si durante el trabajo aparece algo que la spec no contempla, se para, se actualiza la spec y se vuelve a pedir aprobación.
4. **Verificación:** se comprueba cada criterio de aceptación de la spec. Los que no se puedan comprobar se dicen explícitamente.
5. **Registro:** entrada en [CHANGELOG.md](../CHANGELOG.md) y actualización de `ARQUITECTURA.md` y README si aplica.
6. **Cierre:** la spec cambia su estado a `cerrada` con la fecha.

## Estados de una spec

| Estado | Significado |
|---|---|
| `borrador` | Escrita, pendiente de aprobación. |
| `aprobada` | El usuario la ha aceptado. Se puede implementar. |
| `en curso` | Implementación en marcha. |
| `cerrada` | Implementada, verificada y registrada. |
| `descartada` | No se hace. Se deja el fichero con el motivo. |

## Reglas

- Una spec describe **qué** y **por qué**, con criterios de aceptación comprobables. El «cómo» va en la sección de diseño, en pocas líneas.
- Los cambios pequeños (una errata, un texto) también llevan spec, pero corta.
- Las specs no se borran nunca. Si cambian, se marca la nueva como sustituta.
- No incluir en specs ni en el changelog datos personales concretos (peso, resultados con nombre, datos de salud).
