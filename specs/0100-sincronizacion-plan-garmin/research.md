# Investigación y decisiones

## Decisión 1: separar descarga, comparación y aplicación

- **Decisión**: descargar no escribe en Garmin; comparar no escribe; aplicar es el único flujo que puede escribir y exige confirmación.
- **Motivo**: reduce el riesgo de escrituras accidentales y permite revisar conflictos.
- **Alternativas**: sincronización automática al abrir PLAN, Garmin siempre manda y PLAN siempre manda; todas se descartan por pérdida de control o sobrescritura.

## Decisión 2: clasificación conservadora

- **Decisión**: usar identidad Garmin cuando exista; sin ella, proponer equivalencia solo con fecha y contenido estructurado inequívocos.
- **Motivo**: títulos y textos libres no son identificadores fiables.

## Decisión 3: resultados inciertos

- **Decisión**: una interrupción después de iniciar una escritura queda incierta y bloquea el reenvío hasta consultar o resolver manualmente.
- **Motivo**: no hay transacción distribuida entre PostgreSQL y Garmin.

## Decisión 4: retención mínima

- **Decisión**: guardar identidad, fechas, contenido deportivo necesario, clasificación y resultado resumido; nunca respuestas completas, PDF o credenciales.
