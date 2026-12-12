# Investigación preliminar — D-api-por-pestanas

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Inventariar campos/consumidores y duplicidad semántica. Contrato mínimo compatible y versionado; retirar solo con aprobación y sin consumidores. Evitar waterfalls y snapshot inconsistente; React solo pinta.

## Rutas y dependencias

backend/app/api/, backend/app/schemas/, docs/openapi-v1.json, frontend/src/, cliente generado y tests.

Origen: 0096/P17, 0096/P18. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Reduce descarga sin alterar contenido de vistas.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
