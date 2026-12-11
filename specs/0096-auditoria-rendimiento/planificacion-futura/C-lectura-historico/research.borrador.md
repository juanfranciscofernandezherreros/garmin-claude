# Investigación preliminar — C-lectura-historico

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Inventariar campos usados por dominio, separar resumen/detalle y proyecciones SQL; mantener orden, snapshot, usuario y precisión. Evitar N+1, coordinar contrato D; no truncar histórico requerido.

## Rutas y dependencias

backend/app/repositories/garmin_data.py, servicios dashboard/vistas, schemas/routers si aprobados, golden e integración.

Origen: 0096/P15, 0096/P16, 0096/P19. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Reduce espera de análisis de volumen y tiradas largas sin cambiar resultados.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
