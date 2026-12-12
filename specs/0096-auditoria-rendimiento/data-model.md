# Modelo de datos de auditoría — 0096

Sin cambios en tablas, contratos ni datos del producto. Modelo de evidencia propuesto (JSON UTF-8, versión de formato 1).

- run: schema_version, identificador aleatorio no personal, commit producto/harness, fecha, perfil entorno (SO, CPU/RAM, Python, Node, PostgreSQL, navegador, configuración), comandos reproducibles sin rutas privadas, semilla, hash de fixtures, cardinalidades por tabla.
- scenario: identificador estable, capa, operación, tamaño, fecha de referencia, modo fixture/conectado, caché, viewport, tema, CPU throttle, calentamiento, repeticiones, condiciones de éxito y timeout, versión del método.
- measurement: scenario_id, métrica, unidad, muestras numéricas sintéticas o medidas agregadas, número intentado/exitoso, errores por categoría, p50/p95/p99 si válidos, min/max, IQR, método de percentil, alcance de CPU/RSS, limitación. No usar cero para no disponible; usar null y razón.
- comparison: referencias a dos runs, verificación de equivalencia de condiciones, diferencia absoluta/relativa (si base no cero), variabilidad, veredicto comparable/no comparable.
- finding: identificador, escenario y métrica, evidencia, hipótesis confirmada/descartada/no concluyente, impacto medido, estimación de esfuerzo/riesgo, propuesta posterior, forma de verificarla.

Fixtures inventados. Métricas validadas en pruebas de estructura y consistencia. No almacenar credenciales, payloads reales, textos de notas, IP del usuario, hostnames, rutas privadas ni perfiles crudos. EXPLAIN solo sintético; revisar artefactos antes de versionar. Cada evidencia referencia su comando y método, no información de producción.
