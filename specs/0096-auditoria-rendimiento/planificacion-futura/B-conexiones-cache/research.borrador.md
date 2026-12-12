# Investigación preliminar — B-conexiones-cache

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Pool acotado por proceso con devolución, rollback y descarte; mantener pg8000 si viable. Comparar escaneo por petición frente a TTL o alternativa que preserve aviso. P14 solo tras perfil residual. No desactivar TLS ni validaciones.

## Rutas y dependencias

backend/app/repositories/connection.py, huella.py, backend/app/services/dashboard_cache.py, dashboard_service.py, ciclo de vida API y tests.

Origen: 0096/P12, 0096/P13, 0096/P14. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Respuesta más rápida del panel de entrenamiento, sin cambiar cálculos.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
