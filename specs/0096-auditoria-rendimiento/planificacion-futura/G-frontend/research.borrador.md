# Investigación preliminar — G-frontend

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Perfilar React/ECharts; reducir trabajo probado, no memoizar todo. Virtualizar solo con evidencia, preservar teclado/foco; carga diferida si mejora inicio sin dañar navegación. No mover cálculos deportivos a React.

## Rutas y dependencias

frontend/src/ (localizar Forma/Actividad, hooks/gráficas), frontend/tests/, harness web.

Origen: 0096/P22, 0096/P23, 0096/P24, 0096/P25, 0096/P26. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Fluidez en Forma y Actividad y consulta del progreso de media.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
