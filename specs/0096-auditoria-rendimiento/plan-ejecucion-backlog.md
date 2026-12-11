# Garmin Claude — Plan detallado de ejecución del backlog

**ACTUALIZACIÓN VINCULANTE 2026-12-11:** [DECISIONES-DEFINITIVAS.md](planificacion-futura/DECISIONES-DEFINITIVAS.md) sustituye las instrucciones anteriores incompatibles: A–N se ejecutan en la rama y spec 0096 ya ampliada; una batería global al finalizar todos los bloques, no una por bloque. Autonomía técnica aprobada, fallos propios corregir/verificar, metas incumplidas registrar y continuar, nuevos defectos al backlog. No merge ni publicación de implementación sin autorización. Usar tasks.md activo (T043 primero). Los textos históricos que siguen se conservan como fuente de las 112 unidades y 224 tareas, no como una puerta de rama o aprobación adicional. Guardas, diagnósticos y auditorías obligatorias siguen activos.

**Fecha:** 2026-12-11. **Origen:** spec 0096, rama `chore/0096-auditoria-rendimiento`, commit remoto `e1e24374fd9f1e6d840c26643eef35b21fe50622`.

**Estado:** contenido de las 14 specs, planes y 224 tareas aprobado expresamente el 2026-12-11; ver [registro de aprobaciones](planificacion-futura/APROBACIONES.md). La implementación queda condicionada a materialización real y puertas SDD, no es un `tasks.md` activo ni un `handoff.md` real. El registro único de estados P1–P28 continúa en `specs/0096-auditoria-rendimiento/spec.md`. No copiar este documento como un segundo backlog con estados independientes. Incorporar el detalle a las futuras specs mediante Spec Kit.

## Decisión del propietario y continuación — 2026-12-11

El propietario reitera que acepta la comprobación fallida de la CI de 0096, no quiere volver a ejecutar la batería completa y ordena publicar este plan y avanzar. Esta decisión se limita a la situación conocida de 0096: 18/19 obligatorias en la última pasada completa; docs corregida y comprobada por separado; A-001/A-002 aceptadas, no corregidas. No se declaran pruebas no ejecutadas como superadas. No se cambia el veredicto histórico ni se modifica el validador para forzar un OK.

La planificación del backlog puede avanzar ya, sin repetir las pruebas de 0096. Codex debe examinar la evidencia acumulada de CI y la decisión del propietario, determinar si se puede dar por verificada la comprobación obligatoria con evidencia separada conforme a las reglas y emitir el informe que corresponda sobre el commit vigente. Si la puerta automática sigue bloqueada, dejarlo indicado y continuar la planificación de las futuras specs sin falsear estados ni integrar una rama bloqueada; una excepción a la puerta técnica requiere un cambio de proceso explícito y verificable. No usar la 0096 como rama de implementación de las optimizaciones ni repetir mediciones antiguas para desbloquear la planificación. Para nuevas implementaciones se agrupan las pruebas al final de cada bloque aprobado, con los controles de seguridad y hooks obligatorios.

## Aprobaciones vigentes — 2026-12-11

El [registro del propietario](planificacion-futura/APROBACIONES.md) aprueba el contenido de las 14 specs, planes y 224 tareas de la versión fijada, cierre de 0096 cuando se valide y autonomía de Claude respetando dependencias. NO autoriza integrar 0096; no repetir CI histórica. Prefiere auditoría global si las normas lo permiten, sin aplazar auditorías obligatorias. Pedir autorización de cada publicación futura y merge. Las menciones de aprobación pendiente en fichas históricas se refieren a materialización/validación local o decisiones nuevas; no volver a solicitar aprobación del mismo contenido.

## 1. Instrucciones de ejecución

1. Leer constitución, AGENTS.md, CLAUDE.md, reglas SDD, Git, privacidad y pasar-a-main, y las específicas del cambio. Verificar copia, rama, HEAD, estado limpio y hooks locales antes de editar. No leer .env, .garmin_tokens, data/, datos de salud reales ni Garmin real.
2. Tramitar el cierre de 0096 sin detener la planificación de futuros cambios: T001–T039 marcadas; T040–T042 pendientes, audit.md BLOQUEADA, CI 18/19 en última ejecución completa y docs OK por separado. La decisión expresa del propietario consta en handoff.md y en el apartado anterior. No repetir CI de 0096 ni mediciones anteriores, no falsear el resultado ni integrar por cuenta propia. Codex revisará la evidencia acumulada y la validez del cierre.
3. Por cada bloque, Codex materializa spec, registra la aprobación expresa del contenido, prepara plan, tareas y análisis y registra la aprobación del plan ya concedida. Reconfirmar solo cambios sustantivos o decisiones no cubiertas por el registro. Claude implementa únicamente el cambio aprobado. Una rama por cambio desde origin/main actualizado, con número asignado en ese momento; no trabajar en main ni en la rama 0096 para optimizaciones. Integración y siguiente rama dependiente solo con autorización del propietario y cierre válido. El propietario no autoriza integrar 0096; A queda bloqueado para implementación hasta integración válida. Solicitar permiso por cada futura publicación y merge. Las letras de bloque y los IDs de trabajo aquí son referencias de planificación, no números de specs ni Tnnn reservados.
4. **Preferencia del propietario: no ejecutar pruebas repetidamente durante la implementación.** En cada spec aprobada, implementar las tareas de código y escribir todas sus pruebas primero. No lanzar suites unitarias, integración, e2e, build de verificación, CI ni benchmarks de validación tras cada subtarea. Agrupar la verificación en el bloque final de esa spec. No confundir comprobaciones de Git, aislamiento, inventario, lectura estática o precondiciones de seguridad con pruebas aplazables. Si una regla, dependencia o hipótesis exige una comprobación previa para poder decidir o continuar sin riesgo, no omitirla: registrar el bloqueo y acordar la excepción con el propietario. No ejecutar toda la hoja de ruta sin las aprobaciones y puertas de cada spec.
5. Durante implementación, mantener las casillas [ ] y anotar en el registro de la spec qué está implementado pendiente de verificación, ficheros, cambios y próximo paso. No inventar resultados. Commits por fase coherente conforme a Git y hooks; no presentar un commit no verificado como aprobado. Cuando la batería final supere cada criterio, marcar [X] las tareas verificadas y actualizar el pendiente de origen según SDD. Si falla, corregir y repetir la prueba afectada y el cierre obligatorio correspondiente; no desactivar guardas ni saltar pruebas para entregar.
6. No optimizar a ciegas: reutilizar la línea base 0096, corregir procedencia de evidencia y medir antes de decidir optimizaciones condicionales. Si la evidencia necesaria no existe, la investigación/medición es un requisito previo de decisión, no una prueba de aceptación que pueda aplazarse al final de una implementación irreversible. Mantener entorno sintético, cinco tamaños o límites reproducibles, condiciones equivalentes, métricas p50/p95 y n; p99 solo con muestras suficientes. No tocar datos reales para ganar tiempo.
7. Tras verificar, documentar arquitectura, changelog, criterios, fuentes y documentación generada, y preparar handoff real para Codex en la misma copia de trabajo. No cerrar definitivamente, abrir PR, subir ni integrar sin las autorizaciones y comprobaciones vigentes. No mezclar cambios de bloques independientes.

## 2. Secuencia propuesta y alcance de cada cambio

| Bloque | Objetivo | Pendientes de origen | Dependencia propuesta |
|---|---|---|---|
| A | Infraestructura de medición fiable | P10, P27, P28; parte P4/P7 | Cierre 0096 |
| B | Coste fijo de API y caché | P12–P14; parte P1 | A |
| C | Lectura, detalle y JSON | P15, P16, P19; parte P1/P2 | B |
| D | API por pestañas y redundancia | P17, P18; parte P1/P2 | C |
| E | Cálculos incrementales | P20; parte P1 | C/D |
| F | Arranque | P21; parte P1/P2 | A/B, valorar D |
| G | Frontend y gráficas | P22–P26; parte P2/P8 | A; coordinar C/D |
| H | Sincronización fiable | P11 | Cierre 0096; adelantar si propietario lo prioriza |
| I | Calidad y refactorización | P3 | Estabilizar cambios de producto relevantes |
| J | Pruebas y regresión | P4, P7 | A; completar tras optimizaciones |
| K | Seguridad y privacidad | P5 | Revisar temprano; validar al estabilizar |
| L | Recuperación y migraciones | P6 | Coordinar K y cambios de esquema autorizados |
| M | Diseño y accesibilidad | P8 | G |
| N | Simplificación y auditoría final | P9; cierre de P1/P2 | Bloques pertinentes verificados |

Los bloques son candidatos a specs, no compromisos de que existan exactamente 14 futuras ramas. Si el riesgo aconseja subdividir, Codex lo hará con aprobación. No realizar una mega-spec que mezcle seguridad, refactorización, API y diseño. A y H pueden planificarse antes que otras mejoras, sin romper el flujo de una rama por cambio. No cerrar los padres P1/P2/P4/P7/P8 solo porque un hijo esté hecho; verificar su alcance restante.

## 3. Fichas detalladas de los 28 pendientes

Cada ficha contiene cuatro unidades de trabajo (A–D), entregables y verificación final. Son **112 unidades propuestas**, no 112 tareas aprobadas ni ejecutadas. Codex asignará Tnnn, dependencias, rutas reales y criterios en cada spec. Las rutas indicadas son puntos de partida; confirmar árbol y contrato antes de editar. Los objetivos numéricos son tentativos. La línea base es la publicada por Claude en 0096 (datos sintéticos, normalmente 500 actividades; móvil emulado, no físico; algunas evidencias tienen limitación de procedencia A-002).

### P1 — Backend, SQL, caché y cálculos (padre)
**Dependencias:** P12–P20 y aportaciones backend de P21. **Responsabilidad:** coordinar y verificar, no duplicar código de los hijos.
- P1-A. Inventariar endpoints, dependencias de datos, conexiones, invalidación, fases SQL/JSON y cálculos; conservar referencia 0096 y mapear a hijos.
- P1-B. Definir invariantes: igualdad de resultados deportivos, plan, fechas, usuarios, transacciones, errores, ETag y contratos aprobados; asignar responsabilidad a cada spec.
- P1-C. Consolidar arquitectura resultante, retirar caminos redundantes solo después de comprobar que no tienen consumidores y documentar alcance no resuelto.
- P1-D. Preparar matriz final de comparación API, SQL, CPU/RSS, bytes, escala y caché con evidencias por hijo.
**Entregables:** mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec. **Verificación final:** equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.

### P2 — Frontend, carga y renderizados (padre)
**Dependencias:** P16–P18, P21–P26 y resultados P8.
- P2-A. Inventariar diez pestañas, fuentes de datos, queries, componentes, gráficas, estados vacíos, errores, accesibilidad y flujos de escritura existentes.
- P2-B. Coordinar contratos y caché cliente con P17, y seleccionar acciones representativas con selectores semánticos y datos inventados.
- P2-C. Consolidar las mejoras UI sin rediseñar ni eliminar funcionalidades sin aprobación; documentar compatibilidad de rutas y comportamiento.
- P2-D. Preparar matriz de comparación 10 pestañas × 3 tamaños × 2 temas × 2 modos; identificar perfiles CPU ×1/×4 separados.
**Entregables:** matriz UI, mapa de datos, resultados de cada hijo. **Verificación final:** navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.

### P3 — Calidad, tipado y modularidad
**Dependencias:** cambios estructurales C/D/E estabilizados; puede dividirse. **Rutas:** `comprobar.py`, `backend/app/repositories/training_plan.py`, `backend/app/domain/`, `backend/tests/unit/test_architecture.py`, servicios.
- P3-A. Inventariar módulos grandes, ciclos, dependencias invertidas, funciones duplicadas y tipos débiles; definir límites y registrar deuda con evidencia, no reescribir todo.
- P3-B. Extraer validación de plan de la dependencia de `comprobar.py` a dominio puro reutilizable; conservar CLI, errores, contrato y pruebas golden; eliminar manipulación de sys.path si ya no necesaria.
- P3-C. Modularizar comprobaciones por responsabilidad conservando CLI y códigos; eliminar `redirect_stdout` global en flujos concurrentes si se confirma el riesgo, sin perder mensajes esperados; fortalecer comprobaciones de arquitectura para imports relativos/absolutos y ciclos reales.
- P3-D. Proponer/introducir lint y tipado Python graduales si se aprueban dependencias, tipar interfaces críticas, aclarar responsabilidades, eliminar código muerto demostrado y documentar decisiones.
**Entregables:** módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta. **Verificación final:** pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas.

### P4 — Eficacia de pruebas
**Dependencias:** A y cambios de producto que deban cubrirse; coordinar P7.
- P4-A. Inventariar pruebas y medir cobertura por módulo y rama con herramienta aprobada; localizar casos críticos sin prueba y falsos positivos, no imponer 100% artificial.
- P4-B. Añadir tests de propiedades para cálculos/plan/fechas/invariantes, datos faltantes, límites y transacciones; conservar fixtures deterministas, sin salud real.
- P4-C. Añadir contratos runtime y casos de error, concurrencia, invalidación, sincronización falsa, migración/restauración y guardas según cambios aprobados; evitar duplicación de suites.
- P4-D. Evaluar mutación en módulos críticos con presupuesto de tiempo y herramienta aprobada; revisar mutantes supervivientes y reforzar tests de comportamiento, no de implementación incidental.
**Entregables:** informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas. **Verificación final:** suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.

### P5 — Seguridad y privacidad
**Dependencias:** coordinar P12/P17/P6; análisis de amenazas antes de cambios de seguridad.
- P5-A. Revisar amenazas del producto local: bind loopback, Host/Origin/CORS, cabeceras, peticiones locales, límites de cuerpo y tratamiento de errores. No asumir que una cabecera fija es autenticación; no habilitar acceso remoto.
- P5-B. Revisar dependencias Python/Node y vulnerabilidades con herramientas aprobadas, fijación de versiones, permisos de CI y secretos; priorizar por explotabilidad y alcance, no actualizaciones indiscriminadas.
- P5-C. Revisar roles y privilegios PostgreSQL, RLS y filtrado por usuario; probar aislamiento entre usuarios inventados, conexiones reutilizadas y writes parametrizados. Diseñar cambios de roles/migraciones solo con aprobación y sin perder recuperación.
- P5-D. Reforzar validación runtime de esquemas Pydantic críticos y límites de cuerpo antes de acumular memoria si viable; redactar errores y logs, probar ausencia de secretos y preservar contrato salvo revisión aprobada.
**Entregables:** amenazas, matriz de riesgos, remediaciones y excepciones justificadas. **Verificación final:** pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario.

### P6 — Resiliencia, backups y migraciones
**Dependencias:** P5 para roles; sin usar base real sin autorización separada. **Rutas:** `backend/db/`, repositorios y CLI, documentación de instalación/operación.
- P6-A. Inventariar esquema, migraciones, estrategia existente y dependencias; establecer RPO/RTO y almacenamiento de copias como propuestas del propietario; identificar migraciones destructivas y prerequisitos.
- P6-B. Diseñar backup/restauración local explícitos, validación de integridad, protección de datos y retención; probar solo clúster efímero con credenciales inventadas. No versionar dumps ni incluirlos en servicios externos.
- P6-C. Diseñar registro/orden de migraciones, preflight, transacciones y rollback o restauración según tipo; validar idempotencia donde aplique y detectar versión incompatible. No ejecutar migraciones destructivas reales.
- P6-D. Preparar recuperación de caída de API/BD, mensajes útiles, runbook, tiempos de restauración y chequeos post-restauración; coordinar sync P11 sin ocultar fallos.
**Entregables:** procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación. **Verificación final:** backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.

### P7 — CI y prevención de regresiones
**Dependencias:** P10/P27/P28, P4; vincular pendiente 0085/P1 solo si resuelto.
- P7-A. Inspeccionar workflow `.github/workflows/ci.yml`, nombres estables de checks y reglas de protección vigentes; confirmar si hay otros mecanismos antes de afirmar ausencia de protección.
- P7-B. Preparar checks de regresión deterministas: bytes por escenario, conexiones/consultas, esquema de evidencia, equivalencia funcional, fixtures y ausencia de accesos reales; evitar thresholds absolutos ruidosos de tiempo.
- P7-C. Diseñar job de performance optativo/reproducible, artefactos agregados sin datos privados y comparaciones por entorno; revisar cache de dependencias, tiempos y permisos mínimos.
- P7-D. Proponer activar checks requeridos de GitHub con autorización administrativa separada; documentar fallo, reejecución y política de excepciones. No alterar rulesets ni permisos por iniciativa propia.
**Entregables:** workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada. **Verificación final:** PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.

### P8 — Diseño, accesibilidad y regresiones visuales
**Dependencias:** P22–P26/P2; coordinar P4.
- P8-A. Inventariar diez pestañas, estados y temas; recuperar baseline 0094 y detectar cambios visuales intencionales. Definir resoluciones y fixtures estables, fuentes y animaciones controladas.
- P8-B. Diseñar mejoras por pestaña basadas en problemas observados, consistencia de componentes, contraste, jerarquía, tamaños táctiles y responsividad; no imponer un rediseño no aprobado.
- P8-C. Preparar snapshots de referencia sintéticos y tolerancias razonadas; automatizar axe, foco, teclado, nombres accesibles, scroll horizontal y casos de error; documentar revisión humana/lector de pantalla real si corresponde.
- P8-D. Integrar controles de regresión visual y accesibilidad con P7, diferenciando cambios aprobados de diferencias accidentales.
**Entregables:** inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña. **Verificación final:** matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento.

### P9 — Simplificación y auditoría final de madurez
**Dependencias:** resto de bloques aplicables, aceptación de riesgos pendientes.
- P9-A. Revisar duplicación de documentación, reglas, scripts, artefactos generados y referencias históricas; identificar única fuente de verdad y archivos que realmente pueden retirarse.
- P9-B. Simplificar sin destruir historial SDD, evidencias ni trazabilidad; mantener documentación generada a partir de sus fuentes y comandos públicos existentes. No reescribir historia Git.
- P9-C. Consolidar operación diaria, instalación, backup, recuperación, pruebas y arquitectura con procedimientos comprobables; revisar pendientes, riesgos y decisiones explícitas del propietario.
- P9-D. Preparar auditoría final comparando con main de referencia 0095 y resultados 0096, seguridad, calidad, rendimiento, mantenimiento y UX; separar cambios medidos de valoración cualitativa.
**Entregables:** documentación coherente, informe comparativo y registro de pendientes restantes. **Verificación final:** comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.

### P10 — Reparar benchmark histórico
**Dependencias:** A. **Rutas:** `frontend/tests/lib/servidor_fixtures.py`, `frontend/tests/lib/navegador.cjs`, `frontend/tests/performance/benchmark.cjs`.
- P10-A. Localizar referencia obsoleta `comprobar._buscar_navegador` y mecanismo actual de descubrimiento de navegador; reproducir de forma estática el flujo y error documentado.
- P10-B. Reutilizar detector existente o extraer helper de pruebas mínimo; conservar contrato de servidor fixture y puertos propios.
- P10-C. Mantener CLI histórica, metodología 5 muestras y CPU ×4; separar nueva metodología si no es comparable; añadir casos de navegador ausente/puerto ocupado y limpieza.
- P10-D. Preparar comando documentado de ejecución y comparación con 0093/0094 solo si las condiciones son equivalentes.
**Entregables:** benchmark reparado, pruebas y guía. **Verificación final:** ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.

### P11 — Sincronización informa éxito falso
**Dependencias:** H, independiente de optimización. **Rutas:** `backend/app/cli/garmin_sync.py`, `backend/app/services/sync_service.py`, router sync y consumidores UI (confirmar).
- P11-A. Revisar cadena de error de lista de actividades, código de salida, servicio y UI, y otros fallos parciales. Definir semántica aprobada de éxito/fallo/parcial y datos conservados.
- P11-B. Propagar fallo de lista al resultado observable sin ocultar errores; no modificar reintentos, pausas ni política de Garmin fuera del alcance aprobado.
- P11-C. Alinear API y mensaje de UI si el contrato aprobado lo requiere; preservar escrituras parciales seguras, idempotencia y ausencia de credenciales en mensajes.
- P11-D. Escribir pruebas con GarminFalso de éxito, lista fallida, timeout, detalle parcial, ejecución siguiente y concurrencia; preparar comprobación HTTP sintética de POST /sync.
**Entregables:** corrección trazable y pruebas, contrato/docs si cambia con aprobación. **Verificación final:** una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real.

### P12 — Reutilización de conexiones PostgreSQL (O01)
**Dependencias:** A, P5 para invariantes. **Rutas:** `backend/app/repositories/connection.py`, ciclo de vida API, repositorios.
- P12-A. Inventariar consumidores de conectar(), propiedad de conexiones, transacciones, read-only, aislamiento, excepciones y cierre; seleccionar pool acotado o alternativa mínima, justificar tamaño y dependencia si nueva.
- P12-B. Implementar adquisición/devolución segura, rollback y limpieza de estado en todos los caminos, comprobación de conexión rota y timeout; impedir compartir transacciones entre peticiones/usuarios.
- P12-C. Integrar inicio/cierre en ciclo de vida API y preservar comportamiento CLI; no desactivar TLS, defensas o filtros por usuario. Medir/recontar conexiones mediante harness, sin logs de DSN.
- P12-D. Escribir tests de concurrencia, agotamiento, reconexión, rollback, reutilización, cierre y dos usuarios sintéticos; preservar consistencia de lectura y escritura.
**Entregables:** gestor y configuración acotados, tests, métricas y docs. **Verificación final:** API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.

### P13 — Evitar escaneo de código por petición (O02)
**Dependencias:** A; coordinar P12. **Rutas:** `backend/app/services/dashboard_cache.py` y helper de código en disco (confirmar).
- P13-A. Identificar cuándo se usa la marca de código y aviso de reinicio; definir semántica de cambios, incluyendo añadir/eliminar fichero y entornos empaquetados.
- P13-B. Diseñar cache de huella, invalidación/evento/intervalo acotado según semántica aprobada; evitar watcher o servicio innecesario. Mantener bloqueo seguro y no ocultar cambios.
- P13-C. Integrar con caché dashboard/vistas y preservar ETag, fresco, fecha y error; documentar latencia máxima de detección si cambia.
- P13-D. Escribir casos de hit repetido, cambio/alta/baja de fichero sintético, concurrencia y reinicio; instrumentar recuento de escaneos.
**Entregables:** implementación y pruebas, métrica de escaneo y aviso. **Verificación final:** reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.

### P14 — Comprobación eficiente de cambios (O03)
**Dependencias:** P12/P13 verificados. **Rutas:** `backend/app/repositories/huella.py`, caché y escrituras.
- P14-A. Revisar coste residual de huella (antes ~6 ms SQL) tras reutilizar conexiones y separar consulta de conexión; decidir con evidencia si merece modificación.
- P14-B. Si merece, diseñar alternativa mínima que cubra inserciones, cambios, borrados, fechas y todas las escrituras relevantes; estudiar concurrencia y cambios fuera de aplicación sin prometer detectarlos si no son requisito.
- P14-C. Implementar solo opción aprobada; si exige cambios de esquema o política de caché, revisar spec/migración antes. No introducir TTL que permita obsolescencia no aprobada.
- P14-D. Preparar comparación de huella/caché, casos de actualización por tabla y ETag, con matriz de cargas y fallo de BD.
**Entregables:** estudio residual, decisión aprobada y código/tests solo si justificado. **Verificación final:** huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.

### P15 — Lectura eficiente del histórico (O04)
**Dependencias:** P12/P13, coordinar P16/P19. **Rutas:** `backend/app/repositories/garmin_data.py`, servicios de dashboard y vistas.
- P15-A. Mapear campos y detalle consumidos por cada cálculo, rango, plan y vista, con tests golden de referencia; distinguir datos imprescindibles de carga innecesaria.
- P15-B. Diseñar consultas/proyecciones selectivas y materialización por necesidad manteniendo consistencia transaccional y orden/fechas; no truncar histórico necesario para carga/forma.
- P15-C. Implementar lectura optimizada y adaptar consumidores internos aprobados; evitar N+1, medir filas/bytes y conservar resultados exactos o tolerancias explícitamente aprobadas.
- P15-D. Escribir pruebas de equivalencia de 100/500/2500/5000/20000 o límite, datos vacíos, métricas opcionales y detalles extensos; instrumentar CPU, RSS y lectura.
**Entregables:** repositorio/servicios optimizados, mapa de campos y golden tests. **Verificación final:** leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.

### P16 — Detalles de actividad bajo demanda (O05)
**Dependencias:** P15 y coordinación de contrato P17. **Rutas:** repositorio de actividades, API/schemas, cliente y vista Actividad.
- P16-A. Distinguir detalle usado por cálculos, resumen de lista y detalle solicitado; inventariar IDs, datos ausentes y requisitos de autorización local/usuario.
- P16-B. Diseñar lectura por ID y, si procede, endpoint/contrato versionado o adaptación compatible aprobada; no extraer datos imprescindibles del cálculo.
- P16-C. Integrar solicitud bajo demanda con caché por ID/versión, cancelación, loading/error y protección contra respuesta obsoleta al cambiar de actividad.
- P16-D. Escribir pruebas de ID válido/inexistente/otro usuario, datos parciales, cambio rápido, invalidación, detalle y comparación; medir bytes iniciales frente a detalle solicitado.
**Entregables:** acceso selectivo, cliente y tests de contrato si corresponde. **Verificación final:** equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.

### P17 — Datos por pestaña (O06)
**Dependencias:** P15/P16, P18 para campos duplicados confirmados. **Rutas:** routers/schemas API, `docs/openapi-v1.json`, cliente generado y `frontend/src/`.
- P17-A. Matriz de los diez consumidores y campos por operación, datos compartidos, dependencias, frecuencia, caché y escrituras; definir contrato aprobado y presupuesto por pestaña.
- P17-B. Diseñar respuestas selectivas, agrupación de datos comunes, claves y versiones de caché, compatibilidad o migración explícita de clientes; evitar endpoints por componente sin necesidad.
- P17-C. Implementar backend y cliente coordinados, tipos OpenAPI regenerados por mecanismo oficial, carga inicial y navegación sin cascadas innecesarias; conservar invalidación y estados offline/no disponible existentes.
- P17-D. Escribir contratos, e2e de diez pestañas, escrituras con invalidación, errores, navegación rápida y compatibilidad acordada; preparar comparación de bytes y peticiones por tamaño.
**Entregables:** contratos aprobados, schemas, cliente, matriz de payloads. **Verificación final:** 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad.

### P18 — Duplicidades reales entre respuestas (O07)
**Dependencias:** inventario P17, P15. No está demostrada aún la duplicidad semántica.
- P18-A. Comparar campos y valores de dashboard/vistas con fixture sintético, esquema, identidad, cardinalidad y propósito; diferenciar coincidencia de contenido de duplicidad semántica.
- P18-B. Cuantificar bytes redundantes y consumidores; proponer fuente única o referencia compartida únicamente para duplicación confirmada.
- P18-C. Aplicar cambio aprobado junto a contrato de P17, mantener versiones, estados y equivalencia; si no hay ganancia, no eliminar por estética.
- P18-D. Escribir comprobaciones campo a campo, compatibilidad y volumen; documentar campos que permanecen duplicados por necesidad.
**Entregables:** informe cuantitativo y cambio condicional. **Verificación final:** reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado.

### P19 — Conversiones y serialización JSON (O08)
**Dependencias:** P15, P16; coordinar P17.
- P19-A. Identificar conversiones pg8000/JSON, materializaciones, Pydantic, serialización y parsing duplicados con evidencia de cProfile; separar tiempos solapados.
- P19-B. Diseñar representación única y conversiones mínimas preservando precisión, tipos, nulos, fechas y campos opcionales; no cambiar librerías sin justificación/aprobación.
- P19-C. Implementar eliminación de conversiones redundantes, evitar copias innecesarias y validar que no se filtran estructuras internas ni cambian contratos.
- P19-D. Escribir tests de igualdad semántica, casos límite y estructuras grandes; preparar medición de CPU, heap, RSS, bytes y coste de serialización aislado.
**Entregables:** cambios selectivos, pruebas y perfil comparativo. **Verificación final:** reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.

### P20 — Cálculos incrementales (O09)
**Dependencias:** P15/P17 y mapa de dependencias aprobado. **Rutas:** servicios de dashboard/vistas y caché, dominio.
- P20-A. Mapear cada vista y cálculo a entradas de actividad, diarios, peso, notas, comidas, plan, fecha y código; medir alcance de invalidaciones y dependencias transitivas.
- P20-B. Diseñar invalidación por dependencia/versión con reconstrucción total como referencia, política ante cambios múltiples y concurrencia; evitar fragmentación de estado y datos obsoletos.
- P20-C. Implementar recomposición selectiva solo en casos aprobados, conservar exactitud, límites de memoria y fallback correcto; registrar escenarios que requieren reconstrucción completa.
- P20-D. Escribir comparación incremental vs total para mutaciones, fecha, borrado, vacíos, concurrencia y plan; preparar métrica de vistas recompuestas y tiempos.
**Entregables:** mapa, código, tests de equivalencia. **Verificación final:** referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo.

### P21 — Arranque ultrarrápido (O10)
**Dependencias:** P28 para benchmark frío; coordinar B/D. **Rutas:** `backend/app/cli/servidor_local.py`, `frontend/montaje.py`, lanzadores.
- P21-A. Separar instalación, build, copia/montaje, servicios, readiness, primer dashboard y contenido visible; inventariar huellas y validez de recursos.
- P21-B. Reutilizar build válido, evitar montajes innecesarios y optimizar arranque de procesos solo cuando sea seguro; preservar detección de cambios de código y versión.
- P21-C. Diseñar fallo de compilación seguro, no servir build obsoleto como nuevo, no cerrar procesos ajenos ni reutilizar puertos ocupados sin comprobación.
- P21-D. Escribir pruebas de build válido/obsoleto/fallido, arranque/reapertura, puertos y cierre; preparar benchmark en entorno propio.
**Entregables:** mejoras lanzador/montaje, pruebas y evidencia por fase. **Verificación final:** reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas.

### P22 — Gráficas de Forma (O11)
**Dependencias:** A y P2, coordinar D. **Rutas:** localizar componentes Forma/ECharts y sus tests.
- P22-A. Inventariar gráficas, series, puntos, DOM, actualizaciones, interacciones y dependencias; perfilar causas antes de decidir muestreo o renderizado.
- P22-B. Reducir trabajo redundante mediante configuración, actualización y montaje selectivos, reutilización de instancias y liberación al desmontar; no alterar valores ni suprimir información deportiva.
- P22-C. Si se propone agregación visual o reducción de puntos, aprobar comportamiento, preservar extremos, tooltips, rangos y acceso al detalle; no cambiar renderer solo por moda.
- P22-D. Escribir pruebas de gráficas, datos vacíos, rango/tema/resize, navegación y accesibilidad; preparar perfil CPU×1/×4 y DOM/memoria.
**Entregables:** optimización de Forma y tests. **Verificación final:** carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas.

### P23 — Reducir renderizados React (O12)
**Dependencias:** P22/P17 según causa. **Rutas:** componentes, hooks, TanStack Query y estado compartido.
- P23-A. Identificar renderizados repetidos y sus detonantes con perfilado; registrar componente, acción, coste y frecuencia. No envolver todo en memo indiscriminadamente.
- P23-B. Estabilizar props, selectores y claves cuando demostrado, separar estado local/compartido, evitar efectos que recalculen sin cambio y mantener identidad correcta.
- P23-C. Revisar suscripciones y caché cliente, cancelación y dependencia de tema/fecha; evitar stale closures y memoización costosa o incorrecta.
- P23-D. Escribir tests de cambios reales, renderizado correcto, interacción y estados; preparar contador/perfil y comparar memoria/CPU sin overhead de desarrollo.
**Entregables:** cambios focalizados y evidencia de causa. **Verificación final:** reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar.

### P24 — Filtrado y detalle de actividades (O13)
**Dependencias:** P16, P23 según medición. **Rutas:** vista Actividad, filtros y detalle.
- P24-A. Identificar coste de filtrado, ordenación, lista, parseo y detalle; conservar criterios y orden de resultados actuales.
- P24-B. Optimizar derivación de filtros e índices en memoria/selectores si demostrados; evitar recalcular datos inalterados y no bloquear interfaz con trabajo innecesario.
- P24-C. Optimizar apertura de detalle y manejo de peticiones rápidas, estado de carga y cancelación; coordinar P16, conservar selección, teclado y scroll.
- P24-D. Escribir tests de combinaciones de filtros, vacíos, cambio rápido, detalle/404, teclado y comparación; preparar medidas de escritorio y móvil emulado con históricos grandes.
**Entregables:** cambios y pruebas de equivalencia. **Verificación final:** filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación.

### P25 — Virtualización de listas extensas (O14)
**Dependencias:** P24 y evidencia de coste de DOM/listas. Condicional.
- P25-A. Medir/inventariar lista extensa, coste DOM, scroll, tamaño y altura variable, foco y lector de pantalla; decidir si compensa frente a paginación o solución existente.
- P25-B. Diseñar ventana visible y overscan, claves estables, posición y navegación por teclado/lector de pantalla; conservar búsqueda y acceso a cualquier actividad.
- P25-C. Implementar únicamente alternativa aprobada; justificar nueva librería si imprescindible, tratar resize/tema, selección y recuperación de scroll.
- P25-D. Preparar pruebas de listas cortas/largas, alturas, foco, teclado, filtro, scroll y detalle; comparar DOM, RAM, CPU y latencia.
**Entregables:** estudio y cambio condicional con tests. **Verificación final:** mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable.

### P26 — Carga diferida de componentes (O15)
**Dependencias:** P22/P23 y medición de bundle. **Rutas:** Vite, rutas/pestañas, componentes pesados.
- P26-A. Inventariar chunks, dependencias y pesos brutos/comprimidos (base 1,11 MB / 358 kB); identificar componentes no usados en carga inicial y waterfall de red.
- P26-B. Diseñar división por rutas/componentes y precarga solo cuando compense; mantener estados de carga y evitar penalizar cambio de pestaña o duplicar dependencias.
- P26-C. Implementar carga diferida de candidatos aprobados, gestionar error de chunk y actualización de build; no añadir recursos remotos ni cambiar configuración por moda.
- P26-D. Escribir pruebas de primera carga, navegación fría/caliente, chunk fallido, tema, accesibilidad y build; preparar comparación de bytes, peticiones y contenido visible.
**Entregables:** chunks y guía, pruebas. **Verificación final:** reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total.

### P27 — Procedencia reproducible de mediciones
**Dependencias:** A, antes de nuevas comparaciones. **Rutas:** `backend/tests/performance/auditoria/medidas.py`, supervisor, data-model y guía.
- P27-A. Definir identidad de ejecución: SHA completo de producto/medidor, versión del formato, estado de trabajo y hash de archivos permitidos del harness/fixtures; no leer .env, data/ ni paths privados.
- P27-B. Implementar modo reproducible que exija commit identificable y árbol permitido limpio, o capture huella explícita de cambios autorizados; no presentar dirty run como reproducible desde HEAD.
- P27-C. Registrar entorno, semilla, fecha, cardinalidades, configuración, comando sanitizado, n y método; actualizar validación/esquema de evidencia compatible o versionado.
- P27-D. Escribir casos de commit limpio, dirty, hash cambiado, archivo no permitido, sanitización y comparación no equivalente; preparar repetición seleccionada de baseline futura.
**Entregables:** metadatos verificables, tests, guía y evidencias nuevas identificables. **Verificación final:** reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.

### P28 — Aislar compilación en frío
**Dependencias:** A, antes de comparar P21. **Rutas:** `backend/tests/performance/auditoria/arranque.py`, `frontend/montaje.py` y harness.
- P28-A. Identificar uso de `frontend/dist-react/.huella`, salida real y efecto de build fallido según A-001; definir carpeta temporal de compilación con dependencias existentes de forma segura.
- P28-B. Adaptar harness para build y marcas exclusivamente en destino propio; si requiere cambio de producción, crear spec explícita y aprobarlo, no cambiarlo encubiertamente.
- P28-C. Asegurar propiedad de temporales/procesos, limpieza en éxito/fallo y no modificar ni borrar build local preexistente; mantener condiciones de medición realistas y distinguir preparación de cronómetro.
- P28-D. Escribir tests con build preexistente ficticio, compilación exitosa/fallida, excepción y puertos ocupados; preparar evidencia de integridad y repetición.
**Entregables:** compilación aislada, tests y guía. **Verificación final:** hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.

## 4. Batería de verificación final de cada spec

No ejecutar por cada unidad de implementación. Preparar y revisar las pruebas durante el desarrollo y lanzarlas al terminar el código del bloque. Ejecutar las comprobaciones aplicables en entorno sintético seguro; usar la .venv del proyecto, revisar antes si un comando podría acceder a datos reales y registrar exclusiones. Hooks y comprobaciones de seguridad no se aplazan.

| Paso | Qué ejecutar/verificar | Evidencia y condición de cierre |
|---|---|---|
| V01 | Revisar diff y commits, hooks, rama, aprobaciones, archivos sensibles y alcance | Listado de archivos, SHA, comprobación de privacidad. Ninguna modificación ajena. |
| V02 | Tests nuevos unitarios, propiedades, integración PostgreSQL efímero y contratos/golden que correspondan | Comando, código de salida, recuento, casos fallidos y omitidos. No contar skip como éxito. |
| V03 | Verificación de arquitectura, tipado y lint aplicable | Límites de módulos, contratos runtime y dependencias acordadas. |
| V04 | API:check, typecheck, lint, format:check, Vitest y build | `npm --prefix frontend run <script>`; registrar cada resultado y resolver o documentar CRLF/entorno, sin ocultar código 1. |
| V05 | Playwright/axe y navegador sintético | 10 pestañas cuando aplique, escritorio y 375px como mínimo, temas, consola y scroll; si se cambia puerto documentarlo; no abrir dashboard real. |
| V06 | Benchmark comparativo aislado | Mismo perfil, código/fixture identificado, semilla, n, p50/p95, dispersión, unidades, CPU/RSS, bytes, errores y repetición equivalente. Cinco tamaños o límites reproducibles cuando aplique. |
| V07 | Regenerar documentación por mecanismo oficial y revisar criterios | `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/historial.json`, `docs/generar.py`, README/estado del producto si aplica. No sincronizar. |
| V08 | Comprobación final completa | `.\.venv\Scripts\python.exe comprobar.py ci` después de regenerar documentación; `specs`, `docs`, `git`, otras aplicables. No sustituir ejecución roja por verde de una prueba aislada. |
| V09 | Marcar tareas verificadas y pendientes de origen | Solo [X] después de evidencia, Pn hecho en spec de origen con spec/tarea, padres solo si cubiertos. Si queda SC obligatorio sin cumplir, detener cierre. |
| V10 | Commit de entrega, handoff y recepción | Commit exacto, estado `verificación`, receptor Codex, `comprobar.py transferencia <handoff.md>` en OK. Auditoría independiente y aprobación posterior. |

**Ante fallo:** si pertenece al cambio, corregir la causa y reejecutar prueba afectada y batería obligatoria de cierre que corresponda. Si es un defecto anterior o limitación real, registrar reproducción, alcance, evidencia y decisión del propietario; no falsificar estado. Si una suite es insegura, no ejecutarla y elevar bloqueo. Nunca cambiar un test para que acepte un resultado incorrecto. Evitar repeticiones de suites por rutina; la aprobación de una excepción no equivale automáticamente a auditoría aprobada.

## 5. Handoff: señal inequívoca para continuar con Codex

Claude debe escribir el `handoff.md` real en la carpeta de la spec de cada bloque al finalizar su implementación y verificación, siguiendo la plantilla y validación del repositorio. No sustituir el handoff actual de 0096 ni generar un SHA/ruta ficticio. El siguiente contenido es una guía, no un handoff ya emitido.

```markdown
# Handoff de la spec NNNN

- **Spec**: NNNN-nombre-real
- **Rama**: rama-real
- **Copia oficial**: ruta-real-local (solo en el handoff local conforme a privacidad)
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: implementación y verificación del bloque aprobado
- **Siguiente tarea autorizada**: auditoría independiente en solo lectura (identificador real)
- **Commit base**: SHA-real-del-commit-que-se-entrega
- **Aprobaciones**: referencias a registros reales de spec/plan
- **Comprobaciones**: resultados reales, comandos, códigos y evidencias
- **Bloqueos**: ninguno solo si efectivamente no existen; si existen, describirlos
- **Fecha**: fecha-real

## Entrega para Codex
- Pendientes 0096/Pn incluidos y tareas Tnnn que los resuelven.
- Ficheros y commits exactos, estado de tareas y criterios.
- Pruebas ejecutadas al final, resultados, omisiones y justificación.
- Comparación antes/después, método, entorno, muestras, evidencia y límites.
- Riesgos, decisiones del propietario, defectos descubiertos y pendientes no resueltos.
- Siguiente acción: validar transferencia y auditar exclusivamente el commit indicado.

## Señal de recepción
Listo para que Codex audite: SÍ, únicamente si las verificaciones y condiciones de recepción están satisfechas.
En caso contrario: NO — bloqueado por [motivo real]; indicar próxima acción autorizada.
```

Claude valida la transferencia con `comprobar.py transferencia` y commitea conforme a AGENTS.md. Si la validación falla no declarar «listo». Codex recibe en sesión nueva, comprueba rama/HEAD/aprobaciones/transferencia, audita en solo lectura y escribe exclusivamente `audit.md`. No se corrige código en el rol auditor. `comprobar.py auditoria` debe aceptar el informe para continuar según reglas. Los cambios posteriores fuera de audit/handoff invalidan el SHA auditado; respetar ciclos de corrección y decisión del propietario. El usuario abre la sesión de Codex y da la siguiente fase; el archivo por sí solo no activa un agente. Para auditar remotamente desde ChatGPT se necesita que el commit y los artefactos estén disponibles en GitHub con autorización de publicación, o proporcionar la copia/artefactos; la sesión actual no observa la copia local.

## 6. Prompt de entrega a Claude Code

> Lee este documento como propuesta de desglose del backlog P1–P28 de la spec 0096, no como permiso para implementar todas las specs. Recupera el estado actual y tramita el handoff/auditoría pendiente de 0096 respetando la aceptación expresa del propietario y sin repetir su CI. La planificación del backlog puede avanzar mientras se tramita el cierre. Cada cambio futuro tendrá spec y plan materializados con las aprobaciones expresas ya concedidas, análisis y tareas de Spec Kit en su propia rama; consultar solo cambios sustantivos. Implementa de seguido las unidades de trabajo del bloque aprobado, escribe sus pruebas durante el desarrollo y ejecuta la batería de verificación al final del bloque, evitando repetir suites por tarea. No aplazar hooks, guardas de privacidad, precondiciones de seguridad ni mediciones necesarias para decidir una optimización condicional; si hay conflicto con las reglas, informa y solicita decisión. No marques [X] hasta verificar. Actualiza el pendiente de origen solo cuando se resuelva realmente. Al finalizar, deja la fase commiteada y el handoff validado con receptor Codex, estado verificación, SHA exacto, próxima auditoría autorizada, pruebas, métricas y bloqueos. No cierres ni integres sin auditoría y autorización del propietario. No uses datos reales ni optimices reduciendo precisión o seguridad. Detente al entregar el bloque; no encadenes cambios no aprobados.

## 7. Referencias de origen

- `specs/0096-auditoria-rendimiento/spec.md`: registro oficial P1–P28 y propuestas de rendimiento.
- `informe-final.md`, `evidencias/indice.md`, `evidencias/metodologia.md`, `audit.md` y `handoff.md` de 0096: mediciones, límites y bloqueo.
- `AGENTS.md`, `.specify/memory/constitution.md`, `.claude/rules/sdd.md`, `.claude/rules/git.md`, `.claude/rules/privacidad.md`, `.claude/rules/pasar-a-main.md`: autoridad del proceso.

Este documento de planificación publicado no certifica que las rutas nuevas existan, que las tareas se hayan ejecutado o que las metas sean alcanzables. Las aprobaciones, números de specs y rutas de implementación definitivas se registrarán en los artefactos de cada cambio.
