---
description: "Tareas propuestas — auditoría integral de rendimiento 0096"
---

# Tareas: Auditoría integral de rendimiento

**Entrada**: spec.md, plan.md, research.md, data-model.md y quickstart.md de esta carpeta.

**Estado**: plan aprobado por el propietario el 2026-12-10; pendiente iniciar implementación tras las comprobaciones locales de T001. Ninguna tarea ejecutada. [X] solo tras verificación. No cambiar producción, datos reales, contratos ni optimizar.



## Instrucciones de ejecución para Claude Code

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

- [ ] T034 Ejecutar comprobar.py coherencia con fixtures y comprobaciones aplicables (topologia, contrato, reglas, retirado, git, etc.); registrar resultados, exclusiones y motivo; sin base real. (FR-014; SC-007)

  - **Dependencias:** T033.
  - **Acciones:** Inspeccionar cada comprobación antes de ejecutarla para impedir acceso a BD/archivos reales; usar entorno sintético cuando admita. Ejecutar coherencia y controles aplicables de topología, contrato, reglas, retirado, git, etc.; registrar códigos y exclusiones justificadas.
  - **Entregable:** evidencias/verificacion.md con comando exacto, estado, fecha, código y motivo de skip.
  - **Verificación y cierre:** Ejecutar .venv/Scripts/python.exe comprobar.py con subcomandos existentes; confirmar semántica/privacidad previa. Si una comprobación exige datos reales, no lanzarla: documentar bloqueo y alternativa sintética. No afirmar OK de omitidas.

- [ ] T035 Ejecutar comprobar.py ci y frontend api:check, tipos, lint, formato, Vitest, build y Playwright/axe; comprobar PostgreSQL efímero disponible, no considerar skip como éxito de integración. (FR-014; SC-007)

  - **Dependencias:** T034.
  - **Acciones:** Ejecutar suite CI y scripts reales de M3 en entorno aislado, con dependencias fijadas y PostgreSQL efímero disponible; revisar pruebas unitarias, integración, contratos, golden y e2e/axe. Revisar reporte y clasificar fallos.
  - **Entregable:** evidencias/verificacion.md con recuentos, skips y códigos, sin logs privados.
  - **Verificación y cierre:** comprobar.py ci y npm scripts M3; no considerar skip de integración como éxito ni maquillar prueba roja. Corregir harness si es suyo; si defecto de producción, registrar y pedir decisión sin modificar producción.

- [ ] T036 Revisar diez pestañas en navegador sintético, escritorio y 375 px, ambos temas, consola y scroll horizontal; documentar que no se abrió dashboard real. (FR-013, FR-014; SC-007)

  - **Dependencias:** T035.
  - **Acciones:** Revisar las diez pestañas del frontend compilado conectado a fixtures/BD sintética en escritorio y 375 px y ambos temas, contenido válido, navegación, consola y scroll horizontal. Reutilizar Playwright/e2e; revisión manual local cuando corresponda.
  - **Entregable:** evidencias/verificacion.md, matriz de revisión y capturas sintéticas solo si útiles y sanitizadas.
  - **Verificación y cierre:** Confirmar 10×2×2 combinaciones o limitación real; cero errores no esperados y sin scroll horizontal o defecto registrado. No abrir dashboard real; no dar revisión manual por hecha si solo fue automatizada.

- [ ] T037 Verificar diff sin cambios productivos, OpenAPI intacto, evidencias sintéticas sin secretos, ausencia de red y cierre de procesos propios. (FR-013, FR-014; SC-007, SC-008)

  - **Dependencias:** T035,T036.
  - **Acciones:** Revisar git diff origin/main..., archivos modificados, OpenAPI versionado, cambios en esquema/configuración y dependencias, evidencia y logs. Confirmar sin cambios de producción, sin datos privados ni red, recursos propios cerrados. Verificar que pruebas de guardas siguen verdes.
  - **Entregable:** evidencias/verificacion.md con lista de paths, verificación de privacidad, contrato y limpieza.
  - **Verificación y cierre:** git diff --name-status origin/main...; git diff --check; revisar solo archivos del cambio y ejecutar guardas. Si detecta secreto o cambio productivo, parar publicación y resolver conforme a reglas sin comandos destructivos.

- [ ] T038 Actualizar ARQUITECTURA.md y README si cambia uso de pruebas; CHANGELOG.md con spec, ficheros y resultados; actualizar docs/criterios.md (FR y SC con evidencias), docs/fuente/historial.json y regenerar docs/ingenieria-inversa.html con docs/generar.py. (FR-014)

  - **Dependencias:** T037.
  - **Acciones:** Registrar cambios reales en ARQUITECTURA.md, README si cambia uso, CHANGELOG.md, docs/fuente/historial.json y criterios según regla. Generar documentación por mecanismo oficial, no editar a mano HTML generado. Mantener evidencia de FR/SC sin declarar hechos pendientes.
  - **Entregable:** Documentación actualizada conforme a implementación verificada y cierre provisional.
  - **Verificación y cierre:** Ejecutar .venv/Scripts/python.exe docs/generar.py siguiendo mecanismo de fuente; comprobar docs y specs según estado actual. No anticipar cierre antes de auditoría.

- [ ] T039 Revisar pendientes; no marcar resueltos P1–P9 ni 0085/P1. Validar comprobar.py specs, docs y git conforme al estado real. (FR-014)

  - **Dependencias:** T038.
  - **Acciones:** Revisar tabla de pendientes y referencias cruzadas; mantener P1–P9 y 0085/P1 sin cerrar. Asegurar cada SC/FR trazable a evidencia y tarea; identificar cualquier discrepancia pendiente de auditoría.
  - **Entregable:** spec.md, evidencias/verificacion.md y registro de pendientes.
  - **Verificación y cierre:** Ejecutar comprobar.py specs, docs y git según estado real; confirmar estados coherentes y sin pendientes resueltos falsamente. No modificar otras specs salvo referencia exigida por resolución real.

- [ ] T040 Preparar handoff.md y commit de verificación; comprobar transferencia; Codex independiente audita metodología, evidencias, privacidad y equivalencia en audit.md. Corregir y reauditar si procede. (FR-014; SC-008)

  - **Dependencias:** T039.
  - **Acciones:** Preparar commit de verificación y handoff con copia/commit reales, aprobaciones, pruebas, bloqueos y destinatario Codex; validar transferencia. Pedir auditoría independiente en sesión nueva y solo lectura; revisar M4. Aplicar correcciones solo por Claude y reauditar según reglas.
  - **Entregable:** handoff.md y audit.md, informe y veredicto ligado al SHA auditado.
  - **Verificación y cierre:** comprobar.py transferencia y comprobar.py auditoria con rutas reales; auditoría aprobada del commit válido. No autoauditar como independiente ni marcar T040 antes del veredicto. Si bloqueada, respetar límite de ciclos y decisión del propietario.

- [ ] T041 Obtener aprobación del propietario y cerrar spec.md con registro; registrar verificación y actualizar specs/README.md si corresponde, regenerar documentación y comprobar cierre. Si cierre modifica artefactos fuera de audit/handoff, solicitar validación final del commit resultante según procedimiento vigente antes de integrar. (FR-014; SC-008)

  - **Dependencias:** T040.
  - **Acciones:** Solicitar aprobación final del propietario. Cerrar solo si evidencias, criterios, pruebas y auditoría lo permiten. Registrar cierre y actualizar docs/estado del producto; si cambia commit fuera de audit/handoff, aplicar procedimiento de validación final de auditoría sin fingir que el SHA anterior cubre los cambios.
  - **Entregable:** spec.md cerrada, registro y docs finales; audit/handoff válidos según proceso.
  - **Verificación y cierre:** Verificar comprobar.py specs/docs/git y validez del SHA auditado; coordinar marcado T041/T042 con cierre de forma atómica según SDD, no cerrar con tareas pendientes. Si el orden de cierre y auditoría entra en conflicto, resolver según regla vigente y consultar propietario antes de integrar.

- [ ] T042 Resumen de ficheros, commits y pruebas; no push, PR, merge ni etiquetas sin autorización específica. (FR-014)

  - **Dependencias:** T041 (coordinado en el commit de cierre).
  - **Acciones:** Entregar resumen de cambios, commits, resultados, pruebas no ejecutadas, límites y pendientes futuros. Preparar cierre verificable junto con T041; no publicar, abrir PR, fusionar ni etiquetar sin permiso específico.
  - **Entregable:** Resumen de entrega e historial de commits de la rama; estado final de tareas coherente.
  - **Verificación y cierre:** Comprobar diff, git log, estado limpio y coherencia documental; marcar T042 solo al verificar entrega. Integración en main es otra autorización; no ejecutarla aquí.


## Dependencias y orden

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

