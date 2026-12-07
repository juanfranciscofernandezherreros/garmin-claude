# Modelo de datos de auditoría

## Informe de auditoría

- `spec`: identificador de la spec.
- `commit_auditado`: hash completo e inmutable.
- `auditor`: agente que revisa.
- `estado`: preparada, en curso, corregir, verificada o cerrada.
- `riesgo`: menor, funcional o crítico, con justificación.
- `veredicto`: APROBADA, APROBADA CON OBSERVACIONES o BLOQUEADA.
- `hallazgos`: lista de identificador, gravedad, fichero/líneas, evidencia, impacto y resolución.
- `comprobaciones`: superadas, fallidas y omitidas con motivo.
- `ciclos`: número de correcciones y reauditorías.
- `fecha`: fecha de emisión.

## Riesgo y nivel de auditoría

| Riesgo | Qué entra | Nivel exigido |
|---|---|---|
| `menor` | Documentación o texto sin cambio de comportamiento | `automática` (CI y comprobaciones) o `independiente` |
| `funcional` | Cambia lo que hace el producto o el proceso | Según impacto: `automática` o `independiente`, razonado en la justificación |
| `crítico` | Datos, privacidad, credenciales, escritura en Garmin o Supabase, Git y protección de `main`, o difícil de deshacer | `independiente` |

La justificación es obligatoria. Con nivel `independiente`, quien audita no puede ser quien implementa. La clasificación la hace una persona o el auditor: no se calcula sola ni elige modelo.

## Campos añadidos al validar

- `commit_anterior`: `ninguno` sin correcciones; tras una, el hash auditado antes.
- `verificacion_final`: `sí` solo en la auditoría posterior a la segunda corrección.
- Estado de cada hallazgo: `abierto`, `corregido` o `aceptado` (solo P2 y P3).

## Reglas de transición

`preparada → en curso → verificada/corregir`; `corregir → en curso`; `verificada → cerrada` solo con veredicto no bloqueante y CI aplicable correcto. Un cambio de commit invalida el informe, salvo los commits que solo tocan `audit.md` y `handoff.md` de la spec auditada.
