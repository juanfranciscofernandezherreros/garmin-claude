# Investigación preliminar — N-auditoria-final

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Consolidar resultados de hijos, sin duplicar código. Una fuente canónica por dato, preservar historia y controles. Comparar base/final si equivalente y registrar riesgos.

## Rutas y dependencias

specs/0096-auditoria-rendimiento/spec.md, ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/, docs/generar.py, suites/harness.

Origen: 0096/P1, 0096/P2, 0096/P9. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Consolida fiabilidad, rendimiento y comprensión de la evolución de media.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
