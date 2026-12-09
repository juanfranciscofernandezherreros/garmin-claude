# Matriz de trazabilidad y disposición propuesta — spec 0095

Base: `origin/main` 4fda04cb62cd4686f35e53d92ce94a3da9f7982f. Auditoría estática; no se abrió `.env`, `.garmin_tokens`, `data/` ni PostgreSQL. Son disposiciones propuestas por Codex, revisables antes de borrar; T001 verificará cada consumidor y resultado antes de ejecutar eliminaciones.

| Ruta | Disposición propuesta | Trazabilidad | Consumidor / motivo y verificación prevista |
|---|---|---|---|
| `.agents/skills/speckit-clarify/SKILL.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.agents/skills/speckit-implement/SKILL.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/hooks/rama-del-cambio.sh` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/launch.json` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/rules/connectiq.md` | Retirar | FR-001, FR-010; SC-001/008 | Regla exclusivamente operativa de Connect IQ. `comprobar.py reglas`. |
| `.claude/rules/git.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/rules/interfaz.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/rules/lanzadores.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/rules/pasar-a-main.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/rules/privacidad.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.claude/skills/dashboard-al-dia/SKILL.md` | Actualizar/conservar | FR-010, FR-011; SC-007/008 | Preservar flujo Spec Kit/Git; quitar solo procedimientos obsoletos. `comprobar.py reglas` y búsqueda final. |
| `.github/workflows/ci.yml` | Actualizar/conservar | FR-011, FR-012; SC-007 | Retirar jobs legacy, mantener controles generales. CI con fixtures sintéticos. |
| `.gitignore` | Actualizar | FR-010, FR-012; SC-001/008 | Eliminar reglas exclusivas sin tocar `.env` real ni credenciales. Diff y privacidad. |
| `.specify/memory/constitution.md` | Actualizar primero | FR-013; SC-008 | VI/VII contradicen producto objetivo; requiere versión mayor 5.0.0. Cambio constitucional registrado antes de retirar clientes. |
| `.specify/templates/overrides/plan-template.md` | Actualizar | FR-010, FR-011, FR-013; SC-007/008 | Plantillas de Spec Kit describen tecnologías retiradas. `comprobar.py reglas` y plantillas nuevas. |
| `.specify/templates/overrides/spec-template.md` | Actualizar | FR-010, FR-011, FR-013; SC-007/008 | Plantillas de Spec Kit describen tecnologías retiradas. `comprobar.py reglas` y plantillas nuevas. |
| `.specify/templates/overrides/tasks-template.md` | Actualizar | FR-010, FR-011, FR-013; SC-007/008 | Plantillas de Spec Kit describen tecnologías retiradas. `comprobar.py reglas` y plantillas nuevas. |
| `.specify/templates/plan-template.md` | Actualizar | FR-010, FR-011, FR-013; SC-007/008 | Plantillas de Spec Kit describen tecnologías retiradas. `comprobar.py reglas` y plantillas nuevas. |
| `.specify/templates/tasks-template.md` | Actualizar | FR-010, FR-011, FR-013; SC-007/008 | Plantillas de Spec Kit describen tecnologías retiradas. `comprobar.py reglas` y plantillas nuevas. |
| `Actualizar dashboard.bat` | Actualizar | FR-003, FR-008; SC-005 | Separar sync Garmin, build y arranque API/React. Tests de lanzadores con procesos interceptados; no sync real. |
| `android/app/build.gradle.kts` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/AndroidManifest.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/datos/Datos.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/MainActivity.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/ActividadPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/AgendaPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/App.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/Comun.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/FichaActividad.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/FichaDia.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/FormaPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/Graficas.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/HoyPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/NotasPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/NutricionPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/PlanPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/ResumenPantalla.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/java/com/misentrenamientos/nativa/ui/Tema.kt` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/res/drawable/ic_pulso.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/res/values/strings.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/res/values/themes.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/app/src/main/res/values-night/themes.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/build.gradle.kts` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/compilar.ps1` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/gradle.properties` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/gradle/wrapper/gradle-wrapper.jar` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/gradle/wrapper/gradle-wrapper.properties` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/gradlew` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/gradlew.bat` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/paridad.json` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `android/settings.gradle.kts` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/compilar.ps1` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/config.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/package.json` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/package-lock.json` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/res/android/icon-background.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/res/android/icon-foreground.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/res/android/icon-monochrome.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `apk/res/build-extras.gradle` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `ARQUITECTURA.md` | Actualizar | FR-010, FR-013, FR-014; SC-008 | Documentación operativa; preservar documentos históricos y regenerar HTML desde fuentes. `comprobar.py docs`, `specs`, historial. |
| `backend/app/cli/dashboard_al_dia.py` | Actualizar | FR-003, FR-008; SC-005 | Separar sync Garmin, build y arranque API/React. Tests de lanzadores con procesos interceptados; no sync real. |
| `backend/app/cli/generar_dashboard.py` | Retirar/refactorizar | FR-002, FR-008; SC-005 | Quitar escrituras HTML y exportación de clientes; retirar CLI si no hay consumidor conectado. Tests backend y búsqueda de llamadas. |
| `backend/app/domain/calculations/actividad.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/calculations/comparar.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/calculations/instantanea.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/calculations/resumen.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/calculations/salud.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/calculations/tipos_actividad.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/entities.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/domain/ports.py` | Conservar/revisar | FR-003, FR-005, FR-006; SC-004 | Dominio/cálculos usados por API; preservar Garmin Connect y pruebas golden. Pruebas unitarias/golden y respuesta API sintética. |
| `backend/app/integrations/snapshot_files.py` | Refactorizar | FR-002, FR-005, FR-006; SC-003/004 | Separar proyección API de exportación; conservar respuestas/cálculos. Pruebas sintéticas API/vistas, ETag y golden. |
| `backend/app/services/dashboard_service.py` | Refactorizar | FR-002, FR-005, FR-006; SC-003/004 | Separar proyección API de exportación; conservar respuestas/cálculos. Pruebas sintéticas API/vistas, ETag y golden. |
| `backend/app/services/snapshot_service.py` | Refactorizar | FR-002, FR-005, FR-006; SC-003/004 | Separar proyección API de exportación; conservar respuestas/cálculos. Pruebas sintéticas API/vistas, ETag y golden. |
| `backend/app/services/sync_service.py` | Revisar | FR-010; SC-008 | Coincidencia candidata; confirmar referencia concreta y actualizarla o documentar por qué se conserva. Búsqueda final y comprobación SDD. |
| `backend/app/services/vistas_service.py` | Refactorizar | FR-002, FR-005, FR-006; SC-003/004 | Separar proyección API de exportación; conservar respuestas/cálculos. Pruebas sintéticas API/vistas, ETag y golden. |
| `backend/app/services/watch_snapshot.py` | Refactorizar | FR-002, FR-005, FR-006; SC-003/004 | Separar proyección API de exportación; conservar respuestas/cálculos. Pruebas sintéticas API/vistas, ETag y golden. |
| `backend/README.md` | Actualizar | FR-010, FR-013, FR-014; SC-008 | Documentación operativa; preservar documentos históricos y regenerar HTML desde fuentes. `comprobar.py docs`, `specs`, historial. |
| `backend/tests/contract/test_openapi.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/fixtures/README.md` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/fixtures/snapshots.json` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/golden/capturar_actividad.js` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/golden/capturar_forma.js` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/golden/casos_coach.json` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/golden/casos_comparar.json` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/golden/casos_salud.json` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/integration/test_snapshot_pagina.py` | Retirar/adaptar | FR-002, FR-006; SC-003/005 | Prueba de página offline; retener solo cobertura del contrato conectado. Contrato de `/api/v1/vistas`. |
| `backend/tests/integration/test_snapshots.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/integration/test_vistas.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/performance/test_local_latency.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/unit/test_actividad.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/unit/test_forma_datos.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `backend/tests/unit/test_pestanas.py` | Conservar/adaptar | FR-005, FR-006, FR-012; SC-003/004 | Prueba/fixture candidato; separar distribución y conservar cálculos/API. Suites backend con fixtures sintéticos. |
| `CLAUDE.md` | Actualizar | FR-010, FR-013, FR-014; SC-008 | Documentación operativa; preservar documentos históricos y regenerar HTML desde fuentes. `comprobar.py docs`, `specs`, historial. |
| `connectiq/compilar.ps1` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/manifest.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/monkey.jungle` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/README.md` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/resources/datos.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/resources/drawables/drawables.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/resources/drawables/icono.png` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/resources/strings/strings.xml` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/source/App.mc` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/source/Datos.mc` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/source/Fechas.mc` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/source/Pantallas.mc` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/source/VistaRapida.mc` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `connectiq/source/VistaTexto.mc` | Retirar | FR-001, FR-010; SC-001 | Árbol operativo de cliente retirado. Ausencia de rutas/dependencias en `comprobar.py ci` y búsqueda final. |
| `docs/criterios.md` | Actualizar | FR-010, FR-013, FR-014; SC-008 | Documentación operativa; preservar documentos históricos y regenerar HTML desde fuentes. `comprobar.py docs`, `specs`, historial. |
| `docs/generar.py` | Actualizar | FR-010, FR-013, FR-014; SC-008 | Documentación operativa; preservar documentos históricos y regenerar HTML desde fuentes. `comprobar.py docs`, `specs`, historial. |
| `frontend/.prettierignore` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/eslint.config.js` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/montaje.py` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/package.json` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/README.md` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/scripts/pack-offline.d.mts` | Retirar | FR-002; SC-001/005 | Empaquetador offline exclusivo. Scripts package y CI sin referencias. |
| `frontend/scripts/pack-offline.mjs` | Retirar | FR-002; SC-001/005 | Empaquetador offline exclusivo. Scripts package y CI sin referencias. |
| `frontend/src/api/errors.ts` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/app/config.ts` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/assets/fonts/inter.json` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/components/common/OfflineIndicator.tsx` | Retirar | FR-002, FR-004; SC-002 | Fuente/indicador/prueba exclusiva del producto offline. Vitest, build y Playwright conectado. |
| `frontend/src/components/common/States.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/components/layout/AppLayout.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/data/snapshot.ts` | Retirar | FR-002, FR-004; SC-002 | Fuente/indicador/prueba exclusiva del producto offline. Vitest, build y Playwright conectado. |
| `frontend/src/data/source.ts` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/features/notas/NotasPage.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/features/nutricion/MealCalendar.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/src/main.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/e2e/full-regression.spec.ts` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/e2e/offline-file.spec.ts` | Retirar | FR-002, FR-004; SC-002 | Fuente/indicador/prueba exclusiva del producto offline. Vitest, build y Playwright conectado. |
| `frontend/tests/fixtures/completo/comparacion.json` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/fixtures/generar.py` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/integration/data/fuentes.test.ts` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/integration/features/actividad.test.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/integration/features/apuntes.test.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/integration/offline/pack-offline.test.ts` | Retirar | FR-002, FR-004; SC-002 | Fuente/indicador/prueba exclusiva del producto offline. Vitest, build y Playwright conectado. |
| `frontend/tests/unit/components/comunes.test.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/unit/components/estados.test.tsx` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `frontend/tests/unit/offline/snapshot.test.tsx` | Retirar | FR-002, FR-004; SC-002 | Fuente/indicador/prueba exclusiva del producto offline. Vitest, build y Playwright conectado. |
| `frontend/vite.config.ts` | Actualizar/conservar | FR-002, FR-004, FR-005, FR-007; SC-002/004 | Conservar React conectado; retirar solo distribución y ramas offline. `npm run test`, `build`, `test:e2e`, axe y diez rutas. |
| `README.md` | Actualizar | FR-010, FR-013, FR-014; SC-008 | Documentación operativa; preservar documentos históricos y regenerar HTML desde fuentes. `comprobar.py docs`, `specs`, historial. |
| `run_sync.bat` | Actualizar | FR-003, FR-008; SC-005 | Separar sync Garmin, build y arranque API/React. Tests de lanzadores con procesos interceptados; no sync real. |
| `scripts/entrenamientos/create_workout_10x400.py` | Conservar | FR-003, FR-015; SC-004 | Herramientas Garmin Connect distintas de Connect IQ; no ejecutar ni alterar escrituras. Revisión estática solamente. |
| `scripts/entrenamientos/create_workout_300_800.py` | Conservar | FR-003, FR-015; SC-004 | Herramientas Garmin Connect distintas de Connect IQ; no ejecutar ni alterar escrituras. Revisión estática solamente. |
| `scripts/entrenamientos/garmin_comun.py` | Conservar | FR-003, FR-015; SC-004 | Herramientas Garmin Connect distintas de Connect IQ; no ejecutar ni alterar escrituras. Revisión estática solamente. |
| `scripts/entrenamientos/README.md` | Conservar | FR-003, FR-015; SC-004 | Herramientas Garmin Connect distintas de Connect IQ; no ejecutar ni alterar escrituras. Revisión estática solamente. |
| `ui/actividad.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/agenda.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/articulos.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/comparar.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/comparar_pruebas.js` | Retirar | FR-009, FR-011; SC-006/007 | Sustituido (auditoría A-03): `comprobar.py coherencia` usa `backend/app/domain/calculations/coherencia.py`; prueba en `backend/tests/unit/test_comprobar_coherencia.py`. |
| `ui/comprobar_coherencia.js` | Retirar | FR-009, FR-011; SC-006/007 | Sustituido (auditoría A-03): `comprobar.py coherencia` usa `backend/app/domain/calculations/coherencia.py`; prueba en `backend/tests/unit/test_comprobar_coherencia.py`. |
| `ui/exportar_app.js` | Retirar | FR-001, FR-009; SC-001/006 | Exportador exclusivo de la aplicación nativa. Búsqueda de importadores y suites backend. |
| `ui/forma.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/formato.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/nutricion.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/peso.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/plan.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/resumen.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/salud.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/tipos.js` | Conservar/migrar | FR-005, FR-009; SC-004/006 | Módulo con consumidor de dominio o pruebas; no eliminar sin equivalencia. Golden tests y suite del consumidor. |
| `ui/vendor/swagger-ui/LICENSE` | Conservar/reubicar | FR-007; SC-003 | Swagger UI local de FastAPI; mantener bundle, CSS y licencia. `backend/tests/contract/test_openapi.py` y `/api/v1/docs`. |
| `ui/vendor/swagger-ui/NOTICE` | Conservar/reubicar | FR-007; SC-003 | Swagger UI local de FastAPI; mantener bundle, CSS y licencia. `backend/tests/contract/test_openapi.py` y `/api/v1/docs`. |
| `ui/vendor/swagger-ui/README.md` | Conservar/reubicar | FR-007; SC-003 | Swagger UI local de FastAPI; mantener bundle, CSS y licencia. `backend/tests/contract/test_openapi.py` y `/api/v1/docs`. |
| `ui/vendor/swagger-ui/swagger-ui.css` | Conservar/reubicar | FR-007; SC-003 | Swagger UI local de FastAPI; mantener bundle, CSS y licencia. `backend/tests/contract/test_openapi.py` y `/api/v1/docs`. |
| `ui/vendor/swagger-ui/swagger-ui-bundle.js` | Conservar/reubicar | FR-007; SC-003 | Swagger UI local de FastAPI; mantener bundle, CSS y licencia. `backend/tests/contract/test_openapi.py` y `/api/v1/docs`. |
| `comprobar.py` | Actualizar | FR-011; SC-007 | Retirar verificadores exclusivos de apps/offline y a�adir guardas de topolog�a. `comprobar.py ci`, arquitectura y contrato. |
| `comprobar_navegador.js` | Actualizar/retirar | FR-007, FR-011; SC-002/007 | Verificar consumidor actual; mantener navegaci�n conectada si se usa y retirar navegaci�n del HTML distribuido. Prueba de servidor/React. |
| `.gitattributes` | Actualizar | FR-010; SC-001/008 | Conserva las reglas de LF de hooks; `ui/vendor/** -text` se ajusta si Swagger se reubica (T022). Diff. |
| `.env.example` | Conservar | FR-012, FR-015; SC-008 | Solo contiene `GARMIN_DB_URL` de ejemplo; sin referencias a apps retiradas. Sin cambios. |
| `Abrir dashboard.bat` | Conservar/revisar | FR-008; SC-005 | Arranca API y React por `servidor_local.py`; no genera nada. Se revisa en T017 junto al servidor. |

## Revisión T001 (Claude Code, 2026-12-09)

Consumidores verificados con `git grep` sobre `origin/main` (sin abrir `.env`, `.garmin_tokens`, `data/` ni la base):

- **Las 168 rutas del inventario tienen fila** (más 3 añadidas arriba: `.gitattributes`, `.env.example`, `Abrir dashboard.bat`; 171 filas).
- **`ui/*.js` salvo `exportar_app.js`**: se conservan. Son el oráculo de las pruebas de equivalencia del dominio Python (`backend/tests/unit/test_*.py` con `backend/tests/golden/capturar_*.js` y `casos_*.json`) y de `comprobar.py` (`coherencia`, `comparar`). Solo se limpian sus comentarios de cabecera que citan al HTML y a `exportar_app.js` (T021).
- **`ui/exportar_app.js`**: consumidores = `comprobar.py` (versión de `datos.json`), `backend/tests/integration/test_snapshots.py` (comparación con Node) y comentarios. Todos son de la app nativa retirada: se retiran con él (T022/T023/T015).
- **`ui/vendor/swagger-ui/`**: consumidor real `backend/app/api/app.py` (`SWAGGER`). Se reubica en T022 a `backend/app/api/vendor/swagger-ui/` y se ajusta `.gitattributes`.
- **`ui/comparar_pruebas.js`**: lo usa `comprobar.py comparar`; se conserva. `ui/comprobar_coherencia.js` se retiró tras la auditoría (A-03): `comprobar.py coherencia` ya usa el dominio Python.
- **Garmin Connect ≠ Connect IQ**: `garminconnect`, `garmin_sync.py`, `garmin_details.py`, `garmin_login.py`, `scripts/entrenamientos/` se conservan sin cambios. Se retiran solo `connectiq/`, `.claude/rules/connectiq.md`, `watch_snapshot.py` y `datos_reloj()`.
- **`snapshot_service`** alimenta `/api/v1/vistas` y `/dashboard`: se extrae/renombra en T005, no se borra.
- **Decisión**: matriz cerrada; se puede empezar T002/T003. Los borrados de clientes (T018) no empiezan hasta T003–T007.


## Revisión final (T029)

Revisada sobre el commit `f5eafe4` (2026-12-09). Todas las rutas retiradas de la matriz ya no están versionadas (`test_retirado.py`, prueba de rutas) y `comprobar.py retirado` no encuentra imports, rutas ni comandos operativos obsoletos. Las coincidencias que quedan son históricas o de la propia guarda y están listadas en `informe-final.md`. Los `ui/*.js` conservados lo son como oráculo de las pruebas de equivalencia.
