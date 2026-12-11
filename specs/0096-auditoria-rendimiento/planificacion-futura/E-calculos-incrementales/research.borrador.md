# Investigación preliminar — E-calculos-incrementales

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Mapear dependencias antes de caché por vista; recomposición parcial frente a íntegra; invalidación por usuario, fecha y transacción. No persistir derivados sin spec.

## Rutas y dependencias

backend/app/services/, backend/app/domain/, repositorios y pruebas golden/caché.

Origen: 0096/P20. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Acelera métricas deportivas conservando cálculo completo como oráculo.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
