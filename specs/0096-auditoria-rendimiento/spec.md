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

Cada spec posterior que resuelva un pendiente deberá citar su referencia de origen (`0096/P1` a `0096/P9`) en las tareas correspondientes y actualizar esta tabla conforme a las reglas SDD: `pendiente` → `en curso (spec NNNN, Tnnn)` al comenzar → `hecho (spec NNNN, Tnnn)` al verificar la resolución completa. Si se divide una mejora, registrar las subtareas o pendientes derivados y no cerrar el pendiente original hasta verificar todo su alcance. Si se descarta, registrar el motivo y la decisión del propietario. Añadir nuevos pendientes detectados durante la auditoría con identificador único, evidencia de origen, prioridad y estado; revisar su prioridad tras medir. No reservar números de futuras specs ni dar por implementadas las mejoras al cerrar la auditoría 0096.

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

## Registro de cambios de la spec

- 2026-12-10 — Borrador propuesto para revisión; pendiente de ejecutar la fase `speckit-specify` conforme a los hooks del proyecto. Sin aprobación de spec ni plan, sin implementación ni verificaciones ejecutadas.

- 2026-12-10 — El propietario aprueba expresamente la especificación. Pendiente de incorporar este documento a la rama del cambio respetando la política de Git y de elaborar y aprobar el plan SDD. No se autoriza todavía la implementación ni se da por ejecutada ninguna verificación.

- 2026-12-10 — El propietario autoriza expresamente, para este documento, el commit y la subida a la rama del cambio mediante la API de GitHub sin ejecutar los hooks locales. Excepción limitada a esta publicación de la spec aprobada; no autoriza el plan, la implementación, la PR ni el merge. La comprobación de hooks y el flujo local de Spec Kit quedan pendientes antes de continuar.

- 2026-12-10 — A petición del propietario se explicita el seguimiento de la hoja de ruta en esta tabla y de la ejecución en tasks.md, sin duplicar backlog ni modificar requisitos o criterios aprobados. Plan pendiente de aprobación; ninguna tarea ejecutada.

- 2026-12-10 — El propietario aprueba expresamente el plan de implementación de la spec 0096, junto con su planificación publicada. Se registra la aprobación en plan.md. La spec sigue aprobada, no en curso: quedan por verificar localmente los hooks, el flujo de Spec Kit y la recepción antes de comenzar la implementación por Claude Code. Ninguna tarea se da por ejecutada; no se autoriza integración en main.

- 2026-12-10 — El propietario encarga la implementación a Claude Code en el chat y autoriza corregir `core.hooksPath` en la copia de trabajo. T001 verificada (evidencias/verificacion.md); la spec pasa a en curso.

- 2026-12-10 — Claude Code termina T001–T039 y prepara el handoff para la auditoría independiente (T040). Constancia, sin cambiar nada: el propietario aprueba el plan en la entrada anterior de este mismo día. La spec sigue en curso: faltan la auditoría, la aprobación final del propietario (T041) y el resumen de entrega (T042).
