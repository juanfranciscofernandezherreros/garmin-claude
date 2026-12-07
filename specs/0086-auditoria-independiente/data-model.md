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

## Reglas de transición

`preparada → en curso → verificada/corregir`; `corregir → en curso`; `verificada → cerrada` solo con veredicto no bloqueante y CI aplicable correcto. Un cambio de commit invalida el informe.
