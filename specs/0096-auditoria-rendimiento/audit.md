# Informe de auditoría 0096

- **Spec**: 0096-auditoria-rendimiento
- **Commit auditado**: 2a7bd8b689c1954322f67d327cb216a587b93aca
- **Commit anterior**: ninguno
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: funcional
- **Justificación del riesgo**: la rama añade infraestructura de medición y documentación sin cambios en el código de producto; la revisión encontró problemas de aislamiento local y trazabilidad de las mediciones.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: no repetida por el auditor. `evidencias/verificacion.md` registra 18/19 comprobaciones obligatorias superadas antes de regenerar documentación; `comprobar.py docs`, `specs` y `git` se registraron después como OK. No consta una ejecución final de `comprobar.py ci` con las 19 obligatorias en OK.
- **Fecha**: 2026-12-10

## Qué revisa el auditor

En la copia oficial y en la rama del handoff se validó la transferencia y se revisaron la spec, el plan, las tareas M4, el diff `origin/main...2a7bd8b689c1954322f67d327cb216a587b93aca`, el informe de rendimiento, el índice y el registro de evidencias, las guardas y las capas de medición. No se leyeron `.env`, `.garmin_tokens`, `data/`, la base real ni servicios reales. No se repitieron mediciones o pruebas de CI. No se modificó código de producto.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | omitida | No repetida por el auditor; el registro de implementación no muestra las 19 comprobaciones obligatorias superadas en una ejecución final posterior a regenerar la documentación. |
| transferencia | no | superada | `comprobar.py transferencia specs/0096-auditoria-rendimiento/handoff.md`: OK en la copia oficial y la rama indicadas. |
| alcance_y_diff | no | superada | `git diff --name-status origin/main...HEAD`: los cambios de producto, frontend, contrato y dependencias no aparecen en el diff. |
| guardas_y_aislamiento | no | fallida | La revisión estática encontró que la prueba de arranque en frío altera el directorio de compilación compartido de esta copia. |
| trazabilidad_de_evidencias | no | fallida | En varias capas el commit registrado no contiene aún el código del medidor que produjo los datos. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `backend/tests/performance/auditoria/arranque.py:34`; `frontend/montaje.py:53-66` | La ruta de arranque en frío elimina `frontend/dist-react/.huella` y después `montaje.asegurar("build")` recompila en `frontend/dist-react`. Esto ocurre en cada muestra fría y no queda contenido dentro del directorio temporal de la medición. | `arranque.montar(..., frio=True)` borra la marca del directorio real de salida; `asegurar` usa `SALIDAS["build"] == "dist-react"` y ejecuta el build ahí. | La medición puede reemplazar o dejar incompleto el build local preexistente de esta copia si la compilación falla; el escenario no está aislado completamente en el directorio temporal. | Mover el build frío a una copia/salida aislada y conservar intacto el `dist-react` existente; repetir y registrar la medición. | abierto |
| A-002 | P2 | `backend/tests/performance/auditoria/medidas.py:190-194`; `specs/0096-auditoria-rendimiento/evidencias/indice.md:7-21` | Las evidencias guardan el `HEAD` corto, pero no el estado de trabajo ni una huella del código del medidor. El propio índice admite que, en varias capas, el medidor estaba sin confirmar y entró en el commit siguiente. Por ejemplo, `arranque.json` anota `af3e36f`, mientras `arranque.py` aparece en `5efb5ec`; `backend.json` anota `5efb5ec`, mientras `api.py` aparece en `60b7ebd`; `sync.json` anota `2a014bc`, mientras `sync.py` aparece en `021c7eb`; `escala.json` anota `021c7eb`, mientras `escala.py` aparece en `a86cfb5`. | `Ejecucion.__init__` solo registra `git rev-parse --short HEAD`; los historiales de los ficheros confirman que el medidor se confirmó después de las mediciones correspondientes. | No se puede reconstruir desde el commit anotado el código exacto que generó esas cifras. La salvedad está documentada, pero FR-001 y SC-001 piden una referencia reproducible que identifique la medición. | Repetir las mediciones tras confirmar el harness o registrar una huella reproducible de fuentes y estado de trabajo junto al producto de referencia. | abierto |

## Instrucciones de corrección para Claude

El estado `corregir` indica que esta auditoría no autoriza el cierre ni la integración. Claude debe corregir estos puntos en la rama de la spec, verificar los cambios, actualizar las evidencias afectadas y dejar un nuevo `handoff.md` para Codex. No debe cambiar requisitos aprobados ni editar este informe; Codex lo reevaluará contra el nuevo commit.

### A-001 — aislar la compilación en frío

1. En `backend/tests/performance/auditoria/arranque.py`, evitar borrar `frontend/dist-react/.huella` y evitar que el caso frío invoque un build que vacíe o escriba en `frontend/dist-react`.
2. Compilar el bundle frío en una carpeta temporal propia de la medición y pasar explícitamente esa carpeta a `montaje.construir_dist` como bundle de origen. La carpeta temporal debe limpiarse al salir, también si npm o el servidor fallan.
3. Añadir una comprobación automatizada que prepare un `frontend/dist-react` existente con contenido y una huella centinela; ejecutar la ruta de montaje con éxito y con fallo simulado, y demostrar que ambos elementos quedan idénticos y que se limpian los temporales propios.
4. Repetir la medición de arranque frío afectada y actualizar los JSON, el índice, el informe y `evidencias/verificacion.md`. No conservar la cifra anterior como si proviniera del nuevo método.

### A-002 — hacer reproducible la procedencia de las mediciones

1. Confirmar el código del harness antes de volver a medir; no generar evidencias con el medidor modificado sin confirmar.
2. En cada evidencia registrar el SHA completo del commit del producto y el SHA completo del harness usado. Si el harness no está en un commit, registrar una huella criptográfica del conjunto exacto de fuentes y señalar expresamente que el árbol estaba modificado. Preferir un commit limpio para la nueva línea base.
3. Repetir las capas cuya procedencia actual no identifica el código ejecutado: arranque, API/SQL/perfiles, sincronización y escala. Revisar también las tres evidencias web: comparten `f6b186b` con el commit que añadió el harness y necesitan que el registro demuestre que el código medido corresponde al commit declarado.
4. Actualizar `evidencias/indice.md`, las cifras y citas del informe y `evidencias/verificacion.md`; comprobar que desde los SHAs registrados se pueden recuperar el producto y los medidores exactos.

### Nueva transferencia

Después de corregir, Claude debe ejecutar y registrar las comprobaciones aplicables, incluido `comprobar.py ci` completo después de regenerar documentación; dejar el diff y la rama limpios salvo los artefactos de transferencia; actualizar el handoff con el nuevo SHA y el destinatario Codex; y validar `comprobar.py transferencia`. Codex auditará el commit nuevo. No se debe marcar T040 como terminada ni cerrar la spec hasta que la reauditoría lo permita.

## Veredicto

`BLOQUEADA`: quedan abiertos dos hallazgos P2 sobre aislamiento del build local y procedencia reproducible de las mediciones. La comprobación obligatoria `ci` tampoco está acreditada como superada en una ejecución final completa. La evidencia de escala declara el escenario de 20.000 actividades como no ejecutado por memoria; ese límite y las interacciones y capas con una sola sesión están identificados en el índice y el informe, sin presentarlos como mediciones completas.
