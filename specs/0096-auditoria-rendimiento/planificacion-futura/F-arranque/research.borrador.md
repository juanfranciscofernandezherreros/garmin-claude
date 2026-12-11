# Investigación preliminar — F-arranque

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Separar instalación/build/montaje/readiness/contenido. Reusar build válido con huella de entradas, evitar arranque redundante; recuperar fallo, no cerrar procesos ajenos. P28 antes de comparar frío.

## Rutas y dependencias

backend/app/cli/servidor_local.py, frontend/montaje.py, lanzadores, harness arranque.

Origen: 0096/P21. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Permite consultar antes el entrenamiento; no cambia sincronización.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
