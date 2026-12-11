# Especificación: Auditoría integral de rendimiento

**Carpeta**: `specs/0096-auditoria-rendimiento/`

**Creada**: 2026-12-10

**Estado**: en curso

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

## Pendientes fuera de alcance

La tabla siguiente es el registro de seguimiento de la hoja de ruta hacia el 10/10; no se crea un backlog.md paralelo. La ejecución de la auditoría se sigue en [tasks.md](tasks.md), marcando cada tarea con `[X]` solo tras verificarla.

Cada spec posterior que resuelva un pendiente deberá citar su referencia de origen (por ejemplo, `0096/P12`) en las tareas correspondientes y actualizar esta tabla conforme a las reglas SDD: `pendiente` → `en curso (spec NNNN, Tnnn)` al comenzar → `hecho (spec NNNN, Tnnn)` al verificar la resolución completa. Si se divide una mejora, registrar las subtareas o pendientes derivados y no cerrar el pendiente original hasta verificar todo su alcance. Si se descarta, registrar el motivo y la decisión del propietario. Añadir nuevos pendientes detectados durante la auditoría con identificador único, evidencia de origen, prioridad y estado; revisar su prioridad tras medir. No reservar números de futuras specs ni dar por implementadas las mejoras al cerrar la auditoría 0096.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Optimizar backend, SQL, caché y cálculos según hallazgos | Hoja de ruta propuesta | alta | pendiente |
| P2 | Optimizar frontend, carga y renderizados según hallazgos | Hoja de ruta; 0094 | alta | pendiente |
| P3 | Consolidar calidad de código, tipado y modularidad | Auditoría técnica previa | alta | pendiente |
| P4 | Medir cobertura y eficacia de pruebas, propiedades y mutación | Auditoría técnica previa | alta | pendiente |
| P5 | Reforzar seguridad, dependencias, mínimos privilegios y privacidad | Auditoría técnica previa | alta | pendiente |
| P6 | Backups, restauración, migraciones y resiliencia | Auditoría técnica previa | alta | pendiente |
| P7 | CI obligatoria y controles estables de regresiones de rendimiento | 0085/P1; auditoría previa | alta | pendiente |
| P8 | Regresiones visuales, accesibilidad y diseño individual de pestañas | 0094; auditoría previa | media | pendiente |
| P9 | Simplificar documentación y gobernanza; auditoría final de madurez | Hoja de ruta propuesta | media | pendiente |
| P10 | Arreglar `frontend/tests/lib/servidor_fixtures.py`: llama a `comprobar._buscar_navegador`, que ya no existe, y por eso no arranca `frontend/tests/performance/benchmark.cjs` | 0096/T019 (reproducido al ejecutarlo) | media | pendiente |
| P11 | La sincronización termina como correcta aunque falle la lista de actividades de Garmin (solo queda en el registro) | 0096/T028 (`test_sincronizacion.py`) | media | pendiente |

| P12 | O01 — Reutilizar conexiones PostgreSQL (pool acotado o alternativa equivalente); conservar aislamiento y transacciones | P1; informe-final.md, perfil.abrir_conexion (80–100 ms) | alta | pendiente |
| P13 | O02 — Evitar escanear ficheros de código por petición; preservar aviso de reinicio e invalidación | P1; perfil.escaneo_de_codigo (35–45 ms) | alta | pendiente |
| P14 | O03 — Medir y, solo si queda justificado tras P12/P13, optimizar comprobación de cambios sin perder invalidaciones | P1; sql.json (~6 ms de huella); beneficio residual por confirmar | media | pendiente |
| P15 | O04 — Evitar lectura/materialización de todo el histórico innecesario al reconstruir | P1; perfil.leer_todo (680 ms, 78 MB en perfil diagnóstico) | alta | pendiente |
| P16 | O05 — Recuperar detalles completos de actividad bajo demanda, sin perder datos necesarios para cálculos | P1/P2; escala.json, volumen y detalle de actividades | alta | pendiente |
| P17 | O06 — Enviar datos necesarios por pestaña, compartir datos comunes y mantener coherencia de versiones | P1/P2; frontend-conectado.json, escala.json (7,4 MB con 500; 59 MB con 5000) | alta | pendiente |
| P18 | O07 — Verificar duplicidad semántica entre dashboard y vistas y eliminar solo redundancia confirmada | P1/P2; FR-010, hipótesis no concluyente en informe-final.md | media | pendiente |
| P19 | O08 — Reducir conversiones y serialización JSON innecesarias sin modificar resultados | P1; perfiles.json, leer_todo y serializar_dashboard | alta | pendiente |
| P20 | O09 — Recalcular únicamente vistas afectadas si se demuestra equivalencia e invalidación correcta | P1; perfil.componer_vistas (726 ms con 500) | alta | pendiente |
| P21 | O10 — Reducir tiempo de arranque y montaje, conservar build válido y distinguir compilación de reapertura | P1/P2; arranque.json (10,2 s compilando; 3,4–3,9 s sin compilar) | alta | pendiente |
| P22 | O11 — Optimizar gráficas y elementos de Forma, sin perder detalle, accesibilidad ni precisión | P2; frontend-conectado.json (2,8 s carga, 1,2 s navegación móvil emulado) | alta | pendiente |
| P23 | O12 — Reducir renderizados React innecesarios, guiándose por perfiles antes/después | P2; informe-final.md, Forma y detalle; causas específicas por confirmar | alta | pendiente |
| P24 | O13 — Mejorar filtrado y apertura de detalle de actividades en móvil emulado | P2; frontend-conectado.json (323 ms filtro, 787 ms detalle) | alta | pendiente |
| P25 | O14 — Evaluar virtualización de listas extensas si medición demuestra ventaja; conservar foco y accesibilidad | P2/P8; escala.json, hipótesis de coste de listados por confirmar | media | pendiente |
| P26 | O15 — Evaluar carga diferida de componentes y gráficas pesadas; controlar navegación inicial y bundle | P2; frontend-conectado.json (bundle 1,11 MB bruto / 358 kB comprimido); beneficio por confirmar | media | pendiente |
| P27 | Registrar SHA completo, estado de trabajo y huella del medidor/fixtures; generar futuras evidencias sobre versión identificable y repetir comparaciones clave | P7/P4; audit.md A-002, observación aceptada para 0096; mejora futura | alta | pendiente |
| P28 | Aislar compilación en frío y sus artefactos, sin modificar ni dejar incompleto el build local preexistente | P7/P4; audit.md A-001, observación aceptada para 0096; mejora futura | alta | pendiente |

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
