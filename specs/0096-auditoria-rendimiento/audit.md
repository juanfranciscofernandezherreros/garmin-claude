# Informe de auditoría 0096

- **Spec**: 0096-auditoria-rendimiento
- **Commit auditado**: 415b1a9e22179dc17a028e832946a08f37774bf0
- **Commit anterior**: ninguno
- **Auditor**: Codex
- **Estado**: verificada
- **Riesgo**: funcional
- **Justificación del riesgo**: la rama añade infraestructura de medición y documentación sin cambios en el código de producto; A-001, A-002 y la única comprobación de CI no superada quedan aceptadas expresamente por el propietario.
- **Nivel de auditoría**: independiente
- **Veredicto**: APROBADA CON OBSERVACIONES
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: la ejecución registrada obtuvo 18/19 comprobaciones obligatorias en OK; falló `docs` antes de regenerar documentación y `comprobar.py docs` pasó después por separado. El propietario acepta expresamente esa única comprobación pendiente y ordena no repetir CI. La aceptación es una excepción de la puerta de auditoría, no una afirmación de que la ejecución original obtuviera 19/19.
- **Fecha**: 2026-12-10

## Qué revisa el auditor

Se revisaron el handoff actualizado, el commit `415b1a9e22179dc17a028e832946a08f37774bf0`, las auditorías anteriores de los commits `116e21384da33df069497522620b66833514fa63` y `2a7bd8b689c1954322f67d327cb216a587b93aca`, y la decisión final del propietario sobre A-001, A-002 y CI. La transferencia se validó en la rama indicada. Desde el commit auditado anterior solo cambian `audit.md` y `handoff.md`. No se repitieron CI ni mediciones. No se leyeron `.env`, `.garmin_tokens`, `data/`, la base real ni servicios reales.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | superada | Excepción aceptada por el propietario según la decisión final del handoff: la ejecución registrada tuvo 18/19 obligatorias en OK; `docs` falló antes de regenerar documentación y pasó después por separado. CI completa no se repite. «Superada» refleja la aceptación de la puerta, no un resultado técnico 19/19 de una sola ejecución. |
| transferencia | no | superada | `comprobar.py transferencia specs/0096-auditoria-rendimiento/handoff.md`: OK en la copia y rama indicadas. Avisó de cambios posteriores al commit base, correspondientes a `audit.md` y `handoff.md`. |
| alcance_y_diff | no | superada | Desde el informe anterior solo cambian `audit.md` y `handoff.md`; no hay cambios de producción. |
| guardas_y_aislamiento | no | superada | Revisión completada; A-001 queda como observación aceptada por el propietario, sin corrección. |
| trazabilidad_de_evidencias | no | superada | Revisión completada; A-002 queda como observación aceptada por el propietario, sin corrección. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `backend/tests/performance/auditoria/arranque.py:34`; `frontend/montaje.py:53-66` | La ruta de arranque en frío elimina `frontend/dist-react/.huella` y después `montaje.asegurar("build")` recompila en `frontend/dist-react`. Esto ocurre en cada muestra fría y no queda contenido dentro del directorio temporal de la medición. | `arranque.montar(..., frio=True)` borra la marca del directorio real de salida; `asegurar` usa `SALIDAS["build"] == "dist-react"` y ejecuta el build ahí. | La medición puede reemplazar o dejar incompleto el build local preexistente de esta copia si la compilación falla; el escenario no está aislado completamente en el directorio temporal. | El propietario acepta mantener este comportamiento sin corregirlo; queda como observación conocida, no como problema resuelto. | aceptado |
| A-002 | P2 | `backend/tests/performance/auditoria/medidas.py:190-194`; `specs/0096-auditoria-rendimiento/evidencias/indice.md:7-21` | Las evidencias guardan el `HEAD` corto, pero no el estado de trabajo ni una huella del código del medidor. El propio índice admite que, en varias capas, el medidor estaba sin confirmar y entró en el commit siguiente. Por ejemplo, `arranque.json` anota `af3e36f`, mientras `arranque.py` aparece en `5efb5ec`; `backend.json` anota `5efb5ec`, mientras `api.py` aparece en `60b7ebd`; `sync.json` anota `2a014bc`, mientras `sync.py` aparece en `021c7eb`; `escala.json` anota `021c7eb`, mientras `escala.py` aparece en `a86cfb5`. | `Ejecucion.__init__` solo registra `git rev-parse --short HEAD`; los historiales de los ficheros confirman que el medidor se confirmó después de las mediciones correspondientes. | No se puede reconstruir desde el commit anotado el código exacto que generó esas cifras. La salvedad está documentada, pero FR-001 y SC-001 piden una referencia reproducible que identifique la medición. | El propietario acepta conservar las evidencias sin repetirlas ni corregir su procedencia; la limitación sigue vigente. | aceptado |

## Veredicto

`APROBADA CON OBSERVACIONES`: el propietario acepta A-001 y A-002 sin corregirlos; quedan como observaciones conocidas, no como problemas resueltos. También acepta la única comprobación no superada de CI (`docs` en la ejecución de 18/19), que después pasó al ejecutarse por separado. No se repitió CI. La aceptación expresa del propietario se registra como excepción para esta puerta; no altera los resultados originales ni afirma que hubiera una ejecución 19/19.
