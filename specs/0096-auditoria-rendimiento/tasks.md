---
description: "Tareas propuestas — auditoría integral de rendimiento 0096"
---

# Tareas: Auditoría integral de rendimiento

**Entrada**: spec.md, plan.md, research.md, data-model.md y quickstart.md de esta carpeta.

**Estado**: en curso, ampliación de alcance y plan aprobados el 2026-12-11. T001–T039 históricamente verificadas. Siguiente tarea T043. T040–T042 reservadas al cierre final. Una sola batería global al terminar A–N. No datos reales; cambios de producción, API y esquema dentro de alcance aprobado y con garantías. Leer DECISIONES-DEFINITIVAS.md.



## A. Decisiones que solo puede tomar el propietario (2026-12-12)

**Para Claude:** ninguna de estas ocho decisiones se toma, se simula ni se «adelanta» sin una respuesta expresa del propietario. Hasta que responda, el pendiente afectado (Pn) **no se marca hecho**: se deja abierto y se registra como pendiente residual con su motivo (sin falsear estado, FR/SC y regla `sdd.md`). Ni cambiar el ruleset de GitHub ni instalar dependencias ni tocar roles de base de datos por cuenta propia. Cuando el propietario decida, se apunta aquí el sentido de la respuesta y la fecha.

| # | Decisión | Qué hay que decidir | Estado |
|---|---|---|---|
| A1 | **P20**: recálculo parcial | Mantener abierto o descartar. Se dejó abierto el 2026-12-12; se reevalúa con el perfil a escala. | abierta |
| A2 | **RLS** sin políticas ni `FORCE` | Arreglarlo exige cambiar roles o migraciones, con copia previa (`backend/app/cli/copia.py`). | pendiente de decisión |
| A3 | **Dependencias nuevas** | `coverage`, `hypothesis`, `mutmut`, `ruff`/`mypy` y `pip-audit`: cuáles se admiten. | pendiente de decisión |
| A4 | **Check requerido «CI / calidad obligatoria»** | Activarlo en el ruleset «Protección de main» (id 28921741). Acción administrativa del propietario en GitHub. | pendiente de decisión |
| A5 | **RPO/RTO y registro de migraciones** | Objetivos de recuperación y tabla `garmin.migraciones`. | pendiente de decisión |
| A6 | **`GET /dashboard`** | Retirarlo o conservarlo. | pendiente de decisión |
| A7 | **CSP y `X-Frame-Options`** | Si se añaden, y con qué política. | pendiente de decisión |
| A8 | **Revisión con lector de pantalla** | Revisión humana de accesibilidad; no la puede hacer un agente. | pendiente de decisión |

## Instrucciones históricas de la fase de auditoría T001–T039 (no repetir)

Las siguientes instrucciones y matrices conservan el procedimiento original de la línea base. Para T043 y siguientes prevalecen las instrucciones activas de la ampliación y las decisiones definitivas.

Estas fichas amplían las tareas aprobadas sin cambiar los 14 FR, 8 SC ni el alcance. Leer primero spec.md, plan.md, analysis.md y las reglas del repositorio. La aprobación no sustituye T001: no tocar código hasta verificar localmente recepción, hooks y Spec Kit. Las rutas nuevas son propuestas del plan; comprobar las existentes y documentar ajustes de ubicación sin cambiar comportamiento. No ejecutar comandos aún inexistentes como si funcionaran.

**Protocolo por tarea**

1. Elegir la primera tarea sin [X] con dependencias satisfechas; leer ficha y requisitos. Una sola tarea escritora a la vez. Los intervalos de dependencias son inclusivos.
2. Comprobar precondiciones y privacidad. Trabajar solo en archivos de prueba y documentación autorizados; no abrir .env, .garmin_tokens, data/, base real, ni Garmin real. No cambiar backend/app, frontend/src, contratos, índices ni configuración productiva. No introducir optimizaciones. No instalar nuevas dependencias sin justificar necesidad y obtener decisión si cambia el plan.
3. Ejecutar la comprobación específica y las pruebas relacionadas. Registrar en evidencias/verificacion.md: ID, commit de referencia, comandos realmente ejecutados (sin secretos ni rutas privadas), fecha, resultado/código, evidencia y limitaciones. Para mediciones conservar scenario_id, run_id, método, n y dispersión.
4. Si pasa: marcar únicamente esa tarea [X], registrar evidencia y commit tipo(0096): descripción, añadiendo archivos uno a uno. Las tareas de cierre T041–T042 se coordinan en el commit final conforme a las reglas. Si falla: mantener [ ], reproducir, corregir exclusivamente infraestructura de auditoría si está dentro del alcance y reejecutar. Un defecto de producto se registra como hallazgo, no se corrige ni se maquilla. Una medición con fallo esperado puede ser evidencia válida del escenario, pero no equivale a una prueba pasada.
5. Si faltan permisos, herramientas, aislamiento, datos sintéticos válidos o aprobación: registrar bloqueo y parar la parte afectada. Si un SC obligatorio no es verificable, no cerrar la spec sin decisión del propietario. No desactivar guardas ni hooks. Continuar otra tarea independiente solo si no comparte el bloqueo y las reglas lo permiten.

**Reanudación**: leer git status, rama, HEAD, log de rama, aprobaciones, tareas [X] y evidencias. No repetir trabajo verificado sin motivo ni alterar cambios ajenos. Registrar última tarea/commit, siguiente tarea habilitada y bloqueos; handoff conforme a AGENTS.md cuando cambia el agente. No guardar conversaciones ni secretos como memoria del proyecto.

**Comandos base (M3)**: ejecutar desde raíz, PowerShell, con el intérprete .venv del proyecto. Los módulos de auditoría nuevos son futuros; tras crearlos, probar con `.\.venv\Scripts\python.exe -m unittest backend.tests.performance.auditoria.test_aislamiento` (análogamente test_fixtures, test_medidas, test_cache), ajustando PYTHONPATH según el mecanismo de pruebas existente. CLI propuesta: `.\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil smoke` y perfiles base/completo documentados en quickstart. Confirmar opciones con --help antes de ejecutar. Nunca suplir un módulo ausente con una ejecución ficticia.

Pruebas existentes verificadas en package.json: `npm --prefix frontend run api:check`, `typecheck`, `lint`, `format:check`, `test`, `build`, `test:e2e` (cada script con el mismo prefijo). Python: `.\.venv\Scripts\python.exe comprobar.py ci`, y subcomandos coherencia, topologia, contrato, reglas, retirado, specs, docs, git según aplicabilidad. Inspeccionar previamente si leen datos reales; no ejecutar un comando inseguro. No usar Python global, npm format que reescriba archivos ajenos ni sincronizar Garmin. Códigos, recuentos, skip y razones en evidencias/verificacion.md.

**Puertas de fase**: F1: T001–T003 verificados, inventario/metodología; F2: T004–T010 verificados, guardas positivas/negativas y smoke; F3: arranque repetible; F4: API/SQL con caché; F5: ambas matrices web; F6: cinco tamaños y Garmin simulado; F7: informe y backlog trazables; F8: regresión, privacidad, docs, auditoría independiente y aprobación final. Si una puerta falla, no iniciar la fase dependiente. Todos los criterios específicos se verifican antes de marcar [X].

## Fase 1: Preparación

- [X] T001 Confirmar copia limpia, rama, HEAD, hooks, spec y plan aprobados; completar flujo local de Spec Kit y validar handoff si corresponde (AGENTS.md).

  - **Dependencias:** —.
  - **Acciones:** Leer constitución, AGENTS.md, reglas sdd/git/privacidad/pasar-a-main y CLAUDE.md; comprobar estado y rama, historial, ambas aprobaciones y core.hooksPath. Confirmar que el flujo local reconoce la spec 0096 sin recrear rama ni sobrescribir documentos. Si hace falta handoff, generarlo con la copia real y validarlo.
  - **Entregable:** Registro de recepción y comprobaciones en evidencias/verificacion.md; handoff válido si aplica.
  - **Verificación y cierre:** git status; git branch --show-current; git log --oneline origin/main..; git config --get core.hooksPath; comprobar existencia de .githooks/{pre-commit,commit-msg,pre-push}; ejecutar las comprobaciones locales de Spec Kit según las skills instaladas; comprobar.py transferencia si corresponde. Todo conforme antes de editar. Si hay discrepancias, detenerse.

- [X] T002 Inventariar operaciones y puntos de medición de backend/app/api/, backend/app/services/, backend/app/repositories/, frontend/src/ y harness existentes; documentar en research.md. (FR-002, FR-010)

  - **Dependencias:** T001.
  - **Acciones:** Leer OpenAPI versionado, router, caché, repositorios, servicios, CLI, tabs.ts, e2e y harness existentes; inventariar rutas, acciones, condiciones de éxito y límites de observabilidad. Confirmar nombres de archivos citados en research.md; corregir referencias que no existan sin alterar alcance.
  - **Entregable:** research.md con inventario método/ruta, fase, modo, escenario y archivo fuente; cruce con matrices M1/M2.
  - **Verificación y cierre:** Comparar inventario con docs/openapi-v1.json y frontend/src/app/tabs.ts: todas las lecturas y diez pestañas representadas; discrepancias explicadas; ningún acceso a datos reales.

- [X] T003 Definir matriz, entorno, fecha, escenarios, método de percentiles, timeouts, orden y repetición en plan.md/evidencias/metodologia.md; no comparar entornos distintos. (FR-001, FR-009)

  - **Dependencias:** T002.
  - **Acciones:** Fijar perfiles, condiciones de repetición, reloj, warm-up, muestras, criterio de fin, unidades, presupuesto de timeout y definición de caché por escenario. Registrar entorno sin hostname, identidad ni rutas privadas. Separar escenario histórico y actual.
  - **Entregable:** evidencias/metodologia.md, matriz identificada por scenario_id y criterios de comparabilidad; plan solo si requiere precisión sin cambiar aprobación.
  - **Verificación y cierre:** Revisar cada métrica y escenario contra FR-001/009, data-model.md y plan.md; todo tiene unidad, muestra, método y timeout; si modifica alcance aprobado, pedir aprobación.


## Fase 2: Base común (bloquea historias)

- [X] T004 Implementar guardas fail-closed y supervisor de BD efímera en backend/tests/performance/auditoria/aislamiento.py, reutilizando backend/tests/integration/pg_efimero.py; verificar identidad, puerto, credenciales sintéticas explícitas y sin fallback. (FR-004, FR-013)

  - **Dependencias:** T001–T003.
  - **Acciones:** Crear supervisor de prueba que arranque únicamente clúster temporal propio, puerto distinto de 5432, usuario de prueba y marcador aleatorio de instancia; validar marcador con conexión de bootstrap solo al puerto del proceso propio, antes de importar app. Construir entorno explícito sin variables heredadas de conexión/tokens; impedir lectura de .env y fallback. Denegar red externa en procesos de medición; controlar puertos y procesos propios, incluso ante excepción.
  - **Entregable:** aislamiento.py, API de contexto de instancia efímera y limpieza; reutilizar pg_efimero.py solo en cuanto cumpla guardas.
  - **Verificación y cierre:** Pruebas T005 obligatorias antes de usarlo con otras tareas; prueba de conexión a instancia temporal, cierre y eliminación de temporales; verificar que nunca usa puerto 5432 ni arranca procesos externos sin guardas.

- [X] T005 Probar guardas con configuración ausente, real simulada, host externo, marcador incorrecto, puertos ocupados y errores de limpieza en backend/tests/performance/auditoria/test_aislamiento.py; no leer ni usar configuración real. (FR-013, FR-014)

  - **Dependencias:** T004.
  - **Acciones:** Simular configuración ausente, URL real ficticia, puerto incorrecto/ocupado, marcador ajeno, host remoto, intento de salida de red, lectura de secretos, fallo de arranque y excepción durante ejecución. Usar espías para demostrar que no se intenta conectar/importar/leer antes de validar; no usar secretos reales.
  - **Entregable:** test_aislamiento.py con positivos y negativos, registro de procesos y limpieza comprobables.
  - **Verificación y cierre:** Ejecutar unittest del módulo test_aislamiento; verificar que los negativos abortan sin acceso a BD ajena ni red, y solo se limpian recursos propios. Si falla un negativo, bloquear todas las tareas conectadas.

- [X] T006 Construir generador determinista y cardinalidades de cinco escenarios en backend/tests/performance/auditoria/fixtures.py; reutilizar fixtures existentes, semilla y fecha explícitas. (FR-007)

  - **Dependencias:** T004–T005.
  - **Acciones:** Generar por semilla y fecha explícitas las cinco cardinalidades. Reutilizar entradas sintéticas existentes; representar distintos tipos, duraciones, vueltas/detalles y datos diarios/plan/peso/notas/comidas coherentes. Usar usuarios inventados y generar manifiesto de tablas; reset y ANALYZE fuera del cronómetro.
  - **Entregable:** fixtures.py; manifest de semilla, fecha, cardinalidades, distribución y hash canónico.
  - **Verificación y cierre:** Preparar datos pequeño y extremo en instancia aislada; T007 verifica los cinco tamaños, relaciones y determinismo. No guardar datos personales ni volcado real.

- [X] T007 Verificar coherencia, determinismo, hash y tamaños en backend/tests/performance/auditoria/test_fixtures.py. (FR-007)

  - **Dependencias:** T006.
  - **Acciones:** Probar semilla repetida y distinta, fecha, exactitud de cardinalidad, referencias y coherencia de detalles, usuario activo/segundo usuario, vacíos y opcionales. Validar que el fixture es representativo y no usa fuentes externas.
  - **Entregable:** test_fixtures.py, manifiestos de los cinco tamaños.
  - **Verificación y cierre:** Ejecutar unittest test_fixtures; mismo input produce mismo hash, tamaños exactos y relaciones válidas. Comprobar que los cinco tamaños pueden prepararse; fallo documentado y no sustituir por datos reales.

- [X] T008 Crear formato JSON, recogida monotónica/CPU, estadísticas y comparabilidad en backend/tests/performance/auditoria/medidas.py; no almacenar datos privados. (FR-001, FR-009)

  - **Dependencias:** T003.
  - **Acciones:** Implementar medidas con perf_counter/CPU monotónicos, JSON UTF-8 y versionado, estados éxito/fallo/timeout/no aplicable, percentiles nearest-rank, IQR y control de equivalencia. Conservar n intentado/exitoso y unidad; separar resultados de diagnóstico.
  - **Entregable:** medidas.py y contrato interno de evidencia conforme a data-model.md.
  - **Verificación y cierre:** T009 valida cálculo con vectores conocidos; no p95 si n menor de 20 ni p99 si n menor de 200; no inventar RSS/CPU ni convertir ausencia en cero.

- [X] T009 Probar estadística y esquema: muestras insuficientes, fallo/timeout, unidades, cero, resultados no comparables y sanitización en backend/tests/performance/auditoria/test_medidas.py. (FR-009, FR-014)

  - **Dependencias:** T008.
  - **Acciones:** Probar 0/1/5/20/50/200 muestras, empates, outliers, ceros, NaN/infinito, fallos/timeouts, unidades, configuración distinta y sanitización. Comprobar que un conjunto sin éxito no produce percentiles engañosos.
  - **Entregable:** test_medidas.py; validación del formato JSON y comparaciones.
  - **Verificación y cierre:** Ejecutar unittest test_medidas; percentiles conocidos, rechazos correctos, sin secretos ni rutas privadas en evidencia; fallo implica corregir el harness, no alterar límites a conveniencia.

- [X] T010 Implementar CLI/supervisor de perfiles smoke, base y completo en backend/tests/performance/auditoria/__main__.py, selección de capa, escenario y salida, registro de versiones y limpieza. (FR-001, FR-002, FR-013)

  - **Dependencias:** T005,T007,T009.
  - **Acciones:** Crear entrypoint argparse y perfiles smoke/base/completo con --semilla, --salida y selección de capa/escenario; validar argumentos antes de arrancar; integrar guardas, metadatos, límites, resumen y limpieza. Los perfiles no implementados deben informar explícitamente que faltan, nunca simular éxito.
  - **Entregable:** __main__.py y ayuda CLI; smoke de infraestructura aislada y comandos documentados.
  - **Verificación y cierre:** Ejecutar --help y --perfil smoke; comprobar códigos de salida para argumento inválido, fallo y éxito; no avanzar si fallan T005/T007/T009. Al incorporar nuevos escenarios, conectar sus perfiles al supervisor.


**Punto de control**: smoke y guardas verificados antes de cualquier medición conectada.

## Fase 3: Historia 1 — Línea base reproducible (P1)

- [X] T011 [US1] Instrumentar externamente arranque del lanzador real o sus fases verificables en backend/tests/performance/auditoria/arranque.py; abortar si 5180/5182 ocupados, separar montaje, servicios, HTTP válido y primer contenido visible. (FR-003)

  - **Dependencias:** T010.
  - **Acciones:** Medir desde supervisor externo fases del lanzador: montaje/compilación si aplica, inicio de web/API, readiness con respuesta válida, primer dashboard y primer contenido visible. Usar procesos propios; para flujo de puertos fijos verificar ambos libres y aislar entorno antes de arrancar. No lanzar un dashboard abierto.
  - **Entregable:** arranque.py y marcadores de tiempos/condiciones de fin; variante de reapertura identificada.
  - **Verificación y cierre:** Probar con puertos libres y ocupados mediante dobles; solo mide procesos propios, timeouts acotados, sin reutilizar aplicación del usuario. Si no puede garantizarse aislamiento, abortar el escenario y elevar bloqueo.

- [X] T012 [US1] Medir ejecución en frío y reapertura caliente con datos sintéticos, sin modificar caché del SO; repetir selección equivalente; guardar evidencias/arranque.json. (FR-001, FR-003, FR-009; SC-001)

  - **Dependencias:** T011.
  - **Acciones:** Ejecutar arranque frío de procesos y reapertura caliente con fixture estable de 500 actividades; registrar 5–10 repeticiones por escenario y segunda sesión comparable. Separar instalación, montaje, disponibilidad API y contenido, sin borrar caché del SO.
  - **Entregable:** evidencias/arranque.json, entorno y comparación de sesiones.
  - **Verificación y cierre:** Validar JSON, duración por fase no negativa, readiness semántica y n; explicar diferencias entre repeticiones, no presentar DCL como contenido visible ni percentiles altos con muestra insuficiente.

- [X] T013 [US1] Documentar comandos, versiones y reproducción en quickstart.md y evidencias/metodologia.md, incluyendo exclusiones. (FR-001, FR-009; SC-001)

  - **Dependencias:** T012.
  - **Acciones:** Sustituir ejemplos de quickstart por comandos comprobados cuando existan; documentar prerrequisitos, ejecución desde raíz, puertos, perfil, escenario, repetición y salida. Incluir qué está todavía pendiente.
  - **Entregable:** quickstart.md y evidencias/metodologia.md; referencia al run de arranque.
  - **Verificación y cierre:** Otra ejecución del escenario elegido con el comando documentado produce JSON válido y condiciones comparables o razón registrada. No afirmar reproducción de escenarios que aún no existen.


**Prueba independiente**: dos ejecuciones equivalentes de arranque con evidencia comparable y fases separadas.

## Fase 4: Historia 2 — PostgreSQL y backend (P1)

- [X] T014 [US2] Medir ASGI y HTTP conectado de inventario de lecturas OpenAPI y escrituras aisladas representativas en backend/tests/performance/auditoria/api.py; estados, tamaños, tiempos y recursos. Reutilizar test_local_latency.py. (FR-005)

  - **Dependencias:** T010,T002.
  - **Acciones:** Implementar inventario de M1 con ASGI directo y HTTP real sobre base efímera; usar cabeceras requeridas y aserción semántica del cuerpo, no solo status. Escrituras representativas con payloads sintéticos válidos, reset controlado y aislamiento; sincronización queda en US4.
  - **Entregable:** api.py; matriz de operaciones, estado, tamaño de cuerpo, latencia, CPU/RSS cuando observable y recuento de fallos.
  - **Verificación y cierre:** Ejecutar perfil API sobre 500 actividades; cada lectura inventariada tiene resultado o no aplicabilidad justificada, no se confunden ASGI y HTTP. Probar errores previstos y confirmar mutaciones solo sintéticas.

- [X] T015 [US2] Instrumentar consultas, filas, volumen y planes SELECT EXPLAIN ANALYZE BUFFERS en backend/tests/performance/auditoria/sql.py sobre instancia sintética; no confundir tiempo de servidor con ida/vuelta. (FR-004)

  - **Dependencias:** T014.
  - **Acciones:** Instrumentar llamadas a pg8000 y repositorios desde código de prueba: huella de consulta normalizada, cantidad, duración ida/vuelta y filas, volumen estimado con método. Obtener EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) únicamente para SELECT relevantes de la base propia, separados de línea base. No inferir necesidad de índice solo por seq scan.
  - **Entregable:** sql.py; planes sanitizados y métricas por operación/consulta; registro de cobertura del instrumento.
  - **Verificación y cierre:** Probar consulta conocida, contador, filas, tiempo y exclusión de escrituras de EXPLAIN; comprobar aislamiento antes de explicar. Plan y resultado de medición vinculados, sin tocar esquema/índices/SQL productivo.

- [X] T016 [US2] Medir leer_todo, huella SQL, escaneo de código, caché, proyección de vistas, serialización, CPU y RSS en backend/tests/performance/auditoria/perfiles.py; perfilado separado de base. (FR-005, FR-010)

  - **Dependencias:** T014,T015.
  - **Acciones:** Perfilar leer_todo, huella de datos, escaneo de código, caché, composición de dashboard, vistas y serialización con wrappers de prueba o cProfile/tracemalloc; medir CPU y RSS con método explícito. Registrar tiempos inclusivos/exclusivos y sobrecoste del perfilador; no sumar intervalos solapados.
  - **Entregable:** perfiles.py y salida diagnóstica separada de mediciones sin instrumentación.
  - **Verificación y cierre:** Ejecutar misma operación con y sin perfilador; registrar overhead, métricas no observables y causa. Si medir exige editar backend/app, parar y pedir revisión de alcance.

- [X] T017 [US2] Verificar frío/caliente 200/304, fresco, invalidación, cambio de fecha, cambios sintéticos y concurrencia en backend/tests/performance/auditoria/test_cache.py; defectos documentados sin corregir en esta spec. (FR-005, FR-010, FR-013)

  - **Dependencias:** T014,T016.
  - **Acciones:** Crear casos de caché nueva, hit 200, If-None-Match 304 de dashboard, fresco, cambio de fecha, insertar/actualizar/borrar datos sintéticos y solicitudes concurrentes. Afirmar contenido/ETag según contrato y ausencia de obsolescencia; un defecto descubierto se reproduce y registra, no se arregla aquí.
  - **Entregable:** test_cache.py, resultados y reproducciones de discrepancias.
  - **Verificación y cierre:** Ejecutar unittest test_cache; comprobar que los resultados distinguen fallo de producto de fallo de harness; no exigir 304 en vistas. Si defecto impide interpretar una medida, señalarla como no válida, no ocultar el fallo.

- [X] T018 [US2] Ejecutar matriz normal de backend y SQL, incluyendo base vacía y no disponible simuladas; escribir evidencias/backend.json, evidencias/sql.json y planes sintéticos sanitizados. (FR-004, FR-005, FR-009; SC-002)

  - **Dependencias:** T014–T017.
  - **Acciones:** Ejecutar matriz M1, frío/caliente, vacío, opcionales ausentes y base no disponible simulada sin fallback; recoger 50 muestras de operaciones rápidas clave, separar planes y perfiles, repetir selección.
  - **Entregable:** evidencias/backend.json, sql.json y planes sintéticos sanitizados.
  - **Verificación y cierre:** Validar cada operación, n, unidades, tiempos de SQL/HTTP, recuento y semántica de caché. Los fallos tienen categoría y reproducción. SC-002 trazable; no presentar CPU del cliente como CPU del servidor.


**Prueba independiente**: ejecutar solo perfil API/SQL y comprobar desglose y semántica de caché.

## Fase 5: Historia 3 — Frontend (P1)

- [X] T019 [US3] Revisar frontend/tests/performance/benchmark.cjs y frontend/tests/lib/navegador.cjs, reutilizar instrumentación y conservar compatibilidad de referencia. (FR-002)

  - **Dependencias:** T002,T010.
  - **Acciones:** Leer benchmark.cjs, navegador.cjs, tests e2e y fixture server; registrar perfil histórico 375×812 CPU×4, 5 muestras y condiciones de fin. Identificar helpers reutilizables; conservar interfaz/comandos históricos o documentar incompatibilidad justificada.
  - **Entregable:** research.md actualizado y diseño de reutilización en frontend/tests/performance/; sin duplicar navegador innecesariamente.
  - **Verificación y cierre:** Revisar comando histórico y su metodología; confirmar qué puede compararse antes de reutilizar. No tomar 0094 como medición actual.

- [X] T020 [US3] Preparar modo fixture/conectado a instancia sintética verificada y perfil temporal sin red externa en frontend/tests/performance/auditoria.cjs y supervisor de prueba; no apuntar al dashboard abierto. (FR-006, FR-013)

  - **Dependencias:** T019,T005.
  - **Acciones:** Crear modo fixture y conectado con perfil temporal, puertos propios y origen permitido de test; verificar identidad de instancia sintética antes de abrir navegador, restringir solicitudes a loopback autorizado y bloquear salida de red; no cambiar defensas API ni configuración productiva.
  - **Entregable:** frontend/tests/performance/auditoria.cjs y adaptación del supervisor; fixtures separados de conexión real sintética.
  - **Verificación y cierre:** Probar ambos modos y rechazos ante servidor ajeno/puerto ocupado/intento de red externa. Confirmar que navegador no reutiliza perfil ni servicio del usuario; bloquear T021–T024 si falla.

- [X] T021 [US3] Medir diez pestañas, tres viewports y dos temas, carga útil, navegación e interacciones; condiciones de fin por UI, no sleeps fijos; gráficas, filtro y detalle donde apliquen. (FR-006)

  - **Dependencias:** T020.
  - **Acciones:** Implementar matriz M2 con diez pestañas × tres viewports × dos temas, carga inicial/directa y navegación desde Hoy, interacciones representativas. Definir selector/estado visible comprobado para cada final; medir evento real hasta resultado pintado sin sleeps como criterio de éxito. Usar timeout por operación.
  - **Entregable:** auditoria.cjs con escenarios identificados, condiciones de final y marca de no aplicabilidad.
  - **Verificación y cierre:** Ejecutar selección de cada pestaña y verificar que mide contenido válido, no skeleton ni error; verificar filtro/detalle, gráficas aplicables, y reset entre muestras. No inventar interacción inexistente.

- [X] T022 [US3] Añadir mediciones de bundle/bytes, peticiones, LCP/CLS, latencia sintética, DOM y memoria, con CPU ×1/×4 separados; registrar métricas no disponibles. (FR-006, FR-009)

  - **Dependencias:** T021.
  - **Acciones:** Recoger bytes transferidos, peticiones, bundle bruto/comprimido con método declarado, LCP/CLS en navegación inicial, latencia sintética, DOM y memoria. Mantener CPU×1 y ×4 en perfiles separados; recoger errores y límites de observabilidad.
  - **Entregable:** auditoria.cjs y esquema de métricas web; reporte de bundle sin cambiar configuración build.
  - **Verificación y cierre:** Verificar unidades y fuente CDP/PerformanceObserver, evitar contar doble respuestas y no llamar INP de campo a latencia sintética. Medir memoria con alcance y GC explícitos; validar no disponible con razón.

- [X] T023 [US3] Validar harness con fixtures, errores, ausencia de datos y desconexión simulada; probar consistencia de resultados y que el producto no cambia. (FR-006, FR-013)

  - **Dependencias:** T020–T022.
  - **Acciones:** Probar fixtures, estado vacío, desconexión de API simulada, campos opcionales, timeout y error de interfaz; comprobar que la condición de fin no confunde error con éxito. Validar limpieza y ausencia de cambios en app.
  - **Entregable:** Pruebas del harness en frontend/tests/performance/ y resultados smoke.
  - **Verificación y cierre:** Ejecutar pruebas del harness con modos representativos, caso negativo y esquema de salida. Verificar diff restringido y red aislada. Fallo de harness bloquea mediciones; defecto de producto se registra.

- [X] T024 [US3] Ejecutar matriz frontend, repetir escenarios clave y guardar evidencias/frontend-fixtures.json, evidencias/frontend-conectado.json; comparar perfil histórico equivalente o justificar no comparabilidad. (FR-006, FR-009; SC-003)

  - **Dependencias:** T023.
  - **Acciones:** Ejecutar 60 combinaciones por modo en matriz M2 (120 combinaciones mínimas), perfiles CPU separados conforme a plan, 10 muestras iniciales por combinación y ampliar según variabilidad. Repetir selección, guardar fallos, medir filtro/detalle y carga con datos. Comparar perfil histórico solo si equivalente.
  - **Entregable:** evidencias/frontend-fixtures.json, frontend-conectado.json y comparación de perfil histórico.
  - **Verificación y cierre:** Validar cobertura de combinaciones y escenarios aplicables, n, dispersión, modo, tema y viewport. No sustituir connected por fixture ni móvil emulado por físico. SC-003 trazable.


**Prueba independiente**: perfil web en ambos modos con resultados o no aplicabilidad por combinación.

## Fase 6: Historia 4 — Escala y sincronización (P2)

- [X] T025 [US4] Orquestar cinco tamaños en backend/tests/performance/auditoria/escala.py, reutilizando mediciones API/SQL y web representativas, reset aislado por tamaño y ANALYZE fuera de muestra. (FR-007)

  - **Dependencias:** T018,T024.
  - **Acciones:** Orquestar tamaños 100/500/2500/5000/20000, recrear base y fixture por tamaño, ANALYZE y preparación fuera de cronómetro. Reutilizar API/SQL y web representativos, no cambiar hardware/configuración. Medir dashboard frío/hit/304, vistas, comparación, listado/filtrado/detalle y carga visible.
  - **Entregable:** escala.py y matriz de cardinalidad, escenario y perfil; timeouts explícitos.
  - **Verificación y cierre:** Probar tamaños extremos con smoke seguro, verificar cardinalidad y que las operaciones reutilizan el mismo método. Si timeout, registrar límite reproducible sin reducir silenciosamente volumen.

- [X] T026 [US4] Ejecutar matriz de escala y conservar evidencias/escala.json, incluidos límites reproducibles, tiempo, tamaño, CPU y memoria. (FR-007, FR-009; SC-004)

  - **Dependencias:** T025.
  - **Acciones:** Ejecutar cinco tamaños en condiciones equivalentes; registrar tiempo, CPU, RSS, tamaños, consultas y límites; repetir selección de tamaños. Analizar tendencia sin extrapolar como garantía.
  - **Entregable:** evidencias/escala.json y curva/tablas de crecimiento en informe.
  - **Verificación y cierre:** Verificar cinco tamaños y métricas por operación; errores/timeouts con volumen y reproducción. No ocultar extremo ni declarar crecimiento lineal sin evidencia. SC-004 trazable.

- [X] T027 [US4] Reutilizar Garmin falso de backend/tests/integration/test_sync.py en backend/tests/performance/auditoria/sync.py; bloquear red y módulos reales antes de importación; modelar latencias/fallos, conservar pausas para perfil representativo. (FR-008, FR-013)

  - **Dependencias:** T005,T010.
  - **Acciones:** Extender GarminFalso de test_sync.py en entorno aislado con respuestas deterministas, latencia programada, fallo y timeout; sustituir módulo antes de importación de CLI, usar tokens ficticios temporales, bloquear red. Distinguir perfil funcional acelerado (sleep parcheado) de representativo con pausas vigentes.
  - **Entregable:** sync.py y doble de prueba con contadores, latencias, fases, escrituras y modo.
  - **Verificación y cierre:** Probar llamadas permitidas, rechazo de cualquier red/módulo real y ausencia de escrituras en Garmin; medir pausas por separado. No tocar política de sync ni reintentos productivos.

- [X] T028 [US4] Verificar primera carga, incremental, repetición, fallo transitorio, timeout y concurrencia; separar perfil acelerado; comprobar conteos y estado sin tocar política sync. (FR-008, FR-013)

  - **Dependencias:** T027.
  - **Acciones:** Probar primera descarga, incremental, repetición sin duplicar, fallo transitorio con recuperación existente o fallo declarado, timeout y concurrencia representativa. Afirmar filas y llamadas, recuperación y serialización según comportamiento actual; no presuponer reintento automático.
  - **Entregable:** Pruebas sintéticas de sync en backend/tests/performance/auditoria/ y evidencias de estados.
  - **Verificación y cierre:** Ejecutar pruebas del harness sync; confirmar aislamiento, idempotencia observada y resultados esperados o defecto reproducible; fallo de guardas bloquea T029.

- [X] T029 [US4] Medir y publicar evidencias/sync.json, separando tiempos externos simulados y procesamiento local. (FR-008, FR-009; SC-005)

  - **Dependencias:** T028.
  - **Acciones:** Medir fases de sync y detalles, llamadas, escrituras y demoras; ejecutar perfil representativo conservando pausas, 5–10 repeticiones si viable según plan y perfil acelerado separado. Registrar fallos y timeouts.
  - **Entregable:** evidencias/sync.json; tiempo externo simulado, pausas, tiempo local e incertidumbre.
  - **Verificación y cierre:** Validar suma/solapamiento de fases, n, unidades y recuentos, cero contacto con Garmin real. No usar demora simulada como tiempo real de Garmin. SC-005 trazable.


**Prueba independiente**: perfil escala y sincronización por separado con BD y Garmin sintéticos.

## Fase 7: Historia 5 — Informe y prioridades (P2)

- [X] T030 [US5] Consolidar línea base y matriz; comprobar integridad, comparabilidad, muestras y exclusiones; repetir selección si no se ha hecho. (FR-001, FR-009; SC-001)

  - **Dependencias:** T012,T018,T024,T026,T029.
  - **Acciones:** Consolidar runs y catálogo de evidencias; validar formato, hash/commit, cobertura M1/M2, cinco tamaños, modo y n; detectar duplicados o escenarios ausentes. Repetir selección equivalente de las capas clave.
  - **Entregable:** Índice de evidencias y comparación de sesiones en evidencias/; matriz de cobertura con pendientes.
  - **Verificación y cierre:** Revisar que cada resultado puede reproducirse y que diferencias de entorno no se comparan como mejoras. Si faltan mediciones obligatorias, repetir o declarar bloqueo de SC correspondiente; no dar SC-001 por hecho sin repetición.

- [X] T031 [US5] Contrastar cada hipótesis de research.md y FR-010, distinguir confirmadas, descartadas y no concluyentes en informe-final.md. (FR-010, FR-012; SC-006)

  - **Dependencias:** T030.
  - **Acciones:** Clasificar todas las hipótesis FR-010: leer_todo, huella SQL/código, caché, vistas, payload, filtro/renderizado. Por cada una, evidencia, fase, contribución y variabilidad, hipótesis confirmada/descartada/no concluyente y limitaciones.
  - **Entregable:** informe-final.md con tabla de hallazgos, scenario_id y referencias de evidencia.
  - **Verificación y cierre:** Cada conclusión enlaza un run y métrica; no afirmar causalidad sin aislamiento ni confundir síntomas con causa. Ninguna mejora se presenta implementada.

- [X] T032 [US5] Proponer presupuestos por escenario, perfil, estadístico y margen basado en variación; justificar objetivos no alcanzados y evitar gates absolutos en CI. (FR-011; SC-006)

  - **Dependencias:** T031.
  - **Acciones:** Definir presupuestos por perfil/volumen/estadístico/recursos desde línea base y variación; contrastar referencias 50/500/800/50/100 ms, justificar márgenes y diferencias. Proponer criterio de regresión futura estable sin activar gate temporal.
  - **Entregable:** informe-final.md, tabla de presupuesto, valor base y umbral propuesto.
  - **Verificación y cierre:** Cada objetivo tiene unidad, escenario, entorno, n y fundamento. Distinguir propuesta de requisito y p50 de p95; no inventar valores sin muestras. SC-006.

- [X] T033 [US5] Priorizar cambios futuros por impacto medido, esfuerzo, riesgo, dependencia y verificación; mantener P1–P9 abiertos y declarar qué no se midió. (FR-012, FR-014; SC-006)

  - **Dependencias:** T031,T032.
  - **Acciones:** Ordenar mejoras según coste medido, esfuerzo, riesgo, dependencia y prueba futura; mapear a 0096/P1–P9 o nuevo ID único. Mantener pendientes no resueltos; registrar ideas no concluyentes y qué no se midió.
  - **Entregable:** informe-final.md y tabla de pendientes de spec.md actualizada si aparecen nuevos hallazgos.
  - **Verificación y cierre:** Cada propuesta cita evidencia o declara hipótesis, no marca como hecha una optimización no realizada. No reservar numeración futura ni ampliar el alcance; revisión del propietario para cambios.


**Prueba independiente**: reproducir selección desde informe y verificar correspondencia con evidencia.

## Fase 8: Registro y cierre (fija)

- [X] T034 Ejecutar comprobar.py coherencia con fixtures y comprobaciones aplicables (topologia, contrato, reglas, retirado, git, etc.); registrar resultados, exclusiones y motivo; sin base real. (FR-014; SC-007)

  - **Dependencias:** T033.
  - **Acciones:** Inspeccionar cada comprobación antes de ejecutarla para impedir acceso a BD/archivos reales; usar entorno sintético cuando admita. Ejecutar coherencia y controles aplicables de topología, contrato, reglas, retirado, git, etc.; registrar códigos y exclusiones justificadas.
  - **Entregable:** evidencias/verificacion.md con comando exacto, estado, fecha, código y motivo de skip.
  - **Verificación y cierre:** Ejecutar .venv/Scripts/python.exe comprobar.py con subcomandos existentes; confirmar semántica/privacidad previa. Si una comprobación exige datos reales, no lanzarla: documentar bloqueo y alternativa sintética. No afirmar OK de omitidas.

- [X] T035 Ejecutar comprobar.py ci y frontend api:check, tipos, lint, formato, Vitest, build y Playwright/axe; comprobar PostgreSQL efímero disponible, no considerar skip como éxito de integración. (FR-014; SC-007)

  - **Dependencias:** T034.
  - **Acciones:** Ejecutar suite CI y scripts reales de M3 en entorno aislado, con dependencias fijadas y PostgreSQL efímero disponible; revisar pruebas unitarias, integración, contratos, golden y e2e/axe. Revisar reporte y clasificar fallos.
  - **Entregable:** evidencias/verificacion.md con recuentos, skips y códigos, sin logs privados.
  - **Verificación y cierre:** comprobar.py ci y npm scripts M3; no considerar skip de integración como éxito ni maquillar prueba roja. Corregir harness si es suyo; si defecto de producción, registrar y pedir decisión sin modificar producción.

- [X] T036 Revisar diez pestañas en navegador sintético, escritorio y 375 px, ambos temas, consola y scroll horizontal; documentar que no se abrió dashboard real. (FR-013, FR-014; SC-007)

  - **Dependencias:** T035.
  - **Acciones:** Revisar las diez pestañas del frontend compilado conectado a fixtures/BD sintética en escritorio y 375 px y ambos temas, contenido válido, navegación, consola y scroll horizontal. Reutilizar Playwright/e2e; revisión manual local cuando corresponda.
  - **Entregable:** evidencias/verificacion.md, matriz de revisión y capturas sintéticas solo si útiles y sanitizadas.
  - **Verificación y cierre:** Confirmar 10×2×2 combinaciones o limitación real; cero errores no esperados y sin scroll horizontal o defecto registrado. No abrir dashboard real; no dar revisión manual por hecha si solo fue automatizada.

- [X] T037 Verificar diff sin cambios productivos, OpenAPI intacto, evidencias sintéticas sin secretos, ausencia de red y cierre de procesos propios. (FR-013, FR-014; SC-007, SC-008)

  - **Dependencias:** T035,T036.
  - **Acciones:** Revisar git diff origin/main..., archivos modificados, OpenAPI versionado, cambios en esquema/configuración y dependencias, evidencia y logs. Confirmar sin cambios de producción, sin datos privados ni red, recursos propios cerrados. Verificar que pruebas de guardas siguen verdes.
  - **Entregable:** evidencias/verificacion.md con lista de paths, verificación de privacidad, contrato y limpieza.
  - **Verificación y cierre:** git diff --name-status origin/main...; git diff --check; revisar solo archivos del cambio y ejecutar guardas. Si detecta secreto o cambio productivo, parar publicación y resolver conforme a reglas sin comandos destructivos.

- [X] T038 Actualizar ARQUITECTURA.md y README si cambia uso de pruebas; CHANGELOG.md con spec, ficheros y resultados; actualizar docs/criterios.md (FR y SC con evidencias), docs/fuente/historial.json y regenerar docs/ingenieria-inversa.html con docs/generar.py. (FR-014)

  - **Dependencias:** T037.
  - **Acciones:** Registrar cambios reales en ARQUITECTURA.md, README si cambia uso, CHANGELOG.md, docs/fuente/historial.json y criterios según regla. Generar documentación por mecanismo oficial, no editar a mano HTML generado. Mantener evidencia de FR/SC sin declarar hechos pendientes.
  - **Entregable:** Documentación actualizada conforme a implementación verificada y cierre provisional.
  - **Verificación y cierre:** Ejecutar .venv/Scripts/python.exe docs/generar.py siguiendo mecanismo de fuente; comprobar docs y specs según estado actual. No anticipar cierre antes de auditoría.

- [X] T039 Revisar pendientes; no marcar resueltos P1–P9 ni el pendiente P1 de la spec 0085 (sigue abierto). Validar comprobar.py specs, docs y git conforme al estado real. (FR-014)

  - **Dependencias:** T038.
  - **Acciones:** Revisar tabla de pendientes y referencias cruzadas; mantener P1–P9 y 0085/P1 sin cerrar. Asegurar cada SC/FR trazable a evidencia y tarea; identificar cualquier discrepancia pendiente de auditoría.
  - **Entregable:** spec.md, evidencias/verificacion.md y registro de pendientes.
  - **Verificación y cierre:** Ejecutar comprobar.py specs, docs y git según estado real; confirmar estados coherentes y sin pendientes resueltos falsamente. No modificar otras specs salvo referencia exigida por resolución real.


## Ampliación aprobada — A–N, ejecución activa desde T043

**Autoridad:** [decisiones definitivas](planificacion-futura/DECISIONES-DEFINITIVAS.md), spec y plan activos. T001–T039 son la línea base histórica ya verificada; no repetir sus suites ni mediciones. Las instrucciones históricas previas a esta ampliación se aplicaban a esa fase y no prohíben el nuevo alcance. T040–T042 se reservan al cierre final y se mantienen al final de la secuencia (no se renumeran). Las 224 tareas candidatas se consolidan sin perder sus 112 unidades: 14 preparaciones, 14 puntos de control, una recepción, ocho tareas globales y las tres históricas de cierre. Los IDs antiguos por bloque son referencias de origen; las tareas T043–T191 son los IDs activos. Los ocho pasos comunes de cada paquete se consolidan en sus preparaciones/puntos de control, verificación global y T040–T042; no ejecutar 14 baterías ni hacer 14 handoffs rutinarios.

- [X] T043 [US6] Recepción y activación de la ampliación. Leer decisiones definitivas, constitución 6.0.0, spec/plan/tasks/analysis activos y handoff; comprobar rama exacta, HEAD, estado limpio, hooks .githooks y aprobaciones; validar transferencia real, confirmar intérprete .venv y disponibilidad de entorno sintético. Revisión estática de rutas y dependencias, sin suite. Registrar en evidencias/verificacion.md. Si la copia oficial cambió, actualizar handoff con ruta real y commit en limpio; no inventar resultado. No ejecutar specify ni volver a main. (FR-029; SC-023)

### Bloque A — Infraestructura de medición fiable (US6, FR-015, SC-009)

Dependencias: Comenzar tras T043. Prioridad: procedencia y aislamiento antes de medir; diagnóstico de detector de navegador, compilación histórica y harness. No volver a medir con el build no aislado. Material de diseño aprobado: [paquete A](planificacion-futura/A-medicion-fiable/spec.borrador.md), [plan](planificacion-futura/A-medicion-fiable/plan.borrador.md), [tareas](planificacion-futura/A-medicion-fiable/tasks.borrador.md), [recepción auxiliar](planificacion-futura/A-medicion-fiable/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T044 [US6] Confirmar rutas, contratos, alcance, decisiones e interfaces de Infraestructura de medición fiable; preparar fixtures, pruebas y evidencia por pendiente. Comenzar tras T043. Prioridad: procedencia y aislamiento antes de medir; diagnóstico de detector de navegador, compilación histórica y harness. No volver a medir con el build no aislado. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P10 — Reparar benchmark histórico

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `frontend/tests/lib/servidor_fixtures.py`, `frontend/tests/lib/navegador.cjs`, `frontend/tests/performance/benchmark.cjs`.

- [X] T045 [US6] [P10-A] Localizar referencia obsoleta `comprobar._buscar_navegador` y mecanismo actual de descubrimiento de navegador; reproducir de forma estática el flujo y error documentado. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Verificación final (SC-009):** ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T046 [US6] [P10-B] Reutilizar detector existente o extraer helper de pruebas mínimo; conservar contrato de servidor fixture y puertos propios. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Verificación final (SC-009):** ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T047 [US6] [P10-C] Mantener CLI histórica, metodología 5 muestras y CPU ×4; separar nueva metodología si no es comparable; añadir casos de navegador ausente/puerto ocupado y limpieza. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Verificación final (SC-009):** ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T048 [US6] [P10-D] Preparar comando documentado de ejecución y comparación con 0093/0094 solo si las condiciones son equivalentes. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de benchmark reparado, pruebas y guía.
  - **Verificación final (SC-009):** ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P27 — Procedencia reproducible de mediciones

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/tests/performance/auditoria/medidas.py`, supervisor, data-model y guía.

- [X] T049 [US6] [P27-A] Definir identidad de ejecución: SHA completo de producto/medidor, versión del formato, estado de trabajo y hash de archivos permitidos del harness/fixtures; no leer .env, data/ ni paths privados. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Verificación final (SC-009):** reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T050 [US6] [P27-B] Implementar modo reproducible que exija commit identificable y árbol permitido limpio, o capture huella explícita de cambios autorizados; no presentar dirty run como reproducible desde HEAD. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Verificación final (SC-009):** reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T051 [US6] [P27-C] Registrar entorno, semilla, fecha, cardinalidades, configuración, comando sanitizado, n y método; actualizar validación/esquema de evidencia compatible o versionado. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Verificación final (SC-009):** reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T052 [US6] [P27-D] Escribir casos de commit limpio, dirty, hash cambiado, archivo no permitido, sanitización y comparación no equivalente; preparar repetición seleccionada de baseline futura. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de metadatos verificables, tests, guía y evidencias nuevas identificables.
  - **Verificación final (SC-009):** reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P28 — Aislar compilación en frío

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/tests/performance/auditoria/arranque.py`, `frontend/montaje.py` y harness.

- [X] T053 [US6] [P28-A] Identificar uso de `frontend/dist-react/.huella`, salida real y efecto de build fallido según A-001; definir carpeta temporal de compilación con dependencias existentes de forma segura. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Verificación final (SC-009):** hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T054 [US6] [P28-B] Adaptar harness para build y marcas exclusivamente en destino propio; si requiere cambio de producción, crear spec explícita y aprobarlo, no cambiarlo encubiertamente. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Verificación final (SC-009):** hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T055 [US6] [P28-C] Asegurar propiedad de temporales/procesos, limpieza en éxito/fallo y no modificar ni borrar build local preexistente; mantener condiciones de medición realistas y distinguir preparación de cronómetro. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Verificación final (SC-009):** hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T056 [US6] [P28-D] Escribir tests con build preexistente ficticio, compilación exitosa/fallida, excepción y puertos ocupados; preparar evidencia de integridad y repetición. (FR-015)
  - **Dependencias:** preparación T044, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de compilación aislada, tests y guía.
  - **Verificación final (SC-009):** hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T057 [US6] Punto de control de implementación A: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-009.


### Bloque B — Conexiones PostgreSQL y caché (US7, FR-016, SC-010)

Dependencias: Tras preparar A. Conservar transacciones, aislamiento, rollback, ciclo de vida de pool y huella. P14 requiere perfil residual de P12/P13; medir solo el diagnóstico imprescindible, no la suite. Material de diseño aprobado: [paquete B](planificacion-futura/B-conexiones-cache/spec.borrador.md), [plan](planificacion-futura/B-conexiones-cache/plan.borrador.md), [tareas](planificacion-futura/B-conexiones-cache/tasks.borrador.md), [recepción auxiliar](planificacion-futura/B-conexiones-cache/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T058 [US7] Confirmar rutas, contratos, alcance, decisiones e interfaces de Conexiones PostgreSQL y caché; preparar fixtures, pruebas y evidencia por pendiente. Tras preparar A. Conservar transacciones, aislamiento, rollback, ciclo de vida de pool y huella. P14 requiere perfil residual de P12/P13; medir solo el diagnóstico imprescindible, no la suite. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P12 — Reutilización de conexiones PostgreSQL (O01)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/app/repositories/connection.py`, ciclo de vida API, repositorios.

- [X] T059 [US7] [P12-A] Inventariar consumidores de conectar(), propiedad de conexiones, transacciones, read-only, aislamiento, excepciones y cierre; seleccionar pool acotado o alternativa mínima, justificar tamaño y dependencia si nueva. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Verificación final (SC-010):** API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T060 [US7] [P12-B] Implementar adquisición/devolución segura, rollback y limpieza de estado en todos los caminos, comprobación de conexión rota y timeout; impedir compartir transacciones entre peticiones/usuarios. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Verificación final (SC-010):** API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T061 [US7] [P12-C] Integrar inicio/cierre en ciclo de vida API y preservar comportamiento CLI; no desactivar TLS, defensas o filtros por usuario. Medir/recontar conexiones mediante harness, sin logs de DSN. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Verificación final (SC-010):** API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T062 [US7] [P12-D] Escribir tests de concurrencia, agotamiento, reconexión, rollback, reutilización, cierre y dos usuarios sintéticos; preservar consistencia de lectura y escritura. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de gestor y configuración acotados, tests, métricas y docs.
  - **Verificación final (SC-010):** API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P13 — Evitar escaneo de código por petición (O02)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/app/services/dashboard_cache.py` y helper de código en disco (confirmar).

- [X] T063 [US7] [P13-A] Identificar cuándo se usa la marca de código y aviso de reinicio; definir semántica de cambios, incluyendo añadir/eliminar fichero y entornos empaquetados. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Verificación final (SC-010):** reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T064 [US7] [P13-B] Diseñar cache de huella, invalidación/evento/intervalo acotado según semántica aprobada; evitar watcher o servicio innecesario. Mantener bloqueo seguro y no ocultar cambios. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Verificación final (SC-010):** reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T065 [US7] [P13-C] Integrar con caché dashboard/vistas y preservar ETag, fresco, fecha y error; documentar latencia máxima de detección si cambia. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Verificación final (SC-010):** reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T066 [US7] [P13-D] Escribir casos de hit repetido, cambio/alta/baja de fichero sintético, concurrencia y reinicio; instrumentar recuento de escaneos. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de implementación y pruebas, métrica de escaneo y aviso.
  - **Verificación final (SC-010):** reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P14 — Comprobación eficiente de cambios (O03)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/app/repositories/huella.py`, caché y escrituras.

- [X] T067 [US7] [P14-A] Revisar coste residual de huella (antes ~6 ms SQL) tras reutilizar conexiones y separar consulta de conexión; decidir con evidencia si merece modificación. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Verificación final (SC-010):** huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T068 [US7] [P14-B] Si merece, diseñar alternativa mínima que cubra inserciones, cambios, borrados, fechas y todas las escrituras relevantes; estudiar concurrencia y cambios fuera de aplicación sin prometer detectarlos si no son requisito. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Verificación final (SC-010):** huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T069 [US7] [P14-C] Implementar solo opción aprobada; si exige cambios de esquema o política de caché, revisar spec/migración antes. No introducir TTL que permita obsolescencia no aprobada. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Verificación final (SC-010):** huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T070 [US7] [P14-D] Preparar comparación de huella/caché, casos de actualización por tabla y ETag, con matriz de cargas y fallo de BD. (FR-016)
  - **Dependencias:** preparación T058, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio residual, decisión aprobada y código/tests solo si justificado.
  - **Verificación final (SC-010):** huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T071 [US7] Punto de control de implementación B: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-010.


### Bloque C — Lectura eficiente del histórico y JSON (US8, FR-017, SC-011)

Dependencias: Tras B implementado. Inventariar campos/consumidores y snapshot consistente; detalle selectivo sin N+1, coordinar contrato con D. Material de diseño aprobado: [paquete C](planificacion-futura/C-lectura-historico/spec.borrador.md), [plan](planificacion-futura/C-lectura-historico/plan.borrador.md), [tareas](planificacion-futura/C-lectura-historico/tasks.borrador.md), [recepción auxiliar](planificacion-futura/C-lectura-historico/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T072 [US8] Confirmar rutas, contratos, alcance, decisiones e interfaces de Lectura eficiente del histórico y JSON; preparar fixtures, pruebas y evidencia por pendiente. Tras B implementado. Inventariar campos/consumidores y snapshot consistente; detalle selectivo sin N+1, coordinar contrato con D. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P15 — Lectura eficiente del histórico (O04)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/app/repositories/garmin_data.py`, servicios de dashboard y vistas.

- [X] T073 [US8] [P15-A] Mapear campos y detalle consumidos por cada cálculo, rango, plan y vista, con tests golden de referencia; distinguir datos imprescindibles de carga innecesaria. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Verificación final (SC-011):** leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T074 [US8] [P15-B] Diseñar consultas/proyecciones selectivas y materialización por necesidad manteniendo consistencia transaccional y orden/fechas; no truncar histórico necesario para carga/forma. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Verificación final (SC-011):** leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T075 [US8] [P15-C] Implementar lectura optimizada y adaptar consumidores internos aprobados; evitar N+1, medir filas/bytes y conservar resultados exactos o tolerancias explícitamente aprobadas. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Verificación final (SC-011):** leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T076 [US8] [P15-D] Escribir pruebas de equivalencia de 100/500/2500/5000/20000 o límite, datos vacíos, métricas opcionales y detalles extensos; instrumentar CPU, RSS y lectura. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de repositorio/servicios optimizados, mapa de campos y golden tests.
  - **Verificación final (SC-011):** leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P16 — Detalles de actividad bajo demanda (O05)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** repositorio de actividades, API/schemas, cliente y vista Actividad.

- [X] T077 [US8] [P16-A] Distinguir detalle usado por cálculos, resumen de lista y detalle solicitado; inventariar IDs, datos ausentes y requisitos de autorización local/usuario. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Verificación final (SC-011):** equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T078 [US8] [P16-B] Diseñar lectura por ID y, si procede, endpoint/contrato versionado o adaptación compatible aprobada; no extraer datos imprescindibles del cálculo. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Verificación final (SC-011):** equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T079 [US8] [P16-C] Integrar solicitud bajo demanda con caché por ID/versión, cancelación, loading/error y protección contra respuesta obsoleta al cambiar de actividad. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Verificación final (SC-011):** equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T080 [US8] [P16-D] Escribir pruebas de ID válido/inexistente/otro usuario, datos parciales, cambio rápido, invalidación, detalle y comparación; medir bytes iniciales frente a detalle solicitado. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de acceso selectivo, cliente y tests de contrato si corresponde.
  - **Verificación final (SC-011):** equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P19 — Conversiones y serialización JSON (O08)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T081 [US8] [P19-A] Identificar conversiones pg8000/JSON, materializaciones, Pydantic, serialización y parsing duplicados con evidencia de cProfile; separar tiempos solapados. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Verificación final (SC-011):** reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T082 [US8] [P19-B] Diseñar representación única y conversiones mínimas preservando precisión, tipos, nulos, fechas y campos opcionales; no cambiar librerías sin justificación/aprobación. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Verificación final (SC-011):** reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T083 [US8] [P19-C] Implementar eliminación de conversiones redundantes, evitar copias innecesarias y validar que no se filtran estructuras internas ni cambian contratos. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Verificación final (SC-011):** reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T084 [US8] [P19-D] Escribir tests de igualdad semántica, casos límite y estructuras grandes; preparar medición de CPU, heap, RSS, bytes y coste de serialización aislado. (FR-017)
  - **Dependencias:** preparación T072, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios selectivos, pruebas y perfil comparativo.
  - **Verificación final (SC-011):** reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T085 [US8] Punto de control de implementación C: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-011.


### Bloque D — API por pestañas y redundancia (US9, FR-018, SC-012)

Dependencias: Tras C. Inventariar contrato y duplicidad semántica antes de eliminar campos; conservar compatibilidad, regenerar cliente y OpenAPI. Material de diseño aprobado: [paquete D](planificacion-futura/D-api-por-pestanas/spec.borrador.md), [plan](planificacion-futura/D-api-por-pestanas/plan.borrador.md), [tareas](planificacion-futura/D-api-por-pestanas/tasks.borrador.md), [recepción auxiliar](planificacion-futura/D-api-por-pestanas/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T086 [US9] Confirmar rutas, contratos, alcance, decisiones e interfaces de API por pestañas y redundancia; preparar fixtures, pruebas y evidencia por pendiente. Tras C. Inventariar contrato y duplicidad semántica antes de eliminar campos; conservar compatibilidad, regenerar cliente y OpenAPI. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P17 — Datos por pestaña (O06)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** routers/schemas API, `docs/openapi-v1.json`, cliente generado y `frontend/src/`.

- [X] T087 [US9] [P17-A] Matriz de los diez consumidores y campos por operación, datos compartidos, dependencias, frecuencia, caché y escrituras; definir contrato aprobado y presupuesto por pestaña. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Verificación final (SC-012):** 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T088 [US9] [P17-B] Diseñar respuestas selectivas, agrupación de datos comunes, claves y versiones de caché, compatibilidad o migración explícita de clientes; evitar endpoints por componente sin necesidad. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Verificación final (SC-012):** 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T089 [US9] [P17-C] Implementar backend y cliente coordinados, tipos OpenAPI regenerados por mecanismo oficial, carga inicial y navegación sin cascadas innecesarias; conservar invalidación y estados offline/no disponible existentes. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Verificación final (SC-012):** 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T090 [US9] [P17-D] Escribir contratos, e2e de diez pestañas, escrituras con invalidación, errores, navegación rápida y compatibilidad acordada; preparar comparación de bytes y peticiones por tamaño. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de contratos aprobados, schemas, cliente, matriz de payloads.
  - **Verificación final (SC-012):** 7,4 MB con 500 y 59 MB con 5000 de referencia; meta tentativa ≤1 MB de carga inicial ordinaria con 500 (compresión/método explícitos, sin detalle solicitado); equivalencia, API check, regresión de latencia y accesibilidad. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P18 — Duplicidades reales entre respuestas (O07)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. No está demostrada aún la duplicidad semántica.

- [X] T091 [US9] [P18-A] Comparar campos y valores de dashboard/vistas con fixture sintético, esquema, identidad, cardinalidad y propósito; diferenciar coincidencia de contenido de duplicidad semántica. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Verificación final (SC-012):** reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T092 [US9] [P18-B] Cuantificar bytes redundantes y consumidores; proponer fuente única o referencia compartida únicamente para duplicación confirmada. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Verificación final (SC-012):** reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T093 [US9] [P18-C] Aplicar cambio aprobado junto a contrato de P17, mantener versiones, estados y equivalencia; si no hay ganancia, no eliminar por estética. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Verificación final (SC-012):** reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T094 [US9] [P18-D] Escribir comprobaciones campo a campo, compatibilidad y volumen; documentar campos que permanecen duplicados por necesidad. (FR-018)
  - **Dependencias:** preparación T086, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe cuantitativo y cambio condicional.
  - **Verificación final (SC-012):** reducción medible de redundancia sin pérdida; si no confirmada, decisión de descarte aprobada y evidencia, no beneficio inventado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T095 [US9] Punto de control de implementación D: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-012.


### Bloque E — Cálculos incrementales (US10, FR-019, SC-013)

Dependencias: Tras C/D. Mapa fuente→vistas e invalidación por usuario/fecha/versión; reconstrucción completa de referencia. Material de diseño aprobado: [paquete E](planificacion-futura/E-calculos-incrementales/spec.borrador.md), [plan](planificacion-futura/E-calculos-incrementales/plan.borrador.md), [tareas](planificacion-futura/E-calculos-incrementales/tasks.borrador.md), [recepción auxiliar](planificacion-futura/E-calculos-incrementales/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T096 [US10] Confirmar rutas, contratos, alcance, decisiones e interfaces de Cálculos incrementales; preparar fixtures, pruebas y evidencia por pendiente. Tras C/D. Mapa fuente→vistas e invalidación por usuario/fecha/versión; reconstrucción completa de referencia. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P20 — Cálculos incrementales (O09)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** servicios de dashboard/vistas y caché, dominio.

- [X] T097 [US10] [P20-A] Mapear cada vista y cálculo a entradas de actividad, diarios, peso, notas, comidas, plan, fecha y código; medir alcance de invalidaciones y dependencias transitivas. (FR-019)
  - **Dependencias:** preparación T096, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa, código, tests de equivalencia.
  - **Verificación final (SC-013):** referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T098 [US10] [P20-B] Diseñar invalidación por dependencia/versión con reconstrucción total como referencia, política ante cambios múltiples y concurrencia; evitar fragmentación de estado y datos obsoletos. (FR-019) Descartada: P20 descartado por decisión del propietario (A1, 2026-12-12).
  - **Dependencias:** preparación T096, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa, código, tests de equivalencia.
  - **Verificación final (SC-013):** referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T099 [US10] [P20-C] Implementar recomposición selectiva solo en casos aprobados, conservar exactitud, límites de memoria y fallback correcto; registrar escenarios que requieren reconstrucción completa. (FR-019) Descartada: P20 descartado (A1).
  - **Dependencias:** preparación T096, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa, código, tests de equivalencia.
  - **Verificación final (SC-013):** referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T100 [US10] [P20-D] Escribir comparación incremental vs total para mutaciones, fecha, borrado, vacíos, concurrencia y plan; preparar métrica de vistas recompuestas y tiempos. (FR-019) Descartada: P20 descartado (A1).
  - **Dependencias:** preparación T096, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa, código, tests de equivalencia.
  - **Verificación final (SC-013):** referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T101 [US10] Punto de control de implementación E: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-013.


### Bloque F — Arranque (US11, FR-020, SC-014)

Dependencias: Tras A/B/D; separar compilación, procesos y contenido visible. No cerrar procesos ajenos. Material de diseño aprobado: [paquete F](planificacion-futura/F-arranque/spec.borrador.md), [plan](planificacion-futura/F-arranque/plan.borrador.md), [tareas](planificacion-futura/F-arranque/tasks.borrador.md), [recepción auxiliar](planificacion-futura/F-arranque/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T102 [US11] Confirmar rutas, contratos, alcance, decisiones e interfaces de Arranque; preparar fixtures, pruebas y evidencia por pendiente. Tras A/B/D; separar compilación, procesos y contenido visible. No cerrar procesos ajenos. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P21 — Arranque ultrarrápido (O10)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/app/cli/servidor_local.py`, `frontend/montaje.py`, lanzadores.

- [X] T103 [US11] [P21-A] Separar instalación, build, copia/montaje, servicios, readiness, primer dashboard y contenido visible; inventariar huellas y validez de recursos. (FR-020)
  - **Dependencias:** preparación T102, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mejoras lanzador/montaje, pruebas y evidencia por fase.
  - **Verificación final (SC-014):** reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T104 [US11] [P21-B] Reutilizar build válido, evitar montajes innecesarios y optimizar arranque de procesos solo cuando sea seguro; preservar detección de cambios de código y versión. (FR-020)
  - **Dependencias:** preparación T102, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mejoras lanzador/montaje, pruebas y evidencia por fase.
  - **Verificación final (SC-014):** reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T105 [US11] [P21-C] Diseñar fallo de compilación seguro, no servir build obsoleto como nuevo, no cerrar procesos ajenos ni reutilizar puertos ocupados sin comprobación. (FR-020)
  - **Dependencias:** preparación T102, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mejoras lanzador/montaje, pruebas y evidencia por fase.
  - **Verificación final (SC-014):** reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T106 [US11] [P21-D] Escribir pruebas de build válido/obsoleto/fallido, arranque/reapertura, puertos y cierre; preparar benchmark en entorno propio. (FR-020)
  - **Dependencias:** preparación T102, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mejoras lanzador/montaje, pruebas y evidencia por fase.
  - **Verificación final (SC-014):** reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T107 [US11] Punto de control de implementación F: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-014.


### Bloque G — Frontend y gráficas (US12, FR-021, SC-015)

Dependencias: Tras A/C/D. P22/P23/P24 según perfiles; P25/P26 solo si evidencia justifica. React solo pinta. Material de diseño aprobado: [paquete G](planificacion-futura/G-frontend/spec.borrador.md), [plan](planificacion-futura/G-frontend/plan.borrador.md), [tareas](planificacion-futura/G-frontend/tasks.borrador.md), [recepción auxiliar](planificacion-futura/G-frontend/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T108 [US12] Confirmar rutas, contratos, alcance, decisiones e interfaces de Frontend y gráficas; preparar fixtures, pruebas y evidencia por pendiente. Tras A/C/D. P22/P23/P24 según perfiles; P25/P26 solo si evidencia justifica. React solo pinta. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P22 — Gráficas de Forma (O11)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** localizar componentes Forma/ECharts y sus tests.

- [X] T109 [US12] [P22-A] Inventariar gráficas, series, puntos, DOM, actualizaciones, interacciones y dependencias; perfilar causas antes de decidir muestreo o renderizado. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Verificación final (SC-015):** carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T110 [US12] [P22-B] Reducir trabajo redundante mediante configuración, actualización y montaje selectivos, reutilización de instancias y liberación al desmontar; no alterar valores ni suprimir información deportiva. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Verificación final (SC-015):** carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T111 [US12] [P22-C] Si se propone agregación visual o reducción de puntos, aprobar comportamiento, preservar extremos, tooltips, rangos y acceso al detalle; no cambiar renderer solo por moda. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Verificación final (SC-015):** carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T112 [US12] [P22-D] Escribir pruebas de gráficas, datos vacíos, rango/tema/resize, navegación y accesibilidad; preparar perfil CPU×1/×4 y DOM/memoria. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Verificación final (SC-015):** carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P23 — Reducir renderizados React (O12)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** componentes, hooks, TanStack Query y estado compartido.

- [X] T113 [US12] [P23-A] Identificar renderizados repetidos y sus detonantes con perfilado; registrar componente, acción, coste y frecuencia. No envolver todo en memo indiscriminadamente. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Verificación final (SC-015):** reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T114 [US12] [P23-B] Estabilizar props, selectores y claves cuando demostrado, separar estado local/compartido, evitar efectos que recalculen sin cambio y mantener identidad correcta. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Verificación final (SC-015):** reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T115 [US12] [P23-C] Revisar suscripciones y caché cliente, cancelación y dependencia de tema/fecha; evitar stale closures y memoización costosa o incorrecta. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Verificación final (SC-015):** reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T116 [US12] [P23-D] Escribir tests de cambios reales, renderizado correcto, interacción y estados; preparar contador/perfil y comparar memoria/CPU sin overhead de desarrollo. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Verificación final (SC-015):** reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P24 — Filtrado y detalle de actividades (O13)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** vista Actividad, filtros y detalle.

- [X] T117 [US12] [P24-A] Identificar coste de filtrado, ordenación, lista, parseo y detalle; conservar criterios y orden de resultados actuales. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Verificación final (SC-015):** filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T118 [US12] [P24-B] Optimizar derivación de filtros e índices en memoria/selectores si demostrados; evitar recalcular datos inalterados y no bloquear interfaz con trabajo innecesario. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Verificación final (SC-015):** filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T119 [US12] [P24-C] Optimizar apertura de detalle y manejo de peticiones rápidas, estado de carga y cancelación; coordinar P16, conservar selección, teclado y scroll. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Verificación final (SC-015):** filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T120 [US12] [P24-D] Escribir tests de combinaciones de filtros, vacíos, cambio rápido, detalle/404, teclado y comparación; preparar medidas de escritorio y móvil emulado con históricos grandes. (FR-021) Cerrada por no necesidad (P24–P26): no hay código ni pruebas propias porque la medición demostró que no hacía falta; ver T108 en evidencias/verificacion.md.
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Verificación final (SC-015):** filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P25 — Virtualización de listas extensas (O14)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. Condicional.

- [X] T121 [US12] [P25-A] Medir/inventariar lista extensa, coste DOM, scroll, tamaño y altura variable, foco y lector de pantalla; decidir si compensa frente a paginación o solución existente. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Verificación final (SC-015):** mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T122 [US12] [P25-B] Diseñar ventana visible y overscan, claves estables, posición y navegación por teclado/lector de pantalla; conservar búsqueda y acceso a cualquier actividad. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Verificación final (SC-015):** mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T123 [US12] [P25-C] Implementar únicamente alternativa aprobada; justificar nueva librería si imprescindible, tratar resize/tema, selección y recuperación de scroll. (FR-021) Cerrada por no necesidad (P24–P26): no hay código ni pruebas propias porque la medición demostró que no hacía falta; ver T108 en evidencias/verificacion.md.
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Verificación final (SC-015):** mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T124 [US12] [P25-D] Preparar pruebas de listas cortas/largas, alturas, foco, teclado, filtro, scroll y detalle; comparar DOM, RAM, CPU y latencia. (FR-021) Cerrada por no necesidad (P24–P26): no hay código ni pruebas propias porque la medición demostró que no hacía falta; ver T108 en evidencias/verificacion.md.
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Verificación final (SC-015):** mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P26 — Carga diferida de componentes (O15)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** Vite, rutas/pestañas, componentes pesados.

- [X] T125 [US12] [P26-A] Inventariar chunks, dependencias y pesos brutos/comprimidos (base 1,11 MB / 358 kB); identificar componentes no usados en carga inicial y waterfall de red. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Verificación final (SC-015):** reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T126 [US12] [P26-B] Diseñar división por rutas/componentes y precarga solo cuando compense; mantener estados de carga y evitar penalizar cambio de pestaña o duplicar dependencias. (FR-021)
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Verificación final (SC-015):** reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T127 [US12] [P26-C] Implementar carga diferida de candidatos aprobados, gestionar error de chunk y actualización de build; no añadir recursos remotos ni cambiar configuración por moda. (FR-021) Cerrada por no necesidad (P24–P26): no hay código ni pruebas propias porque la medición demostró que no hacía falta; ver T108 en evidencias/verificacion.md.
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Verificación final (SC-015):** reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T128 [US12] [P26-D] Escribir pruebas de primera carga, navegación fría/caliente, chunk fallido, tema, accesibilidad y build; preparar comparación de bytes, peticiones y contenido visible. (FR-021) Cerrada por no necesidad (P24–P26): no hay código ni pruebas propias porque la medición demostró que no hacía falta; ver T108 en evidencias/verificacion.md.
  - **Dependencias:** preparación T108, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Verificación final (SC-015):** reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T129 [US12] Punto de control de implementación G: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-015.


### Bloque H — Sincronización fiable (US13, FR-022, SC-016)

Dependencias: Independiente, tras G por orden de ejecución o antes si bloquea una dependencia. Garmin simulado, sin alterar pausas. Material de diseño aprobado: [paquete H](planificacion-futura/H-sincronizacion-fiable/spec.borrador.md), [plan](planificacion-futura/H-sincronizacion-fiable/plan.borrador.md), [tareas](planificacion-futura/H-sincronizacion-fiable/tasks.borrador.md), [recepción auxiliar](planificacion-futura/H-sincronizacion-fiable/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T130 [US13] Confirmar rutas, contratos, alcance, decisiones e interfaces de Sincronización fiable; preparar fixtures, pruebas y evidencia por pendiente. Independiente, tras G por orden de ejecución o antes si bloquea una dependencia. Garmin simulado, sin alterar pausas. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P11 — Sincronización informa éxito falso

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/app/cli/garmin_sync.py`, `backend/app/services/sync_service.py`, router sync y consumidores UI (confirmar).

- [X] T131 [US13] [P11-A] Revisar cadena de error de lista de actividades, código de salida, servicio y UI, y otros fallos parciales. Definir semántica aprobada de éxito/fallo/parcial y datos conservados. (FR-022)
  - **Dependencias:** preparación T130, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de corrección trazable y pruebas, contrato/docs si cambia con aprobación.
  - **Verificación final (SC-016):** una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T132 [US13] [P11-B] Propagar fallo de lista al resultado observable sin ocultar errores; no modificar reintentos, pausas ni política de Garmin fuera del alcance aprobado. (FR-022)
  - **Dependencias:** preparación T130, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de corrección trazable y pruebas, contrato/docs si cambia con aprobación.
  - **Verificación final (SC-016):** una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T133 [US13] [P11-C] Alinear API y mensaje de UI si el contrato aprobado lo requiere; preservar escrituras parciales seguras, idempotencia y ausencia de credenciales en mensajes. (FR-022)
  - **Dependencias:** preparación T130, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de corrección trazable y pruebas, contrato/docs si cambia con aprobación.
  - **Verificación final (SC-016):** una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T134 [US13] [P11-D] Escribir pruebas con GarminFalso de éxito, lista fallida, timeout, detalle parcial, ejecución siguiente y concurrencia; preparar comprobación HTTP sintética de POST /sync. (FR-022)
  - **Dependencias:** preparación T130, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de corrección trazable y pruebas, contrato/docs si cambia con aprobación.
  - **Verificación final (SC-016):** una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T135 [US13] Punto de control de implementación H: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-016.


### Bloque I — Calidad y modularidad (US14, FR-023, SC-017)

Dependencias: Tras cambios estructurales. Mantener CLI, equivalencia, arquitectura y concurrencia. Material de diseño aprobado: [paquete I](planificacion-futura/I-calidad/spec.borrador.md), [plan](planificacion-futura/I-calidad/plan.borrador.md), [tareas](planificacion-futura/I-calidad/tasks.borrador.md), [recepción auxiliar](planificacion-futura/I-calidad/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T136 [US14] Confirmar rutas, contratos, alcance, decisiones e interfaces de Calidad y modularidad; preparar fixtures, pruebas y evidencia por pendiente. Tras cambios estructurales. Mantener CLI, equivalencia, arquitectura y concurrencia. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P3 — Calidad, tipado y modularidad

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `comprobar.py`, `backend/app/repositories/training_plan.py`, `backend/app/domain/`, `backend/tests/unit/test_architecture.py`, servicios.

- [X] T137 [US14] [P3-A] Inventariar módulos grandes, ciclos, dependencias invertidas, funciones duplicadas y tipos débiles; definir límites y registrar deuda con evidencia, no reescribir todo. (FR-023) → P44.
  - **Dependencias:** preparación T136, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta.
  - **Verificación final (SC-017):** pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T138 [US14] [P3-B] Extraer validación de plan de la dependencia de `comprobar.py` a dominio puro reutilizable; conservar CLI, errores, contrato y pruebas golden; eliminar manipulación de sys.path si ya no necesaria. (FR-023)
  - **Dependencias:** preparación T136, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta.
  - **Verificación final (SC-017):** pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T139 [US14] [P3-C] Modularizar comprobaciones por responsabilidad conservando CLI y códigos; eliminar `redirect_stdout` global en flujos concurrentes si se confirma el riesgo, sin perder mensajes esperados; fortalecer comprobaciones de arquitectura para imports relativos/absolutos y ciclos reales. (FR-023) → P44.
  - **Dependencias:** preparación T136, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta.
  - **Verificación final (SC-017):** pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T140 [US14] [P3-D] Proponer/introducir lint y tipado Python graduales si se aprueban dependencias, tipar interfaces críticas, aclarar responsabilidades, eliminar código muerto demostrado y documentar decisiones. (FR-023) → P39: `ruff` y `mypy` no aprobados (A3).
  - **Dependencias:** preparación T136, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta.
  - **Verificación final (SC-017):** pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T141 [US14] Punto de control de implementación I: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-017.


### Bloque J — Pruebas y CI (US15, FR-024, SC-018)

Dependencias: Tras cambios de producto; escribir pruebas y controles deterministas. No lanzar suites por bloque. Configuración de protección remota es una acción administrativa distinta: preparar diseño y verificar cuando exista permiso; no afirmar required check activo sin evidencia ni cambiar reglas remotas sin autorización específica. Material de diseño aprobado: [paquete J](planificacion-futura/J-pruebas-ci/spec.borrador.md), [plan](planificacion-futura/J-pruebas-ci/plan.borrador.md), [tareas](planificacion-futura/J-pruebas-ci/tasks.borrador.md), [recepción auxiliar](planificacion-futura/J-pruebas-ci/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T142 [US15] Confirmar rutas, contratos, alcance, decisiones e interfaces de Pruebas y CI; preparar fixtures, pruebas y evidencia por pendiente. Tras cambios de producto; escribir pruebas y controles deterministas. No lanzar suites por bloque. Configuración de protección remota es una acción administrativa distinta: preparar diseño y verificar cuando exista permiso; no afirmar required check activo sin evidencia ni cambiar reglas remotas sin autorización específica. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P4 — Eficacia de pruebas

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T143 [US15] [P4-A] Inventariar pruebas y medir cobertura por módulo y rama con herramienta aprobada; localizar casos críticos sin prueba y falsos positivos, no imponer 100% artificial. (FR-024) Hecho con `coverage` (aprobado, A3): 75 % de sentencias y ramas en `backend/app` con unitarias y contratos; ver verificacion.md.
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Verificación final (SC-018):** suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T144 [US15] [P4-B] Añadir tests de propiedades para cálculos/plan/fechas/invariantes, datos faltantes, límites y transacciones; conservar fixtures deterministas, sin salud real. (FR-024) Hecho con `hypothesis` (aprobado, A3): `test_propiedades.py` (idempotencia de `_como_json_de_js`, equivalencia del detalle proyectado) además de las del plan.
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Verificación final (SC-018):** suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T145 [US15] [P4-C] Añadir contratos runtime y casos de error, concurrencia, invalidación, sincronización falsa, migración/restauración y guardas según cambios aprobados; evitar duplicación de suites. (FR-024) Cubierto por los bloques A, B, H y K (ver T142 en verificacion.md).
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Verificación final (SC-018):** suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T146 [US15] [P4-D] Evaluar mutación en módulos críticos con presupuesto de tiempo y herramienta aprobada; revisar mutantes supervivientes y reforzar tests de comportamiento, no de implementación incidental. (FR-024) → P39: `mutmut` no aprobado (A3).
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.
  - **Verificación final (SC-018):** suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P7 — CI y prevención de regresiones

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T147 [US15] [P7-A] Inspeccionar workflow `.github/workflows/ci.yml`, nombres estables de checks y reglas de protección vigentes; confirmar si hay otros mecanismos antes de afirmar ausencia de protección. (FR-024)
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Verificación final (SC-018):** PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T148 [US15] [P7-B] Preparar checks de regresión deterministas: bytes por escenario, conexiones/consultas, esquema de evidencia, equivalencia funcional, fixtures y ausencia de accesos reales; evitar thresholds absolutos ruidosos de tiempo. (FR-024)
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Verificación final (SC-018):** PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T149 [US15] [P7-C] Diseñar job de performance optativo/reproducible, artefactos agregados sin datos privados y comparaciones por entorno; revisar cache de dependencias, tiempos y permisos mínimos. (FR-024) → P40 (A4).
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Verificación final (SC-018):** PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T150 [US15] [P7-D] Proponer activar checks requeridos de GitHub con autorización administrativa separada; documentar fallo, reejecución y política de excepciones. No alterar rulesets ni permisos por iniciativa propia. (FR-024) → P40: lo activa el propietario en GitHub (A4).
  - **Dependencias:** preparación T142, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.
  - **Verificación final (SC-018):** PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T151 [US15] Punto de control de implementación J: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-018.


### Bloque K — Seguridad y privacidad (US16, FR-025, SC-019)

Dependencias: Invariantes de seguridad desde T043 y todos los bloques; consolidar después de cambios. Sin acceso real, sin abrir red, sin credenciales. Material de diseño aprobado: [paquete K](planificacion-futura/K-seguridad/spec.borrador.md), [plan](planificacion-futura/K-seguridad/plan.borrador.md), [tareas](planificacion-futura/K-seguridad/tasks.borrador.md), [recepción auxiliar](planificacion-futura/K-seguridad/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T152 [US16] Confirmar rutas, contratos, alcance, decisiones e interfaces de Seguridad y privacidad; preparar fixtures, pruebas y evidencia por pendiente. Invariantes de seguridad desde T043 y todos los bloques; consolidar después de cambios. Sin acceso real, sin abrir red, sin credenciales. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P5 — Seguridad y privacidad

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T153 [US16] [P5-A] Revisar amenazas del producto local: bind loopback, Host/Origin/CORS, cabeceras, peticiones locales, límites de cuerpo y tratamiento de errores. No asumir que una cabecera fija es autenticación; no habilitar acceso remoto. (FR-025)
  - **Dependencias:** preparación T152, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de amenazas, matriz de riesgos, remediaciones y excepciones justificadas.
  - **Verificación final (SC-019):** pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T154 [US16] [P5-B] Revisar dependencias Python/Node y vulnerabilidades con herramientas aprobadas, fijación de versiones, permisos de CI y secretos; priorizar por explotabilidad y alcance, no actualizaciones indiscriminadas. (FR-025) → P39: `pip-audit` no aprobado (A3).
  - **Dependencias:** preparación T152, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de amenazas, matriz de riesgos, remediaciones y excepciones justificadas.
  - **Verificación final (SC-019):** pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T155 [US16] [P5-C] Revisar roles y privilegios PostgreSQL, RLS y filtrado por usuario; probar aislamiento entre usuarios inventados, conexiones reutilizadas y writes parametrizados. Diseñar cambios de roles/migraciones solo con aprobación y sin perder recuperación. (FR-025) → P38: backlog por decisión A2.
  - **Dependencias:** preparación T152, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de amenazas, matriz de riesgos, remediaciones y excepciones justificadas.
  - **Verificación final (SC-019):** pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T156 [US16] [P5-D] Reforzar validación runtime de esquemas Pydantic críticos y límites de cuerpo antes de acumular memoria si viable; redactar errores y logs, probar ausencia de secretos y preservar contrato salvo revisión aprobada. (FR-025) → P44.
  - **Dependencias:** preparación T152, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de amenazas, matriz de riesgos, remediaciones y excepciones justificadas.
  - **Verificación final (SC-019):** pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T157 [US16] Punto de control de implementación K: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-019.


### Bloque L — Backups y migraciones (US17, FR-026, SC-020)

Dependencias: Coordinar migraciones desde C/D/K; ensayos con base sintética, recuperación verificable, ninguna migración real ni backup de salud real. Material de diseño aprobado: [paquete L](planificacion-futura/L-resiliencia/spec.borrador.md), [plan](planificacion-futura/L-resiliencia/plan.borrador.md), [tareas](planificacion-futura/L-resiliencia/tasks.borrador.md), [recepción auxiliar](planificacion-futura/L-resiliencia/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T158 [US17] Confirmar rutas, contratos, alcance, decisiones e interfaces de Backups y migraciones; preparar fixtures, pruebas y evidencia por pendiente. Coordinar migraciones desde C/D/K; ensayos con base sintética, recuperación verificable, ninguna migración real ni backup de salud real. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P6 — Resiliencia, backups y migraciones

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Rutas:** `backend/db/`, repositorios y CLI, documentación de instalación/operación.

- [X] T159 [US17] [P6-A] Inventariar esquema, migraciones, estrategia existente y dependencias; establecer RPO/RTO y almacenamiento de copias como propuestas del propietario; identificar migraciones destructivas y prerequisitos. (FR-026)
  - **Dependencias:** preparación T158, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Verificación final (SC-020):** backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T160 [US17] [P6-B] Diseñar backup/restauración local explícitos, validación de integridad, protección de datos y retención; probar solo clúster efímero con credenciales inventadas. No versionar dumps ni incluirlos en servicios externos. (FR-026)
  - **Dependencias:** preparación T158, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Verificación final (SC-020):** backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T161 [US17] [P6-C] Diseñar registro/orden de migraciones, preflight, transacciones y rollback o restauración según tipo; validar idempotencia donde aplique y detectar versión incompatible. No ejecutar migraciones destructivas reales. (FR-026) → P41 (A5).
  - **Dependencias:** preparación T158, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Verificación final (SC-020):** backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T162 [US17] [P6-D] Preparar recuperación de caída de API/BD, mensajes útiles, runbook, tiempos de restauración y chequeos post-restauración; coordinar sync P11 sin ocultar fallos. (FR-026)
  - **Dependencias:** preparación T158, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.
  - **Verificación final (SC-020):** backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T163 [US17] Punto de control de implementación L: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-020.


### Bloque M — Diseño y accesibilidad (US18, FR-027, SC-021)

Dependencias: Tras G; conservar contenido y estilo aprobado; matriz sintética, teclado, foco y revisión manual real. Material de diseño aprobado: [paquete M](planificacion-futura/M-diseno-accesibilidad/spec.borrador.md), [plan](planificacion-futura/M-diseno-accesibilidad/plan.borrador.md), [tareas](planificacion-futura/M-diseno-accesibilidad/tasks.borrador.md), [recepción auxiliar](planificacion-futura/M-diseno-accesibilidad/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T164 [US18] Confirmar rutas, contratos, alcance, decisiones e interfaces de Diseño y accesibilidad; preparar fixtures, pruebas y evidencia por pendiente. Tras G; conservar contenido y estilo aprobado; matriz sintética, teclado, foco y revisión manual real. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P8 — Diseño, accesibilidad y regresiones visuales

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T165 [US18] [P8-A] Inventariar diez pestañas, estados y temas; recuperar baseline 0094 y detectar cambios visuales intencionales. Definir resoluciones y fixtures estables, fuentes y animaciones controladas. (FR-027)
  - **Dependencias:** preparación T164, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña.
  - **Verificación final (SC-021):** matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T166 [US18] [P8-B] Diseñar mejoras por pestaña basadas en problemas observados, consistencia de componentes, contraste, jerarquía, tamaños táctiles y responsividad; no imponer un rediseño no aprobado. (FR-027) → P43 (A8).
  - **Dependencias:** preparación T164, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña.
  - **Verificación final (SC-021):** matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T167 [US18] [P8-C] Preparar snapshots de referencia sintéticos y tolerancias razonadas; automatizar axe, foco, teclado, nombres accesibles, scroll horizontal y casos de error; documentar revisión humana/lector de pantalla real si corresponde. (FR-027) → P43 (A8).
  - **Dependencias:** preparación T164, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña.
  - **Verificación final (SC-021):** matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T168 [US18] [P8-D] Integrar controles de regresión visual y accesibilidad con P7, diferenciando cambios aprobados de diferencias accidentales. (FR-027) → P43 (A8).
  - **Dependencias:** preparación T164, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña.
  - **Verificación final (SC-021):** matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T169 [US18] Punto de control de implementación M: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-021.


### Bloque N — Consolidación y madurez (US19, FR-028, SC-022)

Dependencias: Tras A–M implementados. Preparar comparación global y cobertura residual; no duplicar código de hijos, no cerrar padres antes de verificar todos sus alcances. Material de diseño aprobado: [paquete N](planificacion-futura/N-auditoria-final/spec.borrador.md), [plan](planificacion-futura/N-auditoria-final/plan.borrador.md), [tareas](planificacion-futura/N-auditoria-final/tasks.borrador.md), [recepción auxiliar](planificacion-futura/N-auditoria-final/quickstart.borrador.md). Estas referencias conservan el contenido y se aplican bajo DECISIONES-DEFINITIVAS.md.

- [X] T170 [US19] Confirmar rutas, contratos, alcance, decisiones e interfaces de Consolidación y madurez; preparar fixtures, pruebas y evidencia por pendiente. Tras A–M implementados. Preparar comparación global y cobertura residual; no duplicar código de hijos, no cerrar padres antes de verificar todos sus alcances. Registrar mapa y justificaciones en evidencias/verificacion.md. No ejecutar suites de aceptación.

#### P1 — Backend, SQL, caché y cálculos (padre)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas. **Responsabilidad:** coordinar y verificar, no duplicar código de los hijos.

- [X] T171 [US19] [P1-A] Inventariar endpoints, dependencias de datos, conexiones, invalidación, fases SQL/JSON y cálculos; conservar referencia 0096 y mapear a hijos. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Verificación final (SC-022):** equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T172 [US19] [P1-B] Definir invariantes: igualdad de resultados deportivos, plan, fechas, usuarios, transacciones, errores, ETag y contratos aprobados; asignar responsabilidad a cada spec. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Verificación final (SC-022):** equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T173 [US19] [P1-C] Consolidar arquitectura resultante, retirar caminos redundantes solo después de comprobar que no tienen consumidores y documentar alcance no resuelto. (FR-028) Decisión A6: `GET /dashboard` se conserva; documentado.
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Verificación final (SC-022):** equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T174 [US19] [P1-D] Preparar matriz final de comparación API, SQL, CPU/RSS, bytes, escala y caché con evidencias por hijo. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec.
  - **Verificación final (SC-022):** equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P2 — Frontend, carga y renderizados (padre)

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T175 [US19] [P2-A] Inventariar diez pestañas, fuentes de datos, queries, componentes, gráficas, estados vacíos, errores, accesibilidad y flujos de escritura existentes. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Verificación final (SC-022):** navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T176 [US19] [P2-B] Coordinar contratos y caché cliente con P17, y seleccionar acciones representativas con selectores semánticos y datos inventados. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Verificación final (SC-022):** navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T177 [US19] [P2-C] Consolidar las mejoras UI sin rediseñar ni eliminar funcionalidades sin aprobación; documentar compatibilidad de rutas y comportamiento. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Verificación final (SC-022):** navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T178 [US19] [P2-D] Preparar matriz de comparación 10 pestañas × 3 tamaños × 2 temas × 2 modos; identificar perfiles CPU ×1/×4 separados. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de matriz UI, mapa de datos, resultados de cada hijo.
  - **Verificación final (SC-022):** navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

#### P9 — Simplificación y auditoría final de madurez

**Dependencias:** orden activo del bloque y las precondiciones técnicas ya descritas.

- [X] T179 [US19] [P9-A] Revisar duplicación de documentación, reglas, scripts, artefactos generados y referencias históricas; identificar única fuente de verdad y archivos que realmente pueden retirarse. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Verificación final (SC-022):** comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T180 [US19] [P9-B] Simplificar sin destruir historial SDD, evidencias ni trazabilidad; mantener documentación generada a partir de sus fuentes y comandos públicos existentes. No reescribir historia Git. (FR-028) Sin cambios: T179 no halló duplicación que justifique retirar nada; lo que se pueda simplificar va a P44.
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Verificación final (SC-022):** comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T181 [US19] [P9-C] Consolidar operación diaria, instalación, backup, recuperación, pruebas y arquitectura con procedimientos comprobables; revisar pendientes, riesgos y decisiones explícitas del propietario. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Verificación final (SC-022):** comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T182 [US19] [P9-D] Preparar auditoría final comparando con main de referencia 0095 y resultados 0096, seguridad, calidad, rendimiento, mantenimiento y UX; separar cambios medidos de valoración cualitativa. (FR-028)
  - **Dependencias:** preparación T170, unidades precedentes y dependencia técnica de la ficha; si un diagnóstico previo condiciona el cambio, ejecutarlo de forma aislada y registrar decisión. No ejecutar una batería por unidad.
  - **Entregable:** parte correspondiente de documentación coherente, informe comparativo y registro de pendientes restantes.
  - **Verificación final (SC-022):** comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta. Preparar los tests ahora, ejecutar aceptación al final. Para Pn-D de medición/verificación, preparar instrumento y comandos ahora, registrar resultado real en fase global. Si una unidad es condicional y no procede, documentar decisión y prueba de no necesidad, sin inventar implementación. Actualizar pendiente canónico solo al completar todo su alcance.

- [X] T183 [US19] Punto de control de implementación N: revisar diff estático, decisiones, compatibilidad, dependencias y tests escritos; commit local coherente y registro de unidades implementadas pendientes de verificación. No marcar [X] por mera escritura del código ni declarar Pn hecho. Avanzar al siguiente bloque si las precondiciones técnicas y guardas son válidas. Aceptación final: SC-022.

### Bloque O — Guarda de memoria de la escala (P29, aprobado por el propietario el 2026-12-12)

Origen: 0096/P29 (spec.md). La capa escala estima 400 000 bytes por actividad y se niega a medir 20 000 con 8,6 GB libres; lo observado con 5000 actividades es del orden de 30 000 bytes (pico ≈170 MB, sin medir RSS del servidor). La guarda protege el equipo y **no se desactiva ni se salta**: se recalibra con medidas.

- [X] T192 [P29] Medir el consumo real (RSS del servidor y pico de la composición) con 2500 y 5000 actividades usando `--capa escala --escala-tamano N`; registrar en evidencias/verificacion.md bytes por actividad con su dispersión y desde qué commit se midió. Datos sintéticos, base desechable, nunca la real ni Garmin.
- [X] T193 [P29] Recalibrar `MEMORIA_POR_ACTIVIDAD` en `backend/tests/performance/auditoria/escala.py` con lo medido más un margen explícito (documentado), conservando la guarda del 80 % de la memoria libre. Prueba unitaria de `cabe()` con valores fijos (cabe, no cabe, memoria desconocida). Ejecutar el tamaño 20 000 solo si la guarda lo admite; si no, anotarlo como límite con su motivo. Aceptación: P29 pasa a `hecho (spec 0096, T193)` en spec.md solo con T192 y T193 verificadas.

### Bloque P — Preparar el producto hasta 20 000 actividades (P35, P31, P32, P33, P34; aprobado por el propietario el 2026-12-12)

Objetivo: con 20 000 actividades (hoy 534) el recálculo en frío tarda 15–28 s, el servidor llega a 4,7 GB y cada respuesta pesa 113 MB (evidencias/verificacion-global/escala-20000.json). Cada tarea se mide con 5000 actividades antes y después y se comprueba que la salida es idéntica (golden, equivalencia y pruebas propias); solo al final se repite el caso de 20 000. Todo con datos sintéticos.

- [X] T194 [P35] Registrar la línea base de cada fase con 5000 actividades (`--capa perfiles --tamano 5000`) en evidencias/verificacion.md, para comparar después de cada tarea del bloque.
- [X] T195 [P35] Lectura incremental en `backend/app/repositories/garmin_data.py`: leer id y `actualizado` de todas las filas, traer `datos` y `detalle` solo de las nuevas o cambiadas y quitar las borradas. Lo guardado en memoria no se modifica nunca aguas abajo (se comprueba con una prueba que compara estructuras antes y después). Filtra siempre por `usuario_actual()`. Prueba de equivalencia con la lectura completa y de aislamiento entre usuarios.
- [X] T196 [P31] Convertir a formato JS una sola vez al calcular y guardar el resultado en la caché, sin copias JSON en cada recálculo. Equivalencia exacta con la salida actual (golden y `test_como_json_de_js`). Hecho a medias, a propósito: la segunda copia JSON se quitó (c85363d); la primera, la de entrada de `componer`, **se mantiene** porque normaliza las claves (`details` llega con claves enteras en memoria y sin la copia las fichas salían vacías: lo detectó la batería global con `test_fixtures`). Vigilado por `test_componer_sin_copia`.
- [X] T197 [P32] Abaratar `_actividad` y `_detalle` de `proyeccion_vistas` sin cambiar la salida. Evaluado y sin cambio de código: con 5000 actividades `_actividad` son 163 ms de 559 y el perfil es plano (`_detalle` 94 ms con 5000 llamadas, `_lunes` 42 ms, `kpis_actividad` 38 ms; ninguna función pasa del 6 % del total), de modo que un micro-ajuste ganaría menos del 10 % del recálculo. Se deja como está.
- [X] T198 [P33] `/vistas` por pestaña: contrato nuevo documentado en `specs/0091.../contracts/api-v1.md`, `docs/openapi-v1.json` regenerado y frontend adaptado (`api:check`, typecheck, lint, Vitest y e2e). Mantener la ruta actual hasta que el frontend deje de usarla.
- [X] T199 [P34] Diagnosticar por qué `arranque.frio` y `arranque.reapertura` salen con 0 muestras, corregirlo y repetir la medición de P21 con cifras.
- [X] T200 [P35] Repetir el caso de 20 000 actividades (`--escala-tamano 20000`) y comparar con evidencias/verificacion-global/escala-20000.json: tiempo en frío, RSS y tamaño de las respuestas. Registrar lo alcanzado y lo no alcanzado sin maquillar.

### Bloque Q — Leer de la base solo lo que se usa (P36, aprobado por el propietario el 2026-12-12)

- [X] T201 [P36] Proyectar en SQL el resumen (22 claves) y las series (6 columnas por muestra) de cada actividad, con una referencia en Python y pruebas de equivalencia contra la base desechable (series completas, sin potencia, repetidas, vacías, no objeto, índices raros) y contra `datos_garmin`. Medir lectura y memoria con series del tamaño real (300 muestras de 22 columnas) y registrar el efecto. No cambia ninguna salida.

- [X] T202 [P37] Columna `garmin.actividades.detalle_compacto` con la función `garmin.compactar_detalle` (misma expresión que el código, vigilada por prueba) y un disparador que la mantiene al escribir `detalle`; relleno de lo anterior en `schema.sql` (idempotente, sin tocar `actualizado`). `leer_todo` usa la columna si existe y, si no, lee las claves como antes. Corrige T201: recortar las series al leer es más lento que traerlas enteras (10,6 s frente a 5,6 s con 5000), así que ya no se hace al leer.

## Fase global — verificación, documentación y entrega

Ejecutar después de implementar A–N, aunque sus casillas aún estén [ ] pendientes de aceptación. No condicionar inicio de esta fase a haber marcado [X] todas las implementaciones: esa marca se obtiene por la verificación global. Las pruebas necesarias para decisiones de diseño y seguridad se habrán hecho antes. Los pasos se coordinan como una sola batería, sin duplicar subcomprobaciones de CI. Si una corrección exige nueva prueba, no es una batería rutinaria por bloque.

- [X] T184 Congelar candidato de implementación A–N y revisar cambios, identidad del código y de fixtures, privacidad, aislamiento, rutas, dependencias fijadas, contratos y migraciones. Verificar que todas las unidades tienen tests/evidencias preparados y que las precondiciones de seguridad se cumplieron; registrar defectos nuevos en backlog. (FR-029; SC-023)

- [X] T185 Ejecutar batería global backend: unitarias, integración PostgreSQL efímera, propiedades, equivalencia golden, contratos runtime, arquitectura, CLI, concurrencia, caché, sincronización falsa, roles, migraciones y backup/restauración sintéticos, cobertura/mutación acordadas. Comprobar.py coherencia con fixture seguro. Registrar comandos, códigos, recuentos, fallos y omisiones. (FR-029; SC-023) Ejecutada: backend 402 pruebas, `coverage` 75 % (unitarias y contratos) y propiedades con `hypothesis`; mutación → P39 y snapshots → P43.

- [X] T186 Ejecutar batería global frontend: api:check, typecheck, lint, format:check, Vitest, build y Playwright/axe; navegador escritorio y 375px, diez pestañas, temas, foco/teclado, estados, consola, snapshots y accesibilidad. No abrir dashboard real. Usar fixtures y entorno conectado sintético, registrar puertos y resultados. (FR-029; SC-023) Ejecutada: `api:check`, `tsc`, `eslint`, Vitest 94, build y Playwright con axe 43 OK; snapshots → P43; Prettier solo falla en ficheros no tocados.

- [X] T187 Ejecutar medición comparativa final con harness corregido, misma metodología donde comparable, cinco tamaños o límites reproducibles, API/SQL/CPU/RSS/bytes, arranque, composición, Forma, filtro, detalle, sync simulado y matriz UI. Registrar p50/p95 y n, error/dispersión, objetivos alcanzados/no alcanzados y causas; no repetir la línea base histórica ni atribuir ganancias sin comparación válida. Verificar decisiones condicionales y no comparabilidad. No bloquear por aspiración numérica incumplida si requisitos obligatorios satisfechos. (FR-029; SC-023)

- [X] T188 Corregir autónomamente fallos propios encontrados, verificar corrección y repetir las comprobaciones necesarias incluidas puertas obligatorias. No bajar cobertura, desactivar test, falsear ni omitir un fallo. Registrar defectos nuevos ajenos en P29+ y bloquear solo lo afectado si compromete seguridad o verificación. Revisar cada SC-009–SC-022. (FR-029; SC-023)

- [X] T189 Documentar ARQUITECTURA.md, README cuando proceda, CHANGELOG.md, docs/criterios.md (cada FR/SC), docs/fuente/historial.json y fuentes/estado de producto; ejecutar docs/generar.py sin sincronizar. Actualizar arquitectura/contratos/guía de operación y registro de decisión técnica. Mantener documentación de constitución 6.0.0 y de la excepción. (FR-029; SC-023)

- [X] T190 Ejecutar la única matriz global final comprobar.py ci tras regenerar documentación, con todas las obligatorias en OK; aprovechar resultados de sus subchecks cuando corresponda para no duplicar ejecución, ejecutar además frontend y navegador que no cubra. Verificar specs/docs/git/reglas, hooks y evidencias reales. Si corrección cambia resultado o SHA de código, repetir solo lo necesario y cierre obligatorio. CI anterior no sustituye esta del producto ampliado. (FR-029; SC-023)

- [X] T191 Conciliar evidencias de las 112 unidades y todos los puntos de control, comparar resultados de hijos y padres P1/P2; marcar [X] solo tareas verificadas. Estado Pn hecho con spec 0096 y tarea real solo si completo; condicional no implementado por falta de beneficio se registra descartado con evidencia y autorización general del propietario, sin afirmar mejora. Si no puede verificarse requisito obligatorio, mantener pendiente y explicar. P7/el pendiente P1 de la spec 0085 (sigue abierto) requiere evidencia real de configuración de check obligatorio; preparar cambio y no marcar hecho si falta autorización administrativa/remota. Registrar pendiente residual si procede, no ocultar bloqueo. (FR-029; SC-023) Conciliada: cada tarea marcada con su evidencia en verificacion.md; las pasadas a backlog (P38–P44) llevan flecha. Falta la auditoría independiente (T040).


## Fase final — auditoría y cierre (IDs históricos reservados)

- [X] T040 (después de T191) Preparar commit de verificación y handoff.md real con receptor Codex, SHA completo, estado verificación y primera tarea pendiente T040; comprobar transferencia en copia real. Codex independiente audita línea base histórica y ampliación completa, metodología, seguridad, privacidad, migraciones, equivalencia, documentación, pruebas y vigencia; riesgo crítico. Mantener observaciones históricas aceptadas, evaluar nuevas sin falsear. Revisión en sesión nueva, solo audit.md; validar comprobar.py auditoria. Si el cierre documental posterior altera SHA fuera de audit/handoff, renovar revisión de ese delta y vigencia sin inventar resultados. Correcciones de auditoría según AGENTS.md. (FR-014; FR-029; SC-008; SC-023) Hecho: Codex audita el commit 435cabe (audit.md, 0ff12b7) con veredicto APROBADA CON OBSERVACIONES; A-004 y A-005 corregidas después, pendiente renovar la vigencia sobre ese delta.

- [X] T041 Cierre autorizado por propietario el 2026-12-11 condicionado a validación. Tras T040 favorable, preparar cierre de spec.md y registro, actualizar docs/estado del producto y comprobaciones obligatorias; coordinar marcado T041/T042 con cierre atómico, regeneración y validación de vigencia final sobre commit resultante. No cerrar con tareas o criterios obligatorios pendientes. No pedir de nuevo aprobación final del mismo alcance. (FR-014; FR-029; SC-008; SC-023) Hecho: cierre ordenado por el propietario el 2026-12-12; auditoría renovada sobre dbb2ef3 (18e5a4b). La vigencia sobre el commit de cierre queda para Codex (solo cambia audit.md).

- [X] T042 Resumen de ficheros, commits, pruebas, mediciones, límites, riesgos y backlog residual; comprobar estado, diff/log y coherencia documental. Entrega al propietario y Codex según fase. No push, PR nueva, merge, etiqueta ni despliegue sin autorización específica. (FR-014; FR-029) Hecho: resumen final en evidencias/verificacion.md (sección «Resumen final»).

## Trazabilidad de ampliación

| Bloque | Origen | Requisito | Criterio | Tareas activas |
|---|---|---|---|---|
| A | 0096/P10, 0096/P27, 0096/P28 | FR-015 | SC-009 | T044–T057 |
| B | 0096/P12, 0096/P13, 0096/P14 | FR-016 | SC-010 | T058–T071 |
| C | 0096/P15, 0096/P16, 0096/P19 | FR-017 | SC-011 | T072–T085 |
| D | 0096/P17, 0096/P18 | FR-018 | SC-012 | T086–T095 |
| E | 0096/P20 | FR-019 | SC-013 | T096–T101 |
| F | 0096/P21 | FR-020 | SC-014 | T102–T107 |
| G | 0096/P22, 0096/P23, 0096/P24, 0096/P25, 0096/P26 | FR-021 | SC-015 | T108–T129 |
| H | 0096/P11 | FR-022 | SC-016 | T130–T135 |
| I | 0096/P3 | FR-023 | SC-017 | T136–T141 |
| J | 0096/P4, 0096/P7 | FR-024 | SC-018 | T142–T151 |
| K | 0096/P5 | FR-025 | SC-019 | T152–T157 |
| L | 0096/P6 | FR-026 | SC-020 | T158–T163 |
| M | 0096/P8 | FR-027 | SC-021 | T164–T169 |
| N | 0096/P1, 0096/P2, 0096/P9 | FR-028 | SC-022 | T170–T183 |
| O | 0096/P29 | FR-015 | SC-009 | T192–T193 |
| P | 0096/P31, 0096/P32, 0096/P33, 0096/P34, 0096/P35 | FR-015 | SC-009 | T194–T200 |
| Q | 0096/P36, 0096/P37 | FR-015 | SC-009 | T201, T202 |
| Transversal | Todas | FR-029 | SC-023 | T043, T184–T191, T040–T042 |

## Dependencias y orden (histórico T001–T039; para ampliación, T043 → A–N → batería final → T040–T042)

Preparación → guardas y base común → US1/US2/US3 (medibles por separado tras base, compartiendo supervisor sin ediciones concurrentes) → US4 → US5 → verificación, auditoría y cierre. US4 reutiliza US2/US3. Un solo agente escritor. Cada tarea [X] solo tras comprobar, commits de fase tipo(0096): descripción y sin git add .


## Matriz M1 — Operaciones API que debe confirmar T002

Rutas relativas a /api/v1. Inventario inicial contrastado con routers y OpenAPI; confirmar prefijos y parámetros exactos en el código. Lecturas relevantes en ASGI y HTTP donde corresponda. Todas las escrituras únicamente en instancia sintética propia, con payloads validados contra contratos existentes; no exigir toda combinación de escrituras × tamaños.

| Operación | Casos mínimos | Validación de fin |
|---|---|---|
| GET /health | Arranque y caliente | Status y versión esperados. |
| GET /dashboard | Frío, caliente 200, 304 con If-None-Match, fresco=true, invalidación, cambio de fecha, vacío | Cuerpo válido/ETag y 304 sin cuerpo; comprobar datos sintéticos esperados. |
| GET /vistas | Frío, caliente, invalidación | Vistas válidas y marca si existe; no exigir 304. |
| GET /comparacion?a=...&b=... | Dos IDs válidos, iguales, inexistentes | Resultado válido o 422/404 según contrato. |
| GET /notas | Listado normal y vacío | Recuento/contenido sintético esperado. |
| GET /comidas | Listado normal y vacío | Recuento/contenido sintético esperado. |
| GET /peso | Histórico y vacío | Fechas/recuento esperados. |
| GET /bascula | Histórico y vacío | Mediciones esperadas. |
| GET /plan | Plan válido y estado límite admitido | Versión y estructura según contrato. |
| POST /notas; PATCH /notas/{nota_id}; DELETE /notas/{nota_id} | Crear, cambiar y eliminar nota ficticia | Estado y lectura posterior; reset aislado. |
| POST /comidas; PATCH /comidas/{comida_id}; DELETE /comidas/{comida_id} | Crear, cambiar y eliminar comida ficticia | Estado y lectura posterior; reset aislado. |
| PUT/DELETE /peso/{fecha}; PUT/DELETE /bascula/{fecha} | Escribir/borrar fecha sintética | Estado y lectura posterior. |
| PATCH /plan; PUT/DELETE /plan/{seccion}/{clave} | Cambio válido representativo, versión obsoleta si aplica | Versión y cambio válido o conflicto esperado. |
| POST /sync | Exclusivamente US4 con Garmin simulado; éxito, fallo, concurrencia | Recuentos y resultado según contrato, sin red real. |

Si el OpenAPI actual incluye otra lectura funcional, incorporarla al inventario. Documentación estática/Swagger, si se mide, separar de operaciones de usuario. Para rutas no cacheadas no inventar hits. Para base no disponible, comprobar que no existe fallback real y registrar status observado.

## Matriz M2 — Frontend

La matriz mínima es 10 pestañas × escritorio 1440×900, tableta 768×1024, móvil 375×812 × claro/oscuro × fixture/conectado = 120 combinaciones, con perfiles CPU separados según plan. Los ejemplos de interacción se confirman contra la interfaz y e2e; si no existen, usar equivalente vigente o no aplicable justificado, nunca añadir funcionalidad.

| Pestaña | Acción representativa a confirmar | Condición de fin |
|---|---|---|
| Hoy | Abrir inicio y contenido del día | Contenido útil válido, no skeleton/error. |
| Resumen | Navegar desde Hoy y mostrar resumen | Tarjetas y gráfica si existe, pintadas. |
| Agenda | Cambiar fecha/semana si existe | Fecha y entradas esperadas visibles. |
| Forma | Abrir gráfica y cambiar rango si existe | Datos y gráfica renderizados. |
| Actividad | Listar, filtrar, abrir detalle, comparar si aplica | Lista/contador esperado, detalle o comparación válida. |
| Plan | Abrir plan y navegar semana si existe | Semana y sesiones sintéticas visibles. |
| Artículos | Abrir contenido/lista y navegación interna existente | Contenido esperado visible, sin abrir web externa. |
| Nutrición | Consultar diario/fecha y entradas | Fecha y resumen/entradas esperados. |
| Notas | Listar y consultar nota ficticia; escritura solo si representativa y aislada | Lista o resultado confirmado. |
| Peso | Ver histórico/gráfica y detalle si existe | Histórico esperado y gráfica pintada si aplica. |

Por cada combinación: carga visible, navegación y acción aplicable, métricas web definidas, errores, perfil, timeout y condición de fin. Registrar selector real, datos esperados y condición semántica; no utilizar una espera fija como evidencia de render. Escenarios de escala reutilizan operaciones representativas, no obligan a ejecutar toda matriz en todos los tamaños.

## Matriz M4 — Checklist del auditor independiente

No constituye audit.md ni sustituye la auditoría de Codex. Comprobar en el commit auditado:
- Requisitos FR-001–FR-014 y SC-001–SC-008 contra evidencias reales; tareas sin marcar o excluidas identificadas.
- Guardas fail-closed, instancia propia, sin .env/datos reales/credenciales, Garmin falso, red externa bloqueada y limpieza.
- Diff sin producción/contratos/esquema/optimización; pruebas de regresión y fallos documentados.
- Cobertura M1, M2, cinco tamaños y sync; estado de caché, semántica de resultados y métricas no inventadas.
- Métodos, n, percentiles, separación de perfiles, overhead, repetición, comparabilidad y límites reproducibles.
- Hallazgos y presupuestos ligados a evidencia, pendientes P1–P9 sin cierres falsos, nuevos IDs trazables.
- Handoff, aprobaciones, códigos de comprobación, SHA y validez de auditoría final según reglas; no integrar si queda bloqueo.
