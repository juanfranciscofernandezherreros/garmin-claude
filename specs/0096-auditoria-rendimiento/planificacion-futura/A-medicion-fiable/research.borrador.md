# Investigación preliminar — A-medicion-fiable

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Confirmado: servidor_fixtures invoca comprobar._buscar_navegador; montaje.asegurar admite raiz y construir_dist admite compilado. Reutilizar detector existente y build aislado, no borrar dist-react/.huella real. El benchmark histórico también compila: revisar aislamiento, timeouts, CDP y selectores.

## Rutas y dependencias

frontend/tests/lib/servidor_fixtures.py, frontend/tests/lib/navegador.cjs, frontend/tests/performance/benchmark.cjs, backend/tests/performance/auditoria/medidas.py, arranque.py, test_medidas.py, test_arranque.py, frontend/montaje.py.

Origen: 0096/P10, 0096/P27, 0096/P28. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Fiabilidad de mediciones; sin mejora deportiva directa.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
