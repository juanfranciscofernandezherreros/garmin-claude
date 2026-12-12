# Investigación preliminar — I-calidad

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Extraer validación a dominio puro, preservar mensajes/CLI; modularizar comprobaciones con fachada. Revisar redirect_stdout global, imports relativos/ciclos, lint/tipos graduales aprobados.

## Rutas y dependencias

comprobar.py, backend/app/repositories/training_plan.py, dominio, servicios, backend/tests/unit/test_architecture.py.

Origen: 0096/P3. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Reduce defectos en cálculos y plan sin modificar entrenamiento.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
