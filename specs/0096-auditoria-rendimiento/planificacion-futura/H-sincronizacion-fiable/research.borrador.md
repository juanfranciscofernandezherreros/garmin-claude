# Investigación preliminar — H-sincronizacion-fiable

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Propagar fallo lista CLI→servicio→API/UI. Estado parcial/fallo/éxito según contrato aprobado, no alterar pausas ni reintentos reales, idempotencia. Sustituir Garmin antes de importar en pruebas.

## Rutas y dependencias

backend/app/cli/garmin_sync.py, backend/app/services/sync_service.py, router sync/cliente, test_sincronizacion.py.

Origen: 0096/P11. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Evita creer que el volumen está actualizado cuando faltan actividades.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
