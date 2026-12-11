# Investigación preliminar — J-pruebas-ci

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Cobertura de ramas con denominador explícito, propiedades/casos límite, mutación acotada. Checks deterministas de bytes/consultas/conexiones, no umbrales de reloj ruidosos. Required check con permiso específico.

## Rutas y dependencias

backend/tests/, frontend/tests/, comprobar.py, .github/workflows/ci.yml, docs y configuración GitHub si autorizada.

Origen: 0096/P4, 0096/P7. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Reduce regresiones de cálculos y datos del entrenamiento.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
