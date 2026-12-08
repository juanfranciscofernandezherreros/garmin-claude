# Plan de implementación: Backend único con API y base de datos local

**Carpeta**: specs/0091-backend-api-local/ | **Fecha**: 2026-12-08 | **Spec**: spec.md

**Entrada**: la especificación specs/0091-backend-api-local/spec.md

## Resumen

El backend será el único lugar con lógica de producto, persistencia y cálculo; las operaciones de datos del dashboard se ofrecerán mediante la API local. PostgreSQL en loopback será el único almacenamiento admitido. Se unificarán las operaciones de Notas y Comidas, se trasladarán los comandos de producto a backend y se actualizarán los lanzadores, pruebas y documentación. Supabase y cualquier conexión de base remota dejarán de estar soportados.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Python 3.14 en el entorno virtual del proyecto; JavaScript, Kotlin/Compose y Monkey C permanecen en sus proyectos de presentación y apps offline.

**Dependencias principales**: conservar FastAPI, Pydantic, Uvicorn, pg8000 y garminconnect en sus versiones fijadas por backend/requirements.lock. No añadir ORM, cliente Supabase ni framework nuevo.

**Almacenamiento**: PostgreSQL local en loopback, esquema garmin. GARMIN_DB_URL es la única configuración de conexión; el backend valida el host como localhost, 127.0.0.1 o ::1. No se permite TLS remoto, fallback ni segundo destino.

**Pruebas**: pruebas unitarias, integración con PostgreSQL temporal, contratos API, arquitectura/topología, equivalencia de cálculos, seguridad local, privacidad, navegación web en escritorio y 375 px, paridad de snapshots y comprobar.py ci. No se usa la base de datos personal.

**Plataforma**: Windows 11, PowerShell y Git Bash. API en 127.0.0.1:5182; frontend estático en 127.0.0.1:5180. Lanzadores de Windows conservan el acceso de doble clic.

**Tipo de proyecto**: monorepo local para dashboard de entrenamiento, API, cliente web, generadores de snapshots y apps offline.

**Objetivos de rendimiento**: conservar los límites de latencia de API existentes y no empeorar la navegación al cambiar de pestaña.

**Restricciones**: PostgreSQL local exclusivo; sin servicio remoto de base de datos. No mostrar credenciales, notas, comidas ni datos de salud en logs o servicios externos. La sincronización solo importa datos desde Garmin Connect. No escribir en Garmin Connect sin la confirmación explícita de la política vigente. No modificar objetivos deportivos ni el plan fuera de las acciones solicitadas por el usuario.

**Alcance**: todas las funciones del dashboard y su persistencia; API, capas de negocio, conexiones y schema/migraciones; Notas y Comidas; plan, actividades, forma, peso y báscula; importación Garmin; comandos de producto y snapshots offline; frontend web; APK Cordova, Android nativo y Connect IQ; lanzadores, CI, constitución y documentación. Herramientas de QA, documentación, pruebas y scripts manuales Garmin permanecen en sus directorios de responsabilidad.

## Comprobación de la constitución (Constitution Check)

### Antes de la investigación

- **I. La media maratón manda**: cumple; se conserva el plan y sus cálculos, no se cambian objetivos, ritmos ni carga.
- **II. Privacidad de los datos de salud**: requiere actualización de la regla vigente que aún permite elegir entre PostgreSQL local y Supabase. La spec establece PostgreSQL local exclusivo; filtros por usuario, loopback, secretos y datos sensibles siguen protegidos. La constitución se actualizará en la misma spec.
- **III. Decide el usuario**: cumple; implementación condicionada a la aprobación del plan, y las escrituras hacia Garmin mantienen confirmación explícita.
- **IV. En español**: cumple; artefactos, documentación y mensajes nuevos en español.
- **V. Un solo sitio para cada dato**: cumple; backend como fuente única de cálculos y persistencia, sin duplicar lógica de Notas.
- **VI. Una interfaz, todas las salidas**: cumple; la web consume la API, apps offline consumen snapshots calculados desde PostgreSQL local.
- **VII. Verificado y documentado**: cumple; se planifican pruebas de regresión, criterios, arquitectura, changelog, documentación y revisión visual.
- **VIII. Control de versiones con Git**: cumple; rama refactor/0091-backend-api-local desde origin/main, hooks activos y cambios por fichero.
- **IX. Colaboración entre agentes**: cumple; Codex prepara artefactos y análisis; Claude Code implementa y verifica tras las aprobaciones requeridas.

**Puerta previa**: pasa con el cambio de la constitución incluido en alcance. El principio II actual debe corregirse en esta misma spec antes del cierre; no se añadirá soporte remoto.

### Después del diseño

- **I**: cumple; no se cambia ningún requisito deportivo.
- **II**: cumple tras la actualización de la constitución; todas las operaciones persistentes usarán PostgreSQL local y se mantendrá el filtrado por usuario.
- **III**: cumple; no se expone escritura de Garmin como acción implícita de la API.
- **IV**: cumple; textos y documentos nuevos en español.
- **V**: cumple; API y servicios backend tendrán reglas y cálculos únicos.
- **VI**: cumple; interfaz web por API y apps offline por snapshots locales.
- **VII**: cumple; hay cobertura de pruebas, documentación y comprobación visual en el plan.
- **VIII**: cumple; sin trabajo en main, con cambios de esta spec en su rama.
- **IX**: cumple; implementación posterior corresponde a Claude Code y requiere el plan aprobado.

**Puerta posterior**: pasa; no se detecta incumplimiento sin resolver.

## Decisiones de arquitectura

1. **Backend dueño de la funcionalidad**: API, dominio, cálculos, casos de uso, persistencia e integración Garmin viven en backend/app. Los módulos de producto Python de raíz se trasladan o se dividen; no se dejan fachadas de lógica en raíz.
2. **Comandos dentro del backend**: comandos de operación no apropiados para HTTP (inicio de sesión Garmin, backfill, generación de snapshots y mantenimiento con confirmación) viven en backend/app/cli. Los lanzadores .bat llaman estos comandos desde el entorno virtual.
3. **Un único flujo de Notas**: la API versionada llama a los servicios y repositorios ya existentes. Se elimina el SQL y el servidor de negocio duplicados de notas_local.py. El host estático y el arranque de procesos se asignan al lado del frontend/launcher.
4. **API completa para la interfaz**: se mantienen dashboard, vistas, comparación, plan, sync, notas y comidas; se añaden las operaciones actualmente disponibles solo desde CLI que son seguras para la interfaz, como pesajes y composición corporal. No habrá SQL directo desde frontend.
5. **PostgreSQL local exclusivo**: connection.py requiere GARMIN_DB_URL con host loopback. Desaparecen selección de destino, fallback, TLS remoto, etiquetas de destino, certificado y variables de Supabase del código y configuración activos. Si PostgreSQL no está disponible, se devuelve error saneado y no se cambia de base.
6. **Schema y migraciones**: el esquema completo y las migraciones versionadas se organizan en backend/db. Se conserva la forma del esquema garmin y los datos existentes de PostgreSQL local; los cambios no borran ni recrean tablas con datos.
7. **Frontend y apps offline**: frontend contiene solo presentación, cliente API y ensamblado. El backend calcula las respuestas y snapshots; Cordova, Android y Connect IQ mantienen sus modos offline. La separación backend -> frontend no se invierte mediante imports de producción.
8. **Herramientas fuera del backend de producto**: comprobar.py, docs/generar.py, las pruebas frontend/spec y scripts Garmin manuales permanecen en sus áreas. dashboard_al_dia.py se convierte en comando de producto bajo backend/app/cli; serve.py queda con la herramienta de servidor estático frontend.
9. **Compatibilidad de uso**: se conservan los lanzadores .bat y los flujos cotidianos, actualizando sus rutas. Se retiran los comandos Python de raíz una vez migrados sus usos y documentación.
10. **Historial**: specs cerradas y changelog históricos no se reescriben. La documentación y configuración vigentes solo describen el sistema local.

## Estructura objetivo

- backend/app/api/v1: rutas versionadas por recurso.
- backend/app/domain: entidades, errores y cálculos puros.
- backend/app/services: casos de uso de dashboard, vistas, notas, comidas, plan, peso, báscula, Garmin y snapshots.
- backend/app/repositories: SQL parametrizado y conexiones exclusivamente locales.
- backend/app/integrations: cliente/login Garmin, sincronización y escritura de snapshots.
- backend/app/schemas: contratos de entrada y salida.
- backend/app/config: configuración local y logging saneado.
- backend/app/cli: comandos de producto y operaciones locales explícitas.
- backend/db/schema.sql y backend/db/migrations: esquema y cambios de base versionados.
- backend/tests: unitarias, integración, contratos, golden y rendimiento sintético.
- frontend/src: páginas, componentes, estilos, cliente de API y generador de distribución.
- frontend/tests: comprobaciones de UI y ensamblado.
- scripts/entrenamientos y scripts/material: herramientas manuales protegidas para Garmin.
- docs, specs, comprobar.py y pruebas de proceso: documentación y calidad del repositorio.

## Inventario de traslado y permanencia

- **Trasladar a backend/app/cli o integrar en módulos backend**: backfill_stats.py, datos_bd.py, datos_dashboard.py, garmin_details.py, garmin_login.py, garmin_sync.py, plan_bd.py, coach.py, notas_local.py, build_dashboard.py y dashboard_al_dia.py. build_dashboard.py se divide: cálculo/snapshot al backend y ensamblado/presentación HTML al frontend; notas_local.py se sustituye por launcher estático/API sin lógica SQL duplicada.
- **Mantener fuera por responsabilidad**: comprobar.py; docs/generar.py; frontend/ensamblar.py y frontend/tests; serve.py bajo frontend; scripts/entrenamientos y scripts/material; specs/*/pruebas_*.py.
- **Actualizar**: pyproject y requirements lock del backend, todos los lanzadores .bat, configuración CI y los registros de rutas de Python; README, CLAUDE, AGENTS, reglas, ARQUITECTURA, criterios y sus fuentes generadas. Schema/migraciones actuales de db pasan a backend/db.

## Superficie de API prevista

La forma existente de /api/v1 se mantiene y completa para las operaciones de producto. La API ofrece lectura del dashboard, vistas calculadas, actividades/comparación y plan; CRUD de notas, comidas, pesajes y mediciones de báscula; y sincronización Garmin con opciones limitadas por política. Los contratos concretos quedan en contracts/api-v1.md. Operaciones de credenciales, mantenimiento de histórico y escrituras manuales a Garmin siguen como comandos locales en backend/app/cli cuando no son apropiadas para una petición HTTP.

## Seguimiento de la complejidad

No se justifica introducir framework, ORM, servicio remoto ni microservicio. La separación sigue dentro del monorepo y reutiliza FastAPI, pg8000 y los cálculos ya trasladados. La limpieza de facades elimina, no añade, complejidad.

| Incumplimiento | Por qué hace falta | Alternativa más simple descartada porque |
|---|---|---|
| Ninguno | — | — |

## Registro de aprobación del plan

- 2026-12-08 — el propietario autoriza completar todo el proceso sin nuevas preguntas; se registra la aprobación del plan.
