# Especificación: Auditoría integral de rendimiento

**Carpeta**: `specs/0096-auditoria-rendimiento/`

**Creada**: 2026-12-10

**Estado**: cerrada

**Petición**: Medir primero el rendimiento de Garmin Claude de extremo a extremo, identificar qué lo limita y establecer una referencia objetiva para mejorarlo antes de añadir más funcionalidades. Preparar el cambio para completar el proceso SDD.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Línea base reproducible (Prioridad: P1)

Como propietario, quiero saber cuánto tarda el dashboard desde que lo abro hasta que puedo usarlo, y distinguir el tiempo que consume cada capa, para no optimizar a ciegas.

**Por qué esta prioridad**: sin referencia comparable no se pueden demostrar mejoras ni regresiones.

**Prueba independiente**: ejecutar dos veces la batería sobre el mismo commit, equipo y datos sintéticos, conservando resultados y configuración.

**Escenarios de aceptación**:

1. **Dado** un entorno identificado y datos sintéticos reproducibles, **cuando** se mide el arranque en frío y caliente, **entonces** se registran por separado preparación/compilación (si procede), arranque de servicios, disponibilidad de API, primera respuesta y contenido visible.
2. **Dado** un resultado guardado, **cuando** se repite la medición, **entonces** se puede comparar y explicar la variabilidad sin confundir diferencias de entorno con regresiones.

### Historia 2 - Diagnóstico de PostgreSQL y backend (Prioridad: P1)

Como propietario, quiero identificar qué consultas, cálculos, cachés y respuestas consumen tiempo y recursos.

**Por qué esta prioridad**: las lecturas históricas completas y el cálculo de las vistas son candidatos a estudiar, no cuellos de botella demostrados.

**Prueba independiente**: medir API y base sintética efímera local, con aciertos y fallos de caché y sin navegador.

**Escenarios de aceptación**:

1. **Dado** el dashboard con un histórico sintético, **cuando** se solicita cada endpoint de lectura, **entonces** se registran latencia, tamaño de respuesta, consultas, CPU, memoria y fases relevantes.
2. **Dado** un resultado cacheado, **cuando** se repite la lectura y después se modifica un dato sintético, **entonces** se mide el acierto, la invalidación y el recálculo y se verifica que no se entregan datos obsoletos.

### Historia 3 - Experiencia del frontend (Prioridad: P1)

Como usuario, quiero saber por qué determinadas operaciones tardan más que otras y cómo se comportan las diez pestañas en diferentes tamaños de pantalla.

**Por qué esta prioridad**: la spec 0094 documentó mejoras de navegación y gráficas, pero regresiones en carga con datos y filtrado; hay que volver a medir la versión conectada de 0095.

**Prueba independiente**: ejecutar el benchmark del navegador con fixtures y, por separado, con API y base sintéticas conectadas.

**Escenarios de aceptación**:

1. **Dado** el frontend compilado, **cuando** se navega por Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso, **entonces** se mide la primera presentación útil y las interacciones representativas, incluido filtrado y detalle de actividades.
2. **Dado** un escritorio, tableta y viewport de móvil, con tema claro y oscuro, **cuando** se reproduce la navegación, **entonces** se identifican diferencias de rendimiento y errores sin alterar diseño ni funcionalidad. Un viewport emulado no equivale a un móvil físico.

### Historia 4 - Crecimiento del histórico y sincronización (Prioridad: P2)

Como propietario, quiero conocer la evolución del rendimiento a medida que crece el histórico y distinguir las demoras de Garmin de las propias de mi aplicación.

**Prueba independiente**: ejecutar escenarios de diferentes volúmenes y una sincronización contra un Garmin simulado, sin cuenta ni servicios reales.

**Escenarios de aceptación**:

1. **Dado** un conjunto sintético de 100, 500, 2.500, 5.000 y 20.000 actividades con históricos, detalles y métricas coherentes, **cuando** se repiten las operaciones clave, **entonces** se obtiene una curva de crecimiento y se identifican los límites.
2. **Dado** un Garmin simulado con respuestas correctas, lentas y fallos transitorios, **cuando** se sincroniza, **entonces** se registran tiempo por fase, llamadas, reintentos, escrituras y resultado de recuperación, sin modificar la política existente ni contactar con Garmin.

### Historia 5 - Informe y prioridades (Prioridad: P2)

Como propietario, quiero un informe accionable que separe los problemas demostrados de las hipótesis y defina objetivos razonables para futuras specs.

**Prueba independiente**: revisar las evidencias y reproducir una selección de medidas con los comandos documentados.

**Escenarios de aceptación**:

1. **Dado** el conjunto de resultados, **cuando** se elabora el informe, **entonces** cada hallazgo cita evidencia, impacto, esfuerzo, riesgo y propuesta de verificación posterior.
2. **Dado** un umbral propuesto, **cuando** se revisa, **entonces** consta el escenario, equipo, volumen y estadístico aplicable y se distingue de una garantía de rendimiento.

### Casos límite

- Base sintética vacía, sin plan o con campos opcionales ausentes; base no disponible y API desconectada.
- Caché fría, caliente, invalidada y cambio de fecha; respuestas 304.
- Históricos grandes, detalles de actividad extensos y datos diarios incompletos.
- Compilación inicial frente a reapertura sin cambios; medir por separado red e instalación de dependencias si se incluyen.
- Resultados variables por carga del equipo, calentamiento o instrumentación: informar dispersión, no eliminar muestras desfavorables sin motivo documentado.
- Fallos de Garmin simulado, tiempo de espera y concurrencia; conservar las pausas de la integración.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La auditoría DEBE registrar commit, entorno, versiones, configuración, tamaño de fixtures, condiciones de ejecución, calentamiento, repeticiones y comandos de reproducción.
- **FR-002**: DEBE reutilizar y evaluar primero los benchmarks existentes (`frontend/tests/performance/`, `backend/tests/performance/`, evidencias de las specs 0093 y 0094), sin duplicar infraestructura sin justificación.
- **FR-003**: DEBE distinguir tiempos de arranque, base, backend, transferencia/serialización, presentación y acción de usuario; separar ejecución en frío y caliente.
- **FR-004**: DEBE medir PostgreSQL local efímero con datos inventados: duración y número de consultas, volumen recuperado y planes de ejecución de las consultas relevantes; no ejecutar planes que escriban contra datos reales.
- **FR-005**: DEBE medir latencia y tamaño de respuestas de los endpoints pertinentes, CPU y memoria del backend, cálculos por vista, comprobación de huella, invalidación y aciertos de caché. Las escrituras solo se prueban sobre datos sintéticos aislados.
- **FR-006**: DEBE medir las diez pestañas con frontend compilado: tiempo hasta datos visibles, navegación, interacción/filtrado, gráficas, tamaño de paquetes, memoria y métricas web relevantes (LCP, CLS e interacciones sintéticas; no presentar estas últimas como INP real de campo). Distinguir fixtures de mediciones conectadas.
- **FR-007**: DEBE incluir escenarios de 100, 500, 2.500, 5.000 y 20.000 actividades, con volúmenes complementarios documentados, semilla estable y perfil de detalle representativo. Medir escalabilidad sin exigir que el escenario extremo represente el uso ordinario.
- **FR-008**: DEBE medir sincronización simulada por fases, llamadas, escrituras, latencias, fallos y reintentos, separando tiempo externo simulado de procesamiento local.
- **FR-009**: DEBE conservar resultados agregados legibles por máquina y por personas, con p50, p95 y, solo cuando haya muestras suficientes, p99; registrar muestra, dispersión, unidades, fallos y metodología estadística. Comparar únicamente condiciones equivalentes.
- **FR-010**: DEBE documentar hipótesis y confirmarlas o descartarlas con mediciones: `garmin_data.leer_todo`, huella de datos y código en `dashboard_cache`, recomposición de vistas, duplicación de payloads, filtrado y renderizados del frontend. No asumir que son defectos demostrados.
- **FR-011**: DEBE establecer presupuestos iniciales por escenario a partir de la línea base y justificar sus márgenes. Como referencia no vinculante: API caliente 50 ms, fría 500 ms, dashboard visible 800 ms, navegación 50 ms y filtrado 100 ms; adaptar o rechazar según evidencia y hardware. No activar bloqueos de CI por tiempos absolutos inestables.
- **FR-012**: DEBE ordenar propuestas de optimización por impacto medido, esfuerzo, riesgo, dependencias y criterio de aceptación; las optimizaciones quedan para specs posteriores.
- **FR-013**: NO DEBE modificar el comportamiento de producción, cálculos, esquema, contratos, políticas de caché, privacidad, sincronización ni diseño. La instrumentación de prueba debe quedar aislada; si exige tocar producción, solicitar revisión de alcance antes de hacerlo.
- **FR-014**: DEBE registrar las comprobaciones aplicables, las no ejecutadas y su motivo. Someter los artefactos, metodología, privacidad y resultados a revisión independiente antes de cerrar, siguiendo el procedimiento vigente.

### Datos implicados

- Fixtures inventados de actividades, detalles, diario, métricas, plan, peso, notas y comidas; generador determinista y base efímera local aislada.
- Resultados agregados de benchmarks, configuración y versión del entorno; no se guardan payloads reales ni datos de identidad.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: existe una línea base versionada y reproducible, con comandos, commit, entorno, datos, número de muestras y resultados agregados. Se repite una selección de escenarios y se explica su variabilidad.
- **SC-002**: se dispone de mediciones por fase y endpoint relevante de backend/SQL, con análisis de caché fría/caliente e invalidación, tamaño y consultas, sobre PostgreSQL sintético aislado.
- **SC-003**: las diez pestañas tienen mediciones en los perfiles de pantalla definidos y ambos temas; arranque, datos visibles, navegación, filtrado, detalle y gráficas tienen resultados o motivo explícito de no aplicabilidad.
- **SC-004**: los cinco tamaños sintéticos tienen resultados comparables de operaciones representativas, incluyendo tiempo y recursos, o límites reproducibles documentados.
- **SC-005**: sincronización simulada medida en éxito y fallo, con tiempos por fase y recuentos, sin llamadas a Garmin real.
- **SC-006**: se entrega una lista priorizada de cuellos de botella sustentados por evidencias y presupuestos de rendimiento propuestos; ninguna mejora se presenta como implementada.
- **SC-007**: las pruebas existentes aplicables (`comprobar.py ci`, comprobaciones del frontend y navegador) se registran con sus resultados y exclusiones justificadas; no se alteran los contratos ni la funcionalidad.
- **SC-008**: evidencias, fixtures y registros están libres de datos personales y credenciales; revisión independiente y aprobación del propietario documentadas antes del cierre conforme al SDD.

## Supuestos

- La referencia inicial es `main` en `3d083df4e8fcdac34c8d8be8e2a4a665bd6f165d` (spec 0095); verificar de nuevo la rama y el commit al iniciar el trabajo.
- El producto sigue siendo una aplicación local de un usuario: no se añaden servicios remotos, microservicios ni infraestructura innecesaria.
- Se mide el entorno Windows habitual y, si conviene, un perfil sintético repetible en CI; no comparar directamente tiempos de equipos distintos.
- La mejora de fluidez beneficia el uso diario del plan sin alterar sus criterios de entrenamiento.
- Los números de rendimiento propuestos no son requisitos aprobados ni resultados observados. El plan decidirá herramientas, muestras, escenarios y formato de evidencia tras aprobar la spec.

## Datos sensibles *(obligatorio)*

- No leer `.env`, `.garmin_tokens`, `data/`, la base real ni servicios reales. No sincronizar Garmin ni escribir en Garmin Connect.
- Solo datos inventados y PostgreSQL efímero local; impedir que variables de entorno reales seleccionen accidentalmente la base de producción.
- No versionar perfiles, capturas, trazas o registros con información personal, credenciales, rutas identificativas o payloads reales. Usar métricas agregadas y fixtures sintéticos.
- Una futura medición sobre datos reales requeriría autorización y alcance separados, manteniendo las evidencias privadas y agregadas.

## Ampliación aprobada del alcance — 2026-12-11

El propietario aprueba expresamente las 14 specs, sus planes y las 224 tareas de contenido fijadas en [APROBACIONES.md](planificacion-futura/APROBACIONES.md), y posteriormente autoriza reunirlas como un único programa en esta misma rama y spec mediante [DECISIONES-DEFINITIVAS.md](planificacion-futura/DECISIONES-DEFINITIVAS.md). La fase inicial de auditoría mantiene sus resultados, límites y requisitos históricos FR-001–FR-014/SC-001–SC-008. **FR-012 y FR-013** y **SC-006/SC-007** limitaban la fase de diagnóstico: desde T043 se amplía expresamente la implementación a P1–P28, cambios productivos, contratos API, esquema y dependencias justificadas, con equivalencia deportiva, privacidad, compatibilidad y recuperación. Los criterios históricos se evalúan respecto al commit de la fase de auditoría, no prohíben la fase posterior. La línea base no se reescribe. T040–T042 se aplazan al cierre conjunto; no se declara auditoría aprobada ni se repiten sus pruebas locales. Aporta fluidez, fiabilidad y comprensión del progreso de media maratón sin modificar objetivos ni cálculos aprobados.

### Historias de la ampliación

### Historia 6 - Infraestructura de medición fiable (Prioridad: P1)

Como propietario, quiero infraestructura de medición fiable según los pendientes P10, P27, P28, sin perder funcionalidad ni precisión del entrenamiento. Comenzar tras T043. Prioridad: procedencia y aislamiento antes de medir; diagnóstico de detector de navegador, compilación histórica y harness. No volver a medir con el build no aislado.

**Prueba independiente**: SC-009, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 7 - Conexiones PostgreSQL y caché (Prioridad: P1)

Como propietario, quiero conexiones postgresql y caché según los pendientes P12, P13, P14, sin perder funcionalidad ni precisión del entrenamiento. Tras preparar A. Conservar transacciones, aislamiento, rollback, ciclo de vida de pool y huella. P14 requiere perfil residual de P12/P13; medir solo el diagnóstico imprescindible, no la suite.

**Prueba independiente**: SC-010, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 8 - Lectura eficiente del histórico y JSON (Prioridad: P1)

Como propietario, quiero lectura eficiente del histórico y json según los pendientes P15, P16, P19, sin perder funcionalidad ni precisión del entrenamiento. Tras B implementado. Inventariar campos/consumidores y snapshot consistente; detalle selectivo sin N+1, coordinar contrato con D.

**Prueba independiente**: SC-011, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 9 - API por pestañas y redundancia (Prioridad: P1)

Como propietario, quiero api por pestañas y redundancia según los pendientes P17, P18, sin perder funcionalidad ni precisión del entrenamiento. Tras C. Inventariar contrato y duplicidad semántica antes de eliminar campos; conservar compatibilidad, regenerar cliente y OpenAPI.

**Prueba independiente**: SC-012, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 10 - Cálculos incrementales (Prioridad: P1)

Como propietario, quiero cálculos incrementales según los pendientes P20, sin perder funcionalidad ni precisión del entrenamiento. Tras C/D. Mapa fuente→vistas e invalidación por usuario/fecha/versión; reconstrucción completa de referencia.

**Prueba independiente**: SC-013, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 11 - Arranque (Prioridad: P1)

Como propietario, quiero arranque según los pendientes P21, sin perder funcionalidad ni precisión del entrenamiento. Tras A/B/D; separar compilación, procesos y contenido visible. No cerrar procesos ajenos.

**Prueba independiente**: SC-014, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 12 - Frontend y gráficas (Prioridad: P1)

Como propietario, quiero frontend y gráficas según los pendientes P22, P23, P24, P25, P26, sin perder funcionalidad ni precisión del entrenamiento. Tras A/C/D. P22/P23/P24 según perfiles; P25/P26 solo si evidencia justifica. React solo pinta.

**Prueba independiente**: SC-015, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 13 - Sincronización fiable (Prioridad: P1)

Como propietario, quiero sincronización fiable según los pendientes P11, sin perder funcionalidad ni precisión del entrenamiento. Independiente, tras G por orden de ejecución o antes si bloquea una dependencia. Garmin simulado, sin alterar pausas.

**Prueba independiente**: SC-016, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 14 - Calidad y modularidad (Prioridad: P1)

Como propietario, quiero calidad y modularidad según los pendientes P3, sin perder funcionalidad ni precisión del entrenamiento. Tras cambios estructurales. Mantener CLI, equivalencia, arquitectura y concurrencia.

**Prueba independiente**: SC-017, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 15 - Pruebas y CI (Prioridad: P1)

Como propietario, quiero pruebas y ci según los pendientes P4, P7, sin perder funcionalidad ni precisión del entrenamiento. Tras cambios de producto; escribir pruebas y controles deterministas. No lanzar suites por bloque. Configuración de protección remota es una acción administrativa distinta: preparar diseño y verificar cuando exista permiso; no afirmar required check activo sin evidencia ni cambiar reglas remotas sin autorización específica.

**Prueba independiente**: SC-018, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 16 - Seguridad y privacidad (Prioridad: P1)

Como propietario, quiero seguridad y privacidad según los pendientes P5, sin perder funcionalidad ni precisión del entrenamiento. Invariantes de seguridad desde T043 y todos los bloques; consolidar después de cambios. Sin acceso real, sin abrir red, sin credenciales.

**Prueba independiente**: SC-019, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 17 - Backups y migraciones (Prioridad: P1)

Como propietario, quiero backups y migraciones según los pendientes P6, sin perder funcionalidad ni precisión del entrenamiento. Coordinar migraciones desde C/D/K; ensayos con base sintética, recuperación verificable, ninguna migración real ni backup de salud real.

**Prueba independiente**: SC-020, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 18 - Diseño y accesibilidad (Prioridad: P1)

Como propietario, quiero diseño y accesibilidad según los pendientes P8, sin perder funcionalidad ni precisión del entrenamiento. Tras G; conservar contenido y estilo aprobado; matriz sintética, teclado, foco y revisión manual real.

**Prueba independiente**: SC-021, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Historia 19 - Consolidación y madurez (Prioridad: P2)

Como propietario, quiero consolidación y madurez según los pendientes P1, P2, P9, sin perder funcionalidad ni precisión del entrenamiento. Tras A–M implementados. Preparar comparación global y cobertura residual; no duplicar código de hijos, no cerrar padres antes de verificar todos sus alcances.

**Prueba independiente**: SC-022, en la batería final global (diagnóstico y guardas previas imprescindibles no se aplazan).

### Requisitos adicionales

- **FR-015** (A, P10, P27, P28): DEBE implementar y verificar el alcance aprobado de Infraestructura de medición fiable; P10: benchmark reparado, pruebas y guía. P27: metadatos verificables, tests, guía y evidencias nuevas identificables. P28: compilación aislada, tests y guía.
- **FR-016** (B, P12, P13, P14): DEBE implementar y verificar el alcance aprobado de Conexiones PostgreSQL y caché; P12: gestor y configuración acotados, tests, métricas y docs. P13: implementación y pruebas, métrica de escaneo y aviso. P14: estudio residual, decisión aprobada y código/tests solo si justificado.
- **FR-017** (C, P15, P16, P19): DEBE implementar y verificar el alcance aprobado de Lectura eficiente del histórico y JSON; P15: repositorio/servicios optimizados, mapa de campos y golden tests. P16: acceso selectivo, cliente y tests de contrato si corresponde. P19: cambios selectivos, pruebas y perfil comparativo.
- **FR-018** (D, P17, P18): DEBE implementar y verificar el alcance aprobado de API por pestañas y redundancia; P17: contratos aprobados, schemas, cliente, matriz de payloads. P18: informe cuantitativo y cambio condicional.
- **FR-019** (E, P20): DEBE implementar y verificar el alcance aprobado de Cálculos incrementales; P20: mapa, código, tests de equivalencia.
- **FR-020** (F, P21): DEBE implementar y verificar el alcance aprobado de Arranque; P21: mejoras lanzador/montaje, pruebas y evidencia por fase.
- **FR-021** (G, P22, P23, P24, P25, P26): DEBE implementar y verificar el alcance aprobado de Frontend y gráficas; P22: optimización de Forma y tests. P23: cambios focalizados y evidencia de causa. P24: cambios y pruebas de equivalencia. P25: estudio y cambio condicional con tests. P26: chunks y guía, pruebas.
- **FR-022** (H, P11): DEBE implementar y verificar el alcance aprobado de Sincronización fiable; P11: corrección trazable y pruebas, contrato/docs si cambia con aprobación.
- **FR-023** (I, P3): DEBE implementar y verificar el alcance aprobado de Calidad y modularidad; P3: módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta.
- **FR-024** (J, P4, P7): DEBE implementar y verificar el alcance aprobado de Pruebas y CI; P4: informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas. P7: workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
- **FR-025** (K, P5): DEBE implementar y verificar el alcance aprobado de Seguridad y privacidad; P5: amenazas, matriz de riesgos, remediaciones y excepciones justificadas.
- **FR-026** (L, P6): DEBE implementar y verificar el alcance aprobado de Backups y migraciones; P6: procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
- **FR-027** (M, P8): DEBE implementar y verificar el alcance aprobado de Diseño y accesibilidad; P8: inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña.
- **FR-028** (N, P1, P2, P9): DEBE implementar y verificar el alcance aprobado de Consolidación y madurez; P1: mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec. P2: matriz UI, mapa de datos, resultados de cada hijo. P9: documentación coherente, informe comparativo y registro de pendientes restantes.
- **FR-029**: DEBE aplicar el procedimiento temporal aprobado: misma rama, implementación autónoma compatible, una batería global de aceptación, guardas/diagnóstico imprescindible y auditoría independiente real; dependencias nuevas justificadas y seguras, API/esquema compatibles y recuperables, registro de decisiones, backlog para defectos nuevos. No datos reales, no publicación/merge sin permiso específico. Las metas incumplidas se registran y se continúa, sin falsear criterios obligatorios.

### Criterios adicionales

- **SC-009** (A): P10: ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe. P27: reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002. P28: hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-010** (B): P12: API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos. P13: reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido. P14: huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-011** (C): P15: leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente. P16: equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones. P19: reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-012** (D): P17: 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad. P18: reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-013** (E): P20: referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-014** (F): P21: reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-015** (G): P22: carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas. P23: reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar. P24: filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación. P25: mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable. P26: reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-016** (H): P11: una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-017** (I): P3: pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-018** (J): P4: suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos. P7: PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-019** (K): P5: pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-020** (L): P6: backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-021** (M): P8: matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-022** (N): P1: equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado. P2: navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada. P9: comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta. Los objetivos numéricos son metas, no condición de bloquear avance; conservar invariantes y comprobar resultados reales.
- **SC-023**: todas las unidades tienen evidencia, verificación global completa con comprobaciones obligatorias en OK, documentación regenerada, transferencia y auditoría independiente de riesgo crítico válidas; registrar objetivos no alcanzados y límites, riesgos residuales y estado real de pendientes. No cerrar si queda obligación incumplida. La decisión del propietario aprueba cierre cuando se valide y no autoriza merge.

### Datos y exclusiones

Conservar PostgreSQL local y usuario_actual(), React solo pinta, sin servicios externos de datos, sin cambios de plan deportivo ni Garmin real. Diseños candidatos de API/migraciones se pueden adaptar dentro de alcance aprobado preservando compatibilidad y recuperación; probar solo en instancia sintética. Cambios nuevos fuera de alcance van a P29+; no ampliar objetivos ni iniciar acciones administrativas remotas sin permiso específico. No reducir seguridad o trazabilidad para ganar latencia.

## Pendientes fuera de alcance

La tabla siguiente es el registro canónico de seguimiento. P1–P28, originalmente fuera de alcance de la auditoría, quedan incorporados al programa ampliado aprobado el 2026-12-11; P29–P34 se añadieron el 2026-12-12; P35+ serán nuevos pendientes fuera de alcance. Se conserva esta cabecera para el validador. No se crea backlog.md paralelo. La ejecución de la auditoría se sigue en [tasks.md](tasks.md), marcando cada tarea con `[X]` solo tras verificarla.

La ampliación actual resuelve los pendientes en esta misma spec 0096 y usa IDs de tasks.md activo. Para cambios futuros fuera de la ampliación, cada spec posterior que resuelva un pendiente deberá citar su referencia de origen (por ejemplo, `0096/P12`) en las tareas correspondientes y actualizar esta tabla conforme a las reglas SDD: `pendiente` → `en curso (spec NNNN, Tnnn)` al comenzar → `hecho (spec NNNN, Tnnn)` al verificar la resolución completa. Si se divide una mejora, registrar las subtareas o pendientes derivados y no cerrar el pendiente original hasta verificar todo su alcance. Si se descarta, registrar el motivo y la decisión del propietario. Añadir nuevos pendientes detectados durante la auditoría con identificador único, evidencia de origen, prioridad y estado; revisar su prioridad tras medir. No reservar números de futuras specs. No dar por implementadas mejoras sin verificación final de la ampliación. Las propuestas condicionales descartadas quedan documentadas como tales; no fingir estado hecho.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Optimizar backend, SQL, caché y cálculos según hallazgos | Hoja de ruta propuesta | alta | parcial: hecho lo de P12–P19 y P21; el arranque en frío y la memoria con 20 000 no mejoran (ver límites) |
| P2 | Optimizar frontend, carga y renderizados según hallazgos | Hoja de ruta; 0094 | alta | parcial: hecho P22 y P23; perfiles CPU ×1/×4 y revisión humana sin completar (P43) |
| P3 | Consolidar calidad de código, tipado y modularidad | Auditoría técnica previa | alta | parcial: validación a dominio puro y arquitectura reforzada; el resto en P39 y P44 |
| P4 | Medir cobertura y eficacia de pruebas, propiedades y mutación | Auditoría técnica previa | alta | parcial: cobertura y propiedades; mutación en P39 |
| P5 | Reforzar seguridad, dependencias, mínimos privilegios y privacidad | Auditoría técnica previa | alta | parcial: límite de cuerpo y aislamiento; el resto en P38, P39 y P42 |
| P6 | Backups, restauración, migraciones y resiliencia | Auditoría técnica previa | alta | parcial: copia verificada y runbook; migraciones y RPO/RTO en P41 |
| P7 | CI obligatoria y controles estables de regresiones de rendimiento | 0085/P1; auditoría previa | alta | parcial: guardas de CI; check requerido en P40 |
| P8 | Regresiones visuales, accesibilidad y diseño individual de pestañas | 0094; auditoría previa | media | parcial: axe y gráficas e2e; snapshots y lector de pantalla en P43 |
| P9 | Simplificar documentación y gobernanza; auditoría final de madurez | Hoja de ruta propuesta | media | hecho (spec 0096, T179–T182: revisada la duplicación, sin retirar nada) |
| P10 | Arreglar `frontend/tests/lib/servidor_fixtures.py`: llama a `comprobar._buscar_navegador`, que ya no existe, y por eso no arranca `frontend/tests/performance/benchmark.cjs` | 0096/T019 (reproducido al ejecutarlo) | media | hecho (spec 0096, bloque A) |
| P11 | La sincronización termina como correcta aunque falle la lista de actividades de Garmin (solo queda en el registro) | 0096/T028 (`test_sincronizacion.py`) | media | hecho (spec 0096, bloque H) |

| P12 | O01 — Reutilizar conexiones PostgreSQL (pool acotado o alternativa equivalente); conservar aislamiento y transacciones | P1; informe-final.md, perfil.abrir_conexion (80–100 ms) | alta | hecho (spec 0096, bloque B) |
| P13 | O02 — Evitar escanear ficheros de código por petición; preservar aviso de reinicio e invalidación | P1; perfil.escaneo_de_codigo (35–45 ms) | alta | hecho (spec 0096, bloque B) |
| P14 | O03 — Medir y, solo si queda justificado tras P12/P13, optimizar comprobación de cambios sin perder invalidaciones | P1; sql.json (~6 ms de huella); beneficio residual por confirmar | media | hecho (spec 0096, bloque B: medido, sin cambio necesario) |
| P15 | O04 — Evitar lectura/materialización de todo el histórico innecesario al reconstruir | P1; perfil.leer_todo (680 ms, 78 MB en perfil diagnóstico) | alta | hecho (spec 0096, bloque C) |
| P16 | O05 — Recuperar detalles completos de actividad bajo demanda, sin perder datos necesarios para cálculos | P1/P2; escala.json, volumen y detalle de actividades | alta | hecho (spec 0096, bloque C) |
| P17 | O06 — Enviar datos necesarios por pestaña, compartir datos comunes y mantener coherencia de versiones | P1/P2; frontend-conectado.json, escala.json (7,4 MB con 500; 59 MB con 5000) | alta | hecho (spec 0096, bloque D) |
| P18 | O07 — Verificar duplicidad semántica entre dashboard y vistas y eliminar solo redundancia confirmada | P1/P2; FR-010, hipótesis no concluyente en informe-final.md | media | hecho (spec 0096, bloque D: solape 1,8 %, ningún campo retirado) |
| P19 | O08 — Reducir conversiones y serialización JSON innecesarias sin modificar resultados | P1; perfiles.json, leer_todo y serializar_dashboard | alta | hecho (spec 0096, bloque E) |
| P20 | O09 — Recalcular únicamente vistas afectadas si se demuestra equivalencia e invalidación correcta | P1; perfil.componer_vistas (726 ms con 500) | alta | descartado por decisión del propietario (2026-12-12) |
| P21 | O10 — Reducir tiempo de arranque y montaje, conservar build válido y distinguir compilación de reapertura | P1/P2; arranque.json (10,2 s compilando; 3,4–3,9 s sin compilar) | alta | hecho (spec 0096, bloque F; arranque en frío 10,2 → 7,2 s con 500 actividades) |
| P22 | O11 — Optimizar gráficas y elementos de Forma, sin perder detalle, accesibilidad ni precisión | P2; frontend-conectado.json (2,8 s carga, 1,2 s navegación móvil emulado) | alta | hecho (spec 0096, bloque G; sin perfil de CPU) |
| P23 | O12 — Reducir renderizados React innecesarios, guiándose por perfiles antes/después | P2; informe-final.md, Forma y detalle; causas específicas por confirmar | alta | hecho (spec 0096, bloque G; sin perfil de CPU) |
| P24 | O13 — Mejorar filtrado y apertura de detalle de actividades en móvil emulado | P2; frontend-conectado.json (323 ms filtro, 787 ms detalle) | alta | hecho (spec 0096, bloque G: no necesario, con medidas) |
| P25 | O14 — Evaluar virtualización de listas extensas si medición demuestra ventaja; conservar foco y accesibilidad | P2/P8; escala.json, hipótesis de coste de listados por confirmar | media | hecho (spec 0096, bloque G: no necesario, con medidas) |
| P26 | O15 — Evaluar carga diferida de componentes y gráficas pesadas; controlar navegación inicial y bundle | P2; frontend-conectado.json (bundle 1,11 MB bruto / 358 kB comprimido); beneficio por confirmar | media | hecho (spec 0096, bloque G: no necesario, con medidas) |
| P27 | Registrar SHA completo, estado de trabajo y huella del medidor/fixtures; generar futuras evidencias sobre versión identificable y repetir comparaciones clave | P7/P4; audit.md A-002, observación aceptada para 0096; mejora futura | alta | hecho (spec 0096, bloque A) |
| P28 | Aislar compilación en frío y sus artefactos, sin modificar ni dejar incompleto el build local preexistente | P7/P4; audit.md A-001, observación aceptada para 0096; mejora futura | alta | hecho (spec 0096, bloque A) |
| P29 | Recalibrar la guarda de memoria de la capa escala: estima 400 000 bytes por actividad y lo medido con 5000 es unos 30 000 (pico ≈170 MB); hoy impide medir 20 000 actividades. Medir 2500 y 5000 y extrapolar con datos | Verificación global 2026-12-12 (escala: «no ejecutado»); mejora de medición | alta | hecho (spec 0096, T193) |
| P30 | Medir el caso más grande (20 000 actividades) con la opción `--escala-tamano 20000` ya añadida, y registrar su memoria, recálculo en frío y tamaño de `/vistas` | Petición del propietario 2026-12-12; depende de P29 | alta | medido (2026-12-12, evidencias/verificacion-global/escala-20000.json); queda pendiente reducirlo (P31, P33) |
| P31 | Convertir a formato JS una sola vez al calcular y guardar ya ese resultado en la caché, sin copias JSON por recálculo (`_como_json_de_js` ≈0,6 s con 5000). Requiere prueba de equivalencia con la salida actual | Perfil con 5000 actividades 2026-12-12; relacionado con P19 | alta | hecho (spec 0096, T196: una copia JSON menos; la de entrada se mantiene) |
| P32 | Abaratar `_actividad` y `_detalle` de `proyeccion_vistas` (≈0,4 s con 5000) sin cambiar la salida | Perfil con 5000 actividades 2026-12-12 | media | hecho (spec 0096, T197: evaluado, sin cambio) |
| P33 | Reducir el tamaño de `/vistas` (≈13,7 MB con 5000; ≈55 MB estimados con 20 000, sin medir): enviar por pestaña. Cambia el contrato y necesita aprobación | Perfil 2026-12-12; relacionado con P17 | alta | hecho (spec 0096, T198) |
| P34 | Diagnosticar por qué `arranque.frio` y `arranque.reapertura` salen con 0 muestras válidas en la verificación global (¿aislamiento P28, Node o junction?), repetir y medir P21 con cifras | Verificación global 2026-12-12 (T187) | alta | hecho (spec 0096, T199) |
| P35 | Lectura incremental de actividades: `leer_todo` decodifica el JSON de todas las actividades en cada recálculo (2,6 s de 3,3 s con 5000; ≈12 s estimados con 20 000). Guardar en memoria lo ya decodificado y leer solo filas nuevas o con `actualizado` distinto | Perfil `leer_todo` con 5000 actividades 2026-12-12; el propietario pide preparar hasta 20 000 | alta | hecho (spec 0096, T195, T200); el arranque en frío con 20 000 sigue en 22 s |
| P36 | Traer de la base solo lo que el cálculo lee del resumen y de las series de cada actividad: los fixtures de la medición tienen resúmenes de 0,5 KB y series pequeñas, pero los datos reales del propietario tienen unos 9 KB de resumen y 47 KB de series por actividad, y solo se leen 22 claves y 6 columnas | Consulta de tamaños en la base local (solo agregados), perfil de `leer_todo` 2026-12-12; arranque en frío y memoria con 20 000 | alta | hecho (spec 0096, T201; la parte de recortar las series al leer se sustituyó por P37, T202) |
| P37 | Guardar el detalle compacto (claves usadas y 6 columnas de las series) de cada actividad en una columna nueva, `detalle_compacto`, que mantiene un disparador y rellena `schema.sql` sin tocar `actualizado`; la lectura la usa y, sin ella, lee como antes. Aprobado por el propietario el 2026-12-12 | Medición de T201 con series del tamaño real | alta | hecho (spec 0096, T202) |
| P38 | Arreglar la RLS: políticas y `FORCE ROW LEVEL SECURITY`, con cambio de roles y migración | Decisión A2 (2026-12-12): backlog; uso local con un usuario y filtrado por `user_id` | media | pendiente (spec propia) |
| P39 | Lint y tipado Python graduales (`ruff`, `mypy`), `pip-audit` del lock y pruebas de mutación (`mutmut`) | Decisión A3: solo se admiten `coverage` y `hypothesis` | baja | pendiente (spec propia) |
| P40 | Check requerido «CI / calidad obligatoria» en el ruleset de main y job de rendimiento opcional | Decisión A4: lo activa el propietario en GitHub | media | pendiente (acción del propietario) |
| P41 | Tabla `garmin.migraciones`, comprobación previa de esquema y RPO/RTO | Decisión A5: backlog | media | pendiente (spec propia) |
| P42 | `Content-Security-Policy` y `X-Frame-Options` en la API y en `serve.py` | Decisión A7: backlog | baja | pendiente (spec propia) |
| P43 | Revisión con lector de pantalla y snapshots visuales con tolerancia | Decisión A8: backlog del propietario; axe ya pasa en las diez pestañas | baja | pendiente (propietario) |
| P44 | Partir `comprobar.py` por responsabilidades, inventario completo de módulos y límites de longitud en los modelos de Pydantic | Bloques I y K; backlog por decisión (2026-12-12) | baja | pendiente (spec propia) |

### Hoja de ruta de rendimiento — propuestas de futuras specs (no aprobadas para implementar)

**Paquetes SDD candidatos:** [14 bloques preparados con spec, plan, tareas y análisis](planificacion-futura/README.md). Son borradores para materializar y aprobar por cambio; no reservan números ni alteran estados del backlog.

**Plan maestro de ejecución:** [112 unidades de trabajo y 14 bloques](plan-ejecucion-backlog.md). El detalle de tareas, entregables, dependencias, pruebas finales por bloque y transferencia a Codex está en ese documento. La tabla P1–P28 es la fuente única de estados. El propietario ordena avanzar con la planificación sin repetir la CI de 0096; ver decisión en handoff.md. No se cambia el veredicto ni se declaran pruebas no ejecutadas como superadas.

Los P12–P26 desglosan O01–O15; P27 y P28 incorporan mejoras de la infraestructura de medición. Los P1/P2/P4/P7/P8 mantienen su función de objetivos generales: no se duplican estados ni se cierran hasta completar sus pendientes aplicables y el alcance restante. Las referencias Pn de la tabla son el único registro de estado; las agrupaciones siguientes son propuestas de planificación, no nuevas tareas de 0096 ni números de specs reservados. P3–P11 siguen vigentes.

Origen cuantitativo: [informe-final.md](informe-final.md), [índice de evidencias](evidencias/indice.md), [metodología](evidencias/metodologia.md) y [audit.md](audit.md), rama de auditoría en `415b1a9e22179dc17a028e832946a08f37774bf0`. Datos inventados, Windows, 500 actividades por defecto. Los tiempos son p50 salvo p95 explícito. Móvil = viewport emulado con CPU ×4, no dispositivo físico. La carga del equipo varió y la procedencia exacta de algunos medidores tiene la limitación A-002. El escenario de 20.000 actividades no fue ejecutado por la guarda de memoria; no utilizar proyecciones como mediciones. Las metas son hipótesis iniciales, no garantías ni criterios aprobados.

**Propuesta 1 — Conexiones y comprobación de caché (P12, P13, P14; origen P1).** Prioridad máxima. Esfuerzo bajo–medio; riesgo medio (conexiones, transacciones, concurrencia, aislamiento). Primero P12 y P13, por separado o con mediciones intermedias; P14 solo después de comprobar el coste residual. Evitar desactivar TLS, defensas o invalidaciones para ganar tiempo. Base: API dashboard caliente p50 172 ms, p95 228 ms; 304 138 ms p50; conexión 80–100 ms y escaneo 35–45 ms en perfiles separados, no sumar como ganancia garantizada. Meta tentativa p95 ≤60 ms en escenario equivalente; verificar frío/caliente, 304, invalidación, cambio de fecha, aislamiento entre usuarios sintéticos, rollback, cierre del pool y carga concurrente. Medir recuento de conexiones/consultas y p50/p95. No asumir que cambiar la huella de datos compensa si solo quedan ~6 ms de consulta.

**Propuesta 2 — Lectura eficiente del histórico (P15, P16, P19; origen P1/P2).** Prioridad muy alta; esfuerzo medio–alto, riesgo alto para cálculos. Separar datos necesarios para resúmenes y cálculos de detalles completos; evitar conversiones JSON redundantes, cargar detalle bajo demanda y mantener contratos/equivalencia hasta que una spec apruebe los cambios necesarios. Base reconstrucción 1,0–1,4 s, leer_todo 680 ms; meta p50 ≤600 ms en el perfil normal de 500 actividades (aspiración global ≤500 ms una vez completadas las optimizaciones). Verificar pruebas golden, resultados y plan sin cambios, exactitud de detalle, memoria, CPU, tiempos y bytes con los cinco tamaños o límites reproducibles. No truncar datos usados por cálculos.

**Propuesta 3 — API y carga de datos por pestañas (P17, P18; depende de P15/P16 y estudio de contratos).** Prioridad muy alta; esfuerzo/riesgo altos. Inventariar campos usados por las diez pestañas, identificar duplicidad real y reutilizar datos comunes; diseñar respuestas selectivas y detalles bajo demanda, evitando múltiples peticiones costosas y datos obsoletos. Base 7,4 MB con 500, 30 MB con 2500 y 59 MB con 5000; meta inicial ≤1 MB de descarga para carga inicial ordinaria con 500, sin incluir detalle solicitado explícitamente y con escenario/compresión definidos. Verificar bytes transferidos, solicitudes, coherencia, filtros y navegación en todas las pestañas, OpenAPI y contratos; comparación campo a campo antes de eliminar duplicidad. No afirmar que las respuestas actuales duplican campos sin prueba.

**Propuesta 4 — Cálculos incrementales (P20; depende de P15/P17 y mapa de dependencias).** Prioridad alta; esfuerzo/riesgo altos. Medir qué vistas se invalidan por cambios de notas, comidas, peso, plan, actividades y fecha; reutilizar resultados solo cuando dependencias y versiones lo permitan. Base composición de vistas 726 ms con 500; meta tentativa p50 ≤250 ms para composición equivalente, diferenciando reconstrucción completa de actualización parcial. Comparar resultado incremental con reconstrucción íntegra, concurrencia, invalidación, casos vacíos y cambio de fecha; nunca sacrificar precisión deportiva por velocidad.

**Propuesta 5 — Arranque ultrarrápido (P21; después de mejoras de coste fijo, con P28 antes de comparar arranque frío).** Prioridad alta; esfuerzo medio, riesgo bajo–medio. Aprovechar build válido, evitar montajes innecesarios, medir readiness de servicios y contenido útil sin confundirlo con DCL; separar instalación, compilación y reapertura. Base reapertura 3,4–3,9 s y compilación 6,6–6,9 s dentro del arranque total 10,2 s. Meta p50 de reapertura ≤1,5 s; contenido útil tras arranque ≤1,2 s como primer objetivo. Verificar reinicio tras cambio de código, recuperación ante compilación fallida y que no se reutiliza un build obsoleto.

**Propuesta 6 — Frontend fluido (P22–P26; origen P2/P8).** Prioridad muy alta; esfuerzo medio, riesgo bajo–medio. Perfilar Forma, ECharts y React, evitar elementos/renderizados redundantes, mejorar filtrado/detalle y evaluar virtualización y carga diferida solo si la evidencia lo justifica. Se puede adelantar P22/P24 con independencia de cambios de contrato, coordinando mediciones con P17. Base Forma móvil emulado carga 2,8 s y cambio 1,2 s; filtro 323 ms, detalle 787 ms; escritorio filtro 46 ms, cambio Forma 194 ms. Metas p50 iniciales: carga Forma ≤800 ms en móvil emulado, filtro ≤150 ms (aspiración posterior ≤100 ms), navegación Forma escritorio ≤100 ms, detalle móvil ≤300 ms como propuesta nueva a validar. Medir los mismos perfiles, 10 pestañas, tres viewports, dos temas y modos fixture/conectado; preservar accesibilidad, contenido, consola, foco y navegación por teclado. No confundir interacción sintética con INP de campo.

**Propuesta 7 — Prevención de regresiones (P7, P10, P27, P28; origen P4/P7).** Transversal; prioridad alta, esfuerzo medio, riesgo bajo–medio. Reparar benchmark histórico, identificar versión exacta del medidor y aislar build; automatizar comparaciones de bytes, recuento de consultas/conexiones y otros indicadores deterministas. Preparar P27/P28 antes de nuevas comparaciones que dependan de ellos, y aplicar controles en cada spec; no activar bloqueos de CI por tiempos absolutos inestables. La aceptación de A-001/A-002 en la auditoría anterior no significa que se hayan corregido. No se altera ni se desbloquea el veredicto de la 0096 mediante esta hoja de ruta. Comprobar reproducción en una segunda sesión equivalente y registrar límites.

**Orden recomendado:** resolver el cierre formal de 0096 según SDD; preparar trazabilidad de mediciones (P27 y guardas relevantes de P28), ejecutar propuesta 1; después propuestas 2/3 y, donde sean independientes, mejoras de Forma y detalle de la 6; propuesta 4 cuando se conozcan dependencias; propuesta 5 con las mejoras anteriores disponibles. Propuesta 7 acompaña todo el proceso. P11 (falso éxito de sincronización) es un defecto funcional independiente, no una optimización; conservarlo y evaluarlo pronto por riesgo de datos incompletos. No reducir pausas de Garmin basándose en latencias simuladas.

**Objetivos globales orientativos:** además de los objetivos anteriores, reducir memoria máxima de la API con 500 actividades (base 206 MB) y evitar crecimiento proporcional al historial para las operaciones que no lo necesitan (base 1,17 GB con 5000). Medir antes de fijar presupuesto de memoria y antes de exigir el caso 20.000. Cada futura spec definirá escenario, hardware, commit, n, estadístico, unidad, margen, criterio de equivalencia y regresión; reutilizar la metodología de 0096, mejorar la procedencia, informar diferencias de entorno y repetir resultados clave. No usar la variabilidad observada como permiso para ocultar regresiones. No cerrar un Pn por estimación de beneficio: solo por verificación real y registro de spec/tarea conforme a las reglas SDD.


## Registro de cambios de la spec

- 2026-12-10 — Borrador propuesto para revisión; pendiente de ejecutar la fase `speckit-specify` conforme a los hooks del proyecto. Sin aprobación de spec ni plan, sin implementación ni verificaciones ejecutadas.

- 2026-12-10 — El propietario aprueba expresamente la especificación. Pendiente de incorporar este documento a la rama del cambio respetando la política de Git y de elaborar y aprobar el plan SDD. No se autoriza todavía la implementación ni se da por ejecutada ninguna verificación.

- 2026-12-10 — El propietario autoriza expresamente, para este documento, el commit y la subida a la rama del cambio mediante la API de GitHub sin ejecutar los hooks locales. Excepción limitada a esta publicación de la spec aprobada; no autoriza el plan, la implementación, la PR ni el merge. La comprobación de hooks y el flujo local de Spec Kit quedan pendientes antes de continuar.

- 2026-12-10 — A petición del propietario se explicita el seguimiento de la hoja de ruta en esta tabla y de la ejecución en tasks.md, sin duplicar backlog ni modificar requisitos o criterios aprobados. Plan pendiente de aprobación; ninguna tarea ejecutada.

- 2026-12-10 — El propietario aprueba expresamente el plan de implementación de la spec 0096, junto con su planificación publicada. Se registra la aprobación en plan.md. La spec sigue aprobada, no en curso: quedan por verificar localmente los hooks, el flujo de Spec Kit y la recepción antes de comenzar la implementación por Claude Code. Ninguna tarea se da por ejecutada; no se autoriza integración en main.

- 2026-12-10 — El propietario encarga la implementación a Claude Code en el chat y autoriza corregir `core.hooksPath` en la copia de trabajo. T001 verificada (evidencias/verificacion.md); la spec pasa a en curso.

- 2026-12-10 — Claude Code termina T001–T039 y prepara el handoff para la auditoría independiente (T040). Constancia, sin cambiar nada: el propietario aprueba el plan en la entrada anterior de este mismo día. La spec sigue en curso: faltan la auditoría, la aprobación final del propietario (T041) y el resumen de entrega (T042).

- 2026-12-11 — A petición del propietario se publica el desglose de optimizaciones O01–O15 (P12–P26), dos mejoras futuras de medición (P27–P28) y siete propuestas de implementación. Se conserva el estado de P1–P11, la spec y el plan aprobados, el alcance de 0096 y el veredicto de auditoría existente. Publicación documental mediante API de GitHub sin ejecutar hooks locales; no se han realizado optimizaciones ni pruebas adicionales. El nuevo commit documental deberá tenerse en cuenta en la validación final de auditoría y cierre.

- 2026-12-11 — El propietario solicita expresamente publicar el plan maestro de ejecución del backlog y avanzar sin repetir la comprobación de CI aceptada de 0096. Se publica plan-ejecucion-backlog.md con 112 unidades de trabajo y 14 bloques; se enlaza desde la spec y el handoff. Se mantiene la decisión sobre A-001/A-002, la evidencia 18/19 y docs OK por separado. La planificación futura puede continuar; cierre e integración sujetos al resultado real de la validación y al procedimiento vigente. Publicación documental mediante API de GitHub, sin hooks locales ni nuevas pruebas.

- 2026-12-11 — A petición del propietario se publica el desglose candidato SDD de los 14 bloques: 56 artefactos (spec, plan, tareas y análisis por bloque) y un índice; 112 unidades de origen y 224 tareas propuestas incluyendo preparación, verificación y entrega. No cambia el alcance aprobado de 0096 ni el estado de P1–P28. No se repite CI histórica. Publicación por API sin hooks locales; materializar y aprobar cada cambio mediante SDD antes de implementar.

- 2026-12-11 — Se completa preparación documental de los 14 bloques con investigación, modelo, quickstart y checklist, contratos C/D/H, guía de arranque y recepción técnica A. Se incorpora CI remota verde de PR #75 (run 48745163378, head d022074), sin repetir CI local ni alterar histórico. Ver planificacion-futura/ARRANQUE.md y evidencias/ci-remota.md. Los 28 estados siguen pendientes; la auditoría histórica debe reevaluarse en SHA vigente y futuras specs requieren aprobación real. Publicación por API, sin hooks locales.

- 2026-12-11 — El propietario aprueba expresamente el cierre de 0096 cuando se valide, las especificaciones de los 14 bloques y sus planes y 224 tareas de la versión 594989269c2f6528f17f8dcaf3abcae6041aa624. Autoriza autonomía de implementación respetando dependencias; prefiere auditoría global si las reglas lo permiten, sin dispensar las obligatorias; exige autorización por cada publicación futura y cada merge. NO autoriza integrar 0096. Registro íntegro y manifest de artefactos en [planificacion-futura/APROBACIONES.md](planificacion-futura/APROBACIONES.md). Mantener T040–T042 pendientes hasta verificación real, P1–P28 pendientes, no repetir CI local histórica. Publicación documental solicitada por el propietario mediante API sin hooks locales.

- 2026-12-11 — El propietario aprueba expresamente la spec ampliada 0096, el plan ampliado y la reorganización de sus tareas según las diez decisiones de [DECISIONES-DEFINITIVAS.md](planificacion-futura/DECISIONES-DEFINITIVAS.md). Se mantienen las aprobaciones de las 14 specs y planes/224 tareas del manifest APROBACIONES.md. Una sola rama, pruebas globales al final, autonomía técnica compatible y auditoría independiente final salvo obligatorias intermedias. Se aprueba la adaptación temporal de constitución 6.0.0 y reglas SDD; no se integra en main ni se autoriza publicar implementación sin permiso específico. Las 39 tareas históricas se conservan; T040–T042 se aplazan al cierre conjunto y T043 es la siguiente tarea. Los 28 pendientes no se marcan hechos. Publicación documental solicitada mediante API, sin hooks locales ni nuevas pruebas.

- 2026-12-12 — El propietario (534 actividades hoy) pide preparar el producto hasta 20 000 actividades: P31–P34 entran en la spec y se añade P35 (lectura incremental), con el bloque P de tareas T194–T200. Del mismo día, anterior: el propietario aprueba que P29 entre en esta spec: se añade el bloque O con T192 y T193 en tasks.md (P30–P34 siguen sin tareas, a la espera de su aprobación). Además, a petición del propietario se actualizan las specs con lo ocurrido en la verificación global: se registran P29–P34 (guarda de memoria, caso de 20 000 actividades, conversión única a formato JS, `_actividad`/`_detalle`, tamaño de `/vistas`, arranque con 0 muestras) y el bloque A de decisiones del propietario en tasks.md. Primera optimización de P1 hecha y verificada (agenda: índice de km por día en lugar de recorrer todas las actividades por cada día de cada semana; `proyectar` con 5000 actividades de 1485 a 972 ms; misma salida, prueba de equivalencia nueva). No cambian los requisitos aprobados ni el estado de P1–P28; la spec sigue en curso.

- 2026-12-12 — Auditoría independiente de Codex `APROBADA CON OBSERVACIONES` (commit 435cabe) y renovada sobre 5a358e1; el propietario decide A1–A8 (P20 descartado, `coverage` y `hypothesis` admitidos, el resto a P38–P44). Claude Code prepara el cierre de T041: documentación y estado del producto al día, SC-008 y SC-023 se mantienen «Cumple en parte» y la spec sigue **en curso** hasta que Codex renueve la vigencia de `audit.md` sobre este commit; después se marcan T041 y T042 y la spec pasa a `cerrada`.

- 2026-12-12 — Spec **cerrada** por orden del propietario (cierre ya autorizado el 2026-12-11, condicionado a validación), tras la auditoría de Codex `APROBADA CON OBSERVACIONES` renovada sobre `dbb2ef3` (commit `18e5a4b`). T041 y T042 marcadas. Constancia de lo que no se cumple al pie de la letra: SC-023 pide auditoría de riesgo crítico y la hecha se clasificó como riesgo funcional (nivel independiente); la vigencia de `audit.md` sobre el commit de cierre queda por renovar; en la copia oficial `comprobar.py auditoria` y `transferencia` tropiezan con cuatro directorios ajenos sin seguimiento. Sin push, merge ni etiqueta.

- 2026-12-12 — El propietario manda marcar SC-023 como cumplido: se acepta que la auditoría independiente se clasificara de riesgo funcional en lugar de crítico.
