# Memoria histórica de Garmin-Claude

Cronología de eventos y decisiones, sacada de los comentarios del código y de la configuración, las entradas fechadas de `CHANGELOG.md`, las specs y el resumen de `docs/fuente/historial.json`. Elaborada el 14/12/2026 sobre `main`.

**Recuento.** 1641 comentarios en 390 ficheros. 483 citan una spec y aparecen en la cronología; de los 1158 restantes, 258 del producto explican una regla o un motivo (apartado 3) y 900 son descriptivos o de pruebas y no se copian.

**Cómo leerlo.** Cada línea lleva `[fichero:líneas]`. Los textos entre citas son los del propio proyecto, recortados si son largos. La fecha de una spec es la que ella declara; un comentario no tiene fecha propia: se coloca en la de la spec que cita, que puede no ser el día en que se escribió. Las fechas son las del proyecto tal como están escritas.

## 1. Hitos

| Fecha | Hito | Decisión | Evidencia |
|---|---|---|---|
| 2026-11-24 | Reglas del proyecto (0001) | Reglas por tema en `.claude/rules/`: unas siempre, otras solo al tocar ciertos ficheros. | [specs/0001-reglas-del-proyecto/spec.md:4] [docs/fuente/historial.json:2] |
| 2026-11-24 | Ingeniería inversa (0022) | Este documento y la auditoría del SDD. | [specs/0022-documentacion-html/spec.md:4] [docs/fuente/historial.json:23] |
| 2026-11-25 | PostgreSQL en Docker (0031) | Base de datos PostgreSQL en Docker que se levanta y se carga al actualizar. | [specs/0031-postgresql-docker/spec.md:4] [docs/fuente/historial.json:32] |
| 2026-11-28 | Todos los datos en la base (0041) | Garmin se guarda y se lee directamente en Supabase: sin ficheros JSON, sin Docker y sin copia local. | [specs/0041-todo-en-supabase/spec.md:4] [docs/fuente/historial.json:39] |
| 2026-11-29 | Datos por usuario (0057) | Todos los datos pertenecen a un usuario con roles (ROLE_USER y ROLE_RUNNER), todavía sin inicio de sesión. | [specs/0057-usuario-y-roles/spec.md:4] [docs/fuente/historial.json:55] |
| 2026-12-06 | Spec Kit (0076) | Spec Kit como proceso de specs: plantillas y constitución en español, 4 cifras y comprobación de los dos formatos. | [specs/0076-incorporar-spec-kit/spec.md:4] [docs/fuente/historial.json:73] |
| 2026-12-06 | Política de Git (0078) | Política de Git: rama por cambio, Conventional Commits, autorización para integrar y etiquetas, en la regla git.md y la constitución 1.1.0. | [specs/0078-politica-git/spec.md:5] [docs/fuente/historial.json:75] |
| 2026-12-08 | Separación backend y frontend (0089) | Backend y frontend separados: cálculos, base, Garmin y API local `/api/v1/` en `backend/`; la página en `frontend/` pinta vistas calculadas en Python. El camino anterior sigue por defecto y la web … | [specs/0089-separacion-backend-frontend/spec.md:5] [docs/fuente/historial.json:85] |
| 2026-12-08 | Base local única y API (0091) | Backend único con API y base de datos local: el PostgreSQL local es la única base; el Python de producto vive en `backend/` (órdenes en `backend/app/cli/`, esquema en `backend/db/`) y la web solo lee … | [specs/0091-backend-api-local/spec.md:5] [docs/fuente/historial.json:87] |
| 2026-12-09 | Se retiran móvil, reloj y HTML sin conexión (0095) | Retirada de las apps del móvil, la del reloj, el HTML sin conexión y los snapshots: la única interfaz es la web de React conectada a la API local; la sincronización solo trae datos de Garmin. … | [specs/0095-eliminar-aplicaciones-antiguas/spec.md:5] [docs/fuente/historial.json:90] |
| 2026-12-10 | Auditoría de rendimiento (0096) | Auditoría de rendimiento con datos inventados (arranque, API, SQL, las diez pestañas, escala y sincronización) y su ampliación: lectura incremental y detalle compacto, vistas sin la ficha de cada … | [specs/0096-auditoria-rendimiento/spec.md:5] [docs/fuente/historial.json:91] |
| 2026-12-13 | Sincronizar el plan con Garmin (0100) | — | [specs/0100-sincronizacion-plan-garmin/spec.md:5] |

## 2. Cronología

### 2026-11-24

**Eventos**

- Corrección del registro de logs (sin spec) [CHANGELOG.md:1185]
- Lanzador con doble clic (sin spec) [CHANGELOG.md:1179]
- Agenda y resumen diario (sin spec) [CHANGELOG.md:1173]
- Documentación completa (sin spec) [CHANGELOG.md:1169]
- Repositorio en GitHub (sin spec) [CHANGELOG.md:1164]
- README (sin spec) [CHANGELOG.md:1159]
- Configuración para Claude (sin spec) [CHANGELOG.md:1152]
- Cuatro skills nuevos (sin spec) [CHANGELOG.md:1145]
- Rutina manual y orden de los skills (sin spec) [CHANGELOG.md:1138]
- Todo el proceso manual: se elimina la tarea programada (sin spec, anterior al SDD) [CHANGELOG.md:1131]
- Cada spec tiene SDD, backlog y plan de tareas (sin spec: cambio del propio proceso) [CHANGELOG.md:1124]
- Reglas del proyecto en `.claude/rules/` (spec 0001) [CHANGELOG.md:1117]
- Scripts de entrenamientos como referencia versionada (spec 0002) [CHANGELOG.md:1109]
- El backlog se actualiza al cerrar cada spec (spec 0003, sustituida por 0004) [CHANGELOG.md:1103]
- Backlog por spec, con estado que sigue a las tareas (spec 0004, sustituye a 0003) [CHANGELOG.md:1097]
- Comprobación automática del dashboard y de las specs (spec 0005) [CHANGELOG.md:1090]
- Plan de entrenamiento en `plan.json` (spec 0006) [CHANGELOG.md:1082]
- Recuperación y pasos como objetos con nombre (spec 0007) [CHANGELOG.md:1075]
- Diseño: jerarquía de Hoy, Agenda compacta y colores de estado (spec 0008) [CHANGELOG.md:1063]
- Decimales con coma en todo el dashboard (spec 0009) [CHANGELOG.md:1056]
- Validación del formato de `plan.json` (spec 0010) [CHANGELOG.md:1048]
- Reglas de Python y lanzadores sin los ficheros de `.venv` (spec 0011) [CHANGELOG.md:1041]
- Módulo común para los scripts de entrenamientos (spec 0012) [CHANGELOG.md:1033]
- Textos de las sesiones en `plan.json` (spec 0013) [CHANGELOG.md:1025]
- Semanas y carreras de `plan.json` como objetos con nombre (spec 0014) [CHANGELOG.md:1017]
- Umbral, VO2 máx, predicciones y peso como objetos con nombre (spec 0015) [CHANGELOG.md:1010]
- Comprobación automática en un navegador sin ventana (spec 0016) [CHANGELOG.md:1001]
- Marcas redondas en el eje de la gráfica de sueño (spec 0017) [CHANGELOG.md:992]
- Tarjetas fijas de la pestaña Plan en `plan.json` (spec 0018) [CHANGELOG.md:984]
- Plantillas para los textos de sesión con datos (spec 0019) [CHANGELOG.md:976]
- Más comprobaciones automáticas: gráficas y tema oscuro, reglas y scripts de entrenamientos (spec 0020) [CHANGELOG.md:960]
- Script de material a `scripts/material/` y decisión sobre reglas pendientes (spec 0021) [CHANGELOG.md:950]
- Ingeniería inversa del proyecto en un HTML y auditoría del SDD (spec 0022) [CHANGELOG.md:932]
- Comprobación automática de que el HTML de ingeniería inversa está al día (spec 0023) [CHANGELOG.md:911]
- Auditoría de los criterios y documentación siempre alineada con las specs (spec 0024) [CHANGELOG.md:890]

**Spec 0001 · reglas-del-proyecto** — cerrada [specs/0001-reglas-del-proyecto/spec.md:4]
- Decisión: Reglas por tema en `.claude/rules/`: unas siempre, otras solo al tocar ciertos ficheros. [docs/fuente/historial.json:2]
- «specs 0001-0076 Spec Kit, desde la spec 0077 (spec 0076)» [comprobar.py:59-60]

**Spec 0002 · scripts-entrenamientos-referencia** — cerrada [specs/0002-scripts-entrenamientos-referencia/spec.md:4]
- Decisión: Scripts de entrenamientos a `scripts/entrenamientos/`, en git y con la protección `--ejecutar`. [docs/fuente/historial.json:3]
- «Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar» [scripts/entrenamientos/create_club_5x1000_progresivo.py:10]
- Además, 7 comentarios repetidos con el mismo texto.

**Spec 0003 · backlog-al-cierre** — sustituida por 0004 [specs/0003-backlog-al-cierre/spec.md:4]
- Decisión: Backlog global y revisión al cierre. Sustituida por la 0004. [docs/fuente/historial.json:4]

**Spec 0004 · backlog-por-spec-con-estado** — cerrada [specs/0004-backlog-por-spec-con-estado/spec.md:4]
- Decisión: Backlog por spec, con un estado que cambia en el momento en que cambia la tarea que lo resuelve. [docs/fuente/historial.json:5]

**Spec 0005 · comprobacion-automatica** — cerrada [specs/0005-comprobacion-automatica/spec.md:4]
- Decisión: `comprobar.py dashboard` y `specs`: HTML roto y specs mal cerradas. [docs/fuente/historial.json:6]
- «Comprobaciones automáticas del proyecto (specs 0005, 0010, 0020, 0023, 0058, 0081 y 0095). Uso: python comprobar.py specs [carpeta_specs] comprueba las specs cerradas de specs/ (o la carpeta dada) python comprobar.py plan [ruta_plan] comprueba el formato del …» [comprobar.py:1-19]

**Spec 0006 · plan-en-json** — cerrada [specs/0006-plan-en-json/spec.md:4]
- Decisión: El plan pasa del código a `plan.json`. [docs/fuente/historial.json:7]

**Spec 0007 · objetos-con-nombre** — cerrada [specs/0007-objetos-con-nombre/spec.md:4]
- Decisión: Recuperación y pasos como objetos con nombre. [docs/fuente/historial.json:8]

**Spec 0008 · diseno-hoy-agenda-colores** — cerrada [specs/0008-diseno-hoy-agenda-colores/spec.md:4]
- Decisión: Diseño: portada de Hoy, Agenda compacta y colores de estado con variables. [docs/fuente/historial.json:9]
- «Próximos días (spec 0008): los dos siguientes con plan» [ui/agenda.js:67]

**Spec 0009 · decimales-con-coma** — cerrada [specs/0009-decimales-con-coma/spec.md:4]
- Decisión: Decimales con coma en todo lo visible. [docs/fuente/historial.json:10]
- «Valor ya redondeado con coma decimal (spec 0009). None → «–».» [backend/app/domain/calculations/formato_es.py:26]
- «Número con d decimales y coma, para los textos del Resumen (spec 0009).» [backend/app/domain/calculations/resumen.py:43]
- «Decimales con coma para mostrar (spec 0009). Las coordenadas SVG siguen con toFixed. valor ya redondeado: solo cambia el separador» [ui/formato.js:7-8]

**Spec 0010 · validar-plan-json** — cerrada [specs/0010-validar-plan-json/spec.md:4]
- Decisión: `comprobar.py plan`: el formato de `plan.json` se valida antes de generar. [docs/fuente/historial.json:11]
- «Validación del formato del plan (spec 0010; en el dominio desde la spec 0096, P3-B). Función pura: recibe el plan y las referencias que salen del código del dashboard (tipos de día y claves de textos) y devuelve los errores y avisos. No imprime, no lee …» [backend/app/domain/plan_validacion.py:1-5]
- «El formato del plan (spec 0010): los errores y avisos, sin escribir nada por la salida estándar (spec 0096, P3-B).» [backend/app/repositories/training_plan.py:68]
- «plan (specs 0010 y 0040)» [comprobar.py:172]

**Spec 0011 · reglas-sin-venv** — cerrada [specs/0011-reglas-sin-venv/spec.md:4]
- Decisión: Reglas de Python y lanzadores sin coger ficheros de `.venv`. [docs/fuente/historial.json:12]
- «Ficheros por nombre para no coger activate.bat ni deactivate.bat de .venv (spec 0011). Un .bat nuevo se añade aquí.» [.claude/rules/lanzadores.md:8]

**Spec 0012 · modulo-comun-entrenamientos** — cerrada [specs/0012-modulo-comun-entrenamientos/spec.md:4]
- Decisión: Módulo común `garmin_comun.py` para los scripts de entrenamientos. [docs/fuente/historial.json:13]
- «Arnés de prueba de los scripts de entrenamientos (specs 0012 y 0020). NO toca Garmin. Ejecuta un script de esta carpeta con --ejecutar, pero: 1. bloquea la red (cualquier conexión lanza un error), y 2. sustituye garminconnect.Garmin por una clase falsa que …» [scripts/entrenamientos/arnes.py:1-10]
- «Piezas comunes de los scripts de entrenamientos (spec 0012). Un script de esta carpeta solo describe el entrenamiento; la protección, el login, los ritmos objetivo y la secuencia subir → programar → enviar están aquí. from garmin_comun import proteger, …» [scripts/entrenamientos/garmin_comun.py:1-10]

**Spec 0013 · textos-de-sesion-a-datos** — cerrada [specs/0013-textos-de-sesion-a-datos/spec.md:4]
- Decisión: Textos fijos de las sesiones a `plan.json → textos`. [docs/fuente/historial.json:14]
- «Forma de los textos del plan y claves que necesita el código (spec 0013).» [backend/app/domain/plan_validacion.py:112]
- «Textos de las sesiones: plan → textos (spec 0013). Aquí solo se decide cuál toca; comprobar.py valida que existan las claves de TS que se usan» [ui/plan.js:4]

**Spec 0014 · semanas-y-carreras-con-nombre** — cerrada [specs/0014-semanas-y-carreras-con-nombre/spec.md:4]
- Decisión: Semanas y carreras de `plan.json` como objetos con nombre. [docs/fuente/historial.json:15]
- «carreras: {fecha, nombre, distancia, provisional} (objetos desde la spec 0014)» [backend/app/domain/plan_validacion.py:181]
- «semanas: {n, lunes, fase, km, larga, clave, cuestas, carrera} (objetos desde la spec 0014)» [backend/app/domain/plan_validacion.py:197]

**Spec 0015 · forma-y-peso-con-nombre** — cerrada [specs/0015-forma-y-peso-con-nombre/spec.md:4]
- Decisión: Umbral, VO2, predicciones y peso como objetos: ya no queda nada leído por posición. [docs/fuente/historial.json:16]

**Spec 0016 · comprobacion-en-navegador** — cerrada [specs/0016-comprobacion-en-navegador/spec.md:4]
- Decisión: Comprobación en un navegador sin ventana en cada generación. [docs/fuente/historial.json:17]

**Spec 0017 · eje-grafica-sueno** — cerrada [specs/0017-eje-grafica-sueno/spec.md:4]
- Decisión: Marcas redondas en el eje de la gráfica de sueño. [docs/fuente/historial.json:18]

**Spec 0018 · tarjetas-plan-a-datos** — cerrada [specs/0018-tarjetas-plan-a-datos/spec.md:4]
- Decisión: Tarjetas fijas de la pestaña Plan a `plan.json`. [docs/fuente/historial.json:19]
- «Tarjetas fijas de la pestaña Plan (spec 0018)» [backend/app/domain/plan_validacion.py:120]

**Spec 0019 · plantillas-textos-con-datos** — cerrada [specs/0019-plantillas-textos-con-datos/spec.md:4]
- Decisión: Plantillas con huecos para los textos con datos. [docs/fuente/historial.json:20]
- «Los que rellena steps() (spec 0019); manana, miercoles, jueves y sabado son la sesión real de otro día (spec 0056). En una sola línea: docs/generar.py la lee de aquí» [backend/app/domain/plan_validacion.py:40-41]
- «Frases y huecos de las plantillas (spec 0019)» [backend/app/domain/plan_validacion.py:156]
- «Plantillas (spec 0019): {hueco} se rellena con el valor dado; un hueco sin valor se deja tal cual para que se vea» [ui/plan.js:6]

**Spec 0020 · mas-comprobaciones** — cerrada [specs/0020-mas-comprobaciones/spec.md:4]
- Decisión: Tema oscuro y gráficas en el navegador, `comprobar.py reglas` y `entrenamientos`. [docs/fuente/historial.json:21]
- «Al cerrar una spec se revisan también las reglas (spec 0020): un .py o .bat nuevo debe estar en la suya» [comprobar.py:164]
- «reglas (spec 0020)» [comprobar.py:258]
- «entrenamientos (spec 0020)» [comprobar.py:1147]

**Spec 0021 · organizacion-material-y-reglas** — cerrada [specs/0021-organizacion-material-y-reglas/spec.md:4]
- Decisión: Script de material a `scripts/material/`; dos ítems de reglas descartados. [docs/fuente/historial.json:22]
- «Script de material (spec 0021): no toca Garmin salvo que se ejecute con --ejecutar raíz del proyecto, donde está .garmin_tokens» [scripts/material/assign_novablast.py:7-8]

**Spec 0022 · documentacion-html** — cerrada [specs/0022-documentacion-html/spec.md:4]
- Decisión: Este documento y la auditoría del SDD. [docs/fuente/historial.json:23]
- «Genera docs/ingenieria-inversa.html desde el repositorio (specs 0022 y 0024). Uso: .venv\Scripts\python.exe docs\generar.py - Texto y diagramas escritos a mano: docs/fuente/cuerpo.html y docs/fuente/diagramas.svg. - Descripción de cada fichero: …» [docs/generar.py:1-14]
- «auditoría por spec (spec 0022)» [docs/generar.py:178]

**Spec 0023 · comprobar-docs** — cerrada [specs/0023-comprobar-docs/spec.md:4]
- Decisión: `comprobar.py docs`: avisa si este documento se queda atrás frente al código. [docs/fuente/historial.json:24]
- «…que el HTML de ingeniería inversa siga al día (spec 0023) y que se cumpla la política de Git (spec 0080) avisa sin bloquear (spec 0099)» [comprobar.py:167-168]
- «docs (spec 0023)» [comprobar.py:1203]

**Spec 0024 · auditoria-criterios** — cerrada [specs/0024-auditoria-criterios/spec.md:4]
- Decisión: Auditoría de los 183 criterios de las specs, con veredicto y prueba; el HTML se genera desde el repositorio y no puede quedar desalineado con las specs. [docs/fuente/historial.json:25]
- «Alineado con el repositorio (spec 0024): el HTML guardado debe ser exactamente el que genera docs/generar.py» [comprobar.py:1261]

### 2026-11-25

**Eventos**

- Sincronizar desde el último día descargado hasta hoy (spec 0025) [CHANGELOG.md:882]
- Navbar fijo arriba y desplegable con ☰ (spec 0026) [CHANGELOG.md:874]
- Navbar superior único, solo texto (spec 0027) [CHANGELOG.md:866]
- Botón ☰ desplegable en pantallas estrechas (spec 0028) [CHANGELOG.md:858]
- Fin de semana: spinning el sábado y rodaje de 10 km el domingo (sin spec) [CHANGELOG.md:851]
- Actividad y Agenda más cortas, y menú ☰ opaco (spec 0029) [CHANGELOG.md:843]
- Hoy más enfocado, Resumen en frases y acabados (spec 0030) [CHANGELOG.md:831]
- Base de datos PostgreSQL en Docker (spec 0031) [CHANGELOG.md:817]
- 5x1000 progresivo de hoy 10 s más suave, en el plan y en el reloj (sin spec) [CHANGELOG.md:810]
- APK de Android con Cordova dentro del proyecto (spec 0032) [CHANGELOG.md:796]
- App nativa en Kotlin y Compose: Hoy, Agenda y Plan (spec 0033) [CHANGELOG.md:783]
- App nativa igual que la de Cordova (spec 0034) [CHANGELOG.md:770]
- Menú inferior en la app nativa (spec 0035) [CHANGELOG.md:763]
- El menú es la única diferencia entre las dos apps (sin spec) [CHANGELOG.md:756]
- Puertos de la vista previa: 5180 y 5181 (sin spec) [CHANGELOG.md:749]
- Histórico de cambios de git en la ingeniería inversa (spec 0036) [CHANGELOG.md:741]

**Spec 0025 · sincronizar-hasta-hoy** — cerrada [specs/0025-sincronizar-hasta-hoy/spec.md:4]
- Decisión: `garmin_sync.py` sincroniza desde el último día descargado hasta hoy, sin huecos. [docs/fuente/historial.json:26]

**Spec 0026 · menu-superior-fijo** — cerrada [specs/0026-menu-superior-fijo/spec.md:4]
- Decisión: Navbar fijo arriba con botón ☰ desplegable por debajo de 992 px; se mantiene la barra inferior del móvil. [docs/fuente/historial.json:27]

**Spec 0027 · menu-iconos-arriba** — cerrada [specs/0027-menu-iconos-arriba/spec.md:4]
- Decisión: Navbar superior único, solo texto, con Forma y Actividad; sin barra inferior ni ☰. [docs/fuente/historial.json:28]

**Spec 0028 · navbar-desplegable** — cerrada [specs/0028-navbar-desplegable/spec.md:4]
- Decisión: Vuelve el botón ☰ desplegable en pantallas estrechas, solo texto. [docs/fuente/historial.json:29]

**Spec 0029 · actividad-agenda-menu** — cerrada [specs/0029-actividad-agenda-menu/spec.md:4]
- Decisión: Actividad de 20 en 20, Agenda con semanas antiguas plegadas y menú ☰ opaco. [docs/fuente/historial.json:30]

**Spec 0030 · hoy-resumen-acabados** — cerrada [specs/0030-hoy-resumen-acabados/spec.md:4]
- Decisión: Hoy con franja «Cómo estás», gráficas de 30 días en Forma, Resumen en frases e iconos de tema. [docs/fuente/historial.json:31]
- «las mismas frases por separado: el Resumen las pinta como lista (spec 0030)» [backend/app/domain/calculations/resumen.py:302]

**Spec 0031 · postgresql-docker** — cerrada [specs/0031-postgresql-docker/spec.md:4]
- Decisión: Base de datos PostgreSQL en Docker que se levanta y se carga al actualizar. [docs/fuente/historial.json:32]
- «Credenciales de la base de datos (spec 0031)» [.gitignore:24]

**Spec 0032 · apk-cordova** — sustituida [specs/0032-apk-cordova/spec.md:4]
- Decisión: APK de Android con Cordova dentro del proyecto, con el mismo HTML que la web en cada generación. [docs/fuente/historial.json:33]
- «Dependencias y compilados de la APK (spec 0032): son de terceros y se regeneran» [comprobar.py:290]

**Spec 0033 · app-nativa-kotlin** — sustituida [specs/0033-app-nativa-kotlin/spec.md:4]
- Decisión: App nativa en Kotlin y Compose (Hoy, Agenda y Plan) con la lógica del plan común en ui/plan.js. [docs/fuente/historial.json:34]
- «Variantes de clase funcional (`fv`). Se usan en `dayPlan()` y `steps()` de ui/plan.js (spec 0033).» [backend/app/domain/plan_validacion.py:11]
- «Lo que el código del dashboard exige al plan (spec 0033, 0013 y 0019; fuera de comprobar.py desde la spec 0096, P3-B). Lee ui/plan.js, que solo se conserva como referencia: los tipos de día (mapa COL) y las claves de textos que usa.» [backend/app/repositories/plan_codigo.py:1-3]
- «App nativa (spec 0033): compilados de Gradle y su wrapper generado (gradlew.bat no es un lanzador nuestro)» [comprobar.py:293]
- «Lógica del plan (spec 0033): qué toca cada día y qué hacer. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Necesita las variables globales PL e iso(). No uses el DOM …» [ui/plan.js:1-2]

**Spec 0034 · app-nativa-paridad** — sustituida [specs/0034-app-nativa-paridad/spec.md:4]
- Decisión: App nativa igual que la de Cordova: siete secciones, cálculos comunes en ui/ y comprobación automática de igualdad. [docs/fuente/historial.json:35]
- «Cálculos de la sección Actividad (spec 0034). Devuelven datos, no HTML. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Necesita D (actividades), RUN(), iso() y wkOf() …» [ui/actividad.js:1-3]
- «Cálculos de la Agenda (spec 0034): valoración de cada día (agVerdict) y datos de los días, semanas y actividades. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). …» [ui/agenda.js:1-2]
- «Cálculos de la sección Forma (spec 0034). Devuelven datos, no HTML. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Necesita PL, D (actividades), RUN() e iso() …» [ui/forma.js:1-3]
- «Formato y fechas (spec 0034): números, tiempos, ritmos y fechas en español, como se ven en el dashboard. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Sin DOM.» [ui/formato.js:1-2]
- «Sección Nutrición (spec 0034) y comida del día en Hoy (spec 0053): cálculos y textos, ya formateados. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Necesita PL, …» [ui/nutricion.js:1-3]
- «macrociclo, fases y pestaña Plan (spec 0034)» [ui/plan.js:121]
- «Cálculos de la sección Resumen (spec 0034). Devuelven datos, no HTML. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Sin DOM.» [ui/resumen.js:1-2]
- «Cálculos de salud de la sección Hoy (spec 0034): recuperación («¿entreno como está previsto?» y «Cómo estás») pasos y calorías y última sincronización. Devuelven datos, no HTML. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las …» [ui/salud.js:1-4]
- «Tipos de actividad de Garmin (spec 0034): [nombre, icono, color]. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Sin DOM.» [ui/tipos.js:1-2]

**Spec 0035 · menu-inferior-nativa** — sustituida [specs/0035-menu-inferior-nativa/spec.md:4]
- Decisión: Menú inferior en la app nativa: cuatro secciones y «Más» con las otras tres. [docs/fuente/historial.json:36]
- «Specs que cita el título de un commit: «spec 0035», «specs 0032 y 0033», «specs 0025, 0026 y 0027».» [docs/generar.py:71]

**Spec 0036 · historico-git** — cerrada [specs/0036-historico-git/spec.md:4]
- Decisión: Histórico de cambios de git en la ingeniería inversa y auditoría sin falsas alarmas. [docs/fuente/historial.json:37]
- «histórico de git (spec 0036)» [docs/generar.py:65]
- «spec 0036» [docs/generar.py:278]

### 2026-11-27

**Eventos**

- Suplementos y agua en la Agenda (sin spec) [CHANGELOG.md:734]
- Sábado 28: rodaje Z2 de 12 km en lugar de spinning (sin spec) [CHANGELOG.md:727]

### 2026-11-28

**Eventos**

- El plan vive en Supabase (spec 0040) [CHANGELOG.md:718]
- Todos los datos en Supabase, sin ficheros JSON (spec 0041) [CHANGELOG.md:711]
- Pestaña Notas (spec 0042) [CHANGELOG.md:704]
- Hoy pasa a la sesión de mañana (spec 0043) [CHANGELOG.md:697]
- Guía de arranque en el README (spec 0044) [CHANGELOG.md:690]
- Los mismos km previstos en todas las pestañas (spec 0045) [CHANGELOG.md:683]
- Un solo skill: dashboard-al-dia (spec 0046) [CHANGELOG.md:676]
- Plan reestructurado hasta la media maratón, con test VAM (sin spec) [CHANGELOG.md:669]
- Reparto de los km de la semana entre los días (spec 0047) [CHANGELOG.md:662]
- Plan rehecho tras el análisis (spec 0048) [CHANGELOG.md:655]
- El dashboard se lee de Supabase al abrirlo (spec 0049) [CHANGELOG.md:648]
- README sin la sección «Tener al día el programa» (sin spec) [CHANGELOG.md:641]
- OpenAPI y Swagger de la API local (spec 0050) [CHANGELOG.md:634]

**Spec 0037 · base-datos-supabase** — descartada [specs/0037-base-datos-supabase/spec.md:5]

**Spec 0040 · plan-en-supabase** — cerrada [specs/0040-plan-en-supabase/spec.md:4]
- Decisión: El plan pasa de plan.json a Supabase, con historial de cambios, validación al guardar y copia local sin conexión. [docs/fuente/historial.json:38]
- «Certificados descargados (specs 0040 y 0091)» [.gitignore:26]
- «El plan de entrenamiento, guardado en la base local (tabla garmin.plan, specs 0040 y 0091). Es la única fuente. Uso: python backend\app\cli\plan.py ver [seccion [clave]] muestra el plan, una sección o una entrada python backend\app\cli\plan.py poner SECCION …» [backend/app/cli/plan.py:1-12]
- «Esquema `garmin` de la base PostgreSQL local (specs 0040 y 0091). Idempotente: se puede volver a aplicar sobre una base con datos; no borra ni recrea tablas (ver README.md).» [backend/db/schema.sql:1-2]

**Spec 0041 · todo-en-supabase** — cerrada [specs/0041-todo-en-supabase/spec.md:4]
- Decisión: Garmin se guarda y se lee directamente en Supabase: sin ficheros JSON, sin Docker y sin copia local. [docs/fuente/historial.json:39]
- «Plantilla de configuración (specs 0041 y 0091). Copia la línea a .env y pon ahí la cadena real. AQUÍ solo el ejemplo: este fichero está en git. La base es la de PostgreSQL de este ordenador: solo se admite localhost, 127.0.0.1 o ::1.» [.env.example:1-3]
- «Los datos de Garmin en la base local, esquema `garmin` (specs 0041 y 0091). El SQL está en app/repositories/garmin_data.py. Pesajes a mano (mandan sobre los de Garmin del mismo día): python backend\app\cli\datos.py pesos lista los apuntados a mano python …» [backend/app/cli/datos.py:1-16]
- «Descarga datos de Garmin Connect y los guarda en la base local (incremental, idempotente; specs 0041 y 0091). Uso: python backend\app\cli\garmin_sync.py [--days N / --since AAAA-MM-DD] [--borrar-eliminadas] Sin argumentos descarga desde el último día guardado …» [backend/app/cli/garmin_sync.py:1-7]
- «Reglas de los pesajes a mano (specs 0041 y 0091): las mismas para la API y para app/cli/datos.py.» [backend/app/services/peso_service.py:1]

**Spec 0042 · notas-supabase** — cerrada [specs/0042-notas-supabase/spec.md:4]
- Decisión: Pestaña Notas tipo agenda, guardada en Supabase a través de un programa local, sin cuentas. [docs/fuente/historial.json:40]
- «Pestaña Notas (spec 0042): las lee y escribe app/repositories/notas.py» [backend/db/schema.sql:84]

**Spec 0043 · hoy-sesion-siguiente** — cerrada [specs/0043-hoy-sesion-siguiente/spec.md:4]
- Decisión: Hoy pasa a la sesión de mañana cuando la de hoy está hecha y lista todo lo realizado. [docs/fuente/historial.json:41]
- «primera tarjeta de Hoy (spec 0043)» [backend/app/domain/calculations/plan_semana.py:32]
- Además, 1 comentarios repetidos con el mismo texto.

**Spec 0044 · guia-de-arranque** — cerrada [specs/0044-guia-de-arranque/spec.md:4]
- Decisión: Guía en el README para arrancar, tener los datos al día y actualizar el programa. [docs/fuente/historial.json:42]

**Spec 0045 · km-semanales-unificados** — cerrada [specs/0045-km-semanales-unificados/spec.md:4]
- Decisión: Los km previstos de cada semana son los mismos en todas las pestañas y en la app nativa. [docs/fuente/historial.json:43]
- «Km de carrera previstos y hechos de cada semana del calendario del plan, por su lunes. Previstos: el total semanal del plan; fuera de sus semanas, la suma de los días (spec 0045).» [backend/app/domain/calculations/instantanea.py:27-29]
- «Km previstos de la semana que empieza el lunes (spec 0045): el total semanal del plan, el mismo que usa el Resumen. Solo fuera de las semanas del plan se suman los días» [ui/plan.js:137-138]

**Spec 0046 · skill-unica** — cerrada [specs/0046-skill-unica/spec.md:4]
- Decisión: Un solo skill, dashboard-al-dia, en lugar de nueve. [docs/fuente/historial.json:44]

**Spec 0047 · reparto-km-por-dias** — cerrada [specs/0047-reparto-km-por-dias/spec.md:4]
- Decisión: La semana tipo reparte todos los km semanales entre los días de carrera. [docs/fuente/historial.json:45]
- «Reparto (spec 0047): lo que no es tirada o carrera se divide entre los demás días de carrera, de modo que sumen el total. De la semana 6 a la 18, si no hay carrera, hay un cuarto día: un rodaje corto el viernes Con «calidad» (spec 0048) el miércoles lleva sus …» [ui/plan.js:66-68]

**Spec 0048 · plan-rehecho** — cerrada [specs/0048-plan-rehecho/spec.md:4]
- Decisión: Plan rehecho: objetivo 2:10 con ritmos coherentes, miércoles visibles, pico de 42 km y como máximo 3 días exigentes. [docs/fuente/historial.json:46]
- ««calidad» (spec 0048): km de la sesión del miércoles; opcional» [backend/app/domain/plan_validacion.py:214]
- «Semana tipo (spec 0048): Lun funcional suave · Mar rodaje · Mié calidad · Jue fuerza o descanso · Vie rodaje suave o Pilates · Sáb larga (o cycling) · Dom libre (o carrera)» [ui/plan.js:64]
- «Desde diciembre, la sesión del miércoles la publica el club cada mes La sesión del plan, visible (spec 0048). Si va al club, se apunta su sesión en «dias»» [ui/plan.js:77-78]

**Spec 0049 · dashboard-en-vivo** — cerrada [specs/0049-dashboard-en-vivo/spec.md:4]
- Decisión: El dashboard se sirve al día desde Supabase al abrirlo, sin regenerar; la generación queda para las apps. [docs/fuente/historial.json:47]

**Spec 0050 · openapi** — cerrada [specs/0050-openapi/spec.md:4]
- Decisión: Descripción OpenAPI de la API local y página Swagger en api/docs, sin nada de internet. [docs/fuente/historial.json:48]
- «Copias de terceros tal cual: sin cambiar los finales de línea, para que su SHA-256 siga valiendo (spec 0050)» [.gitattributes:1]

### 2026-11-29

**Eventos**

- La sincronización recoge cambios y huecos (spec 0051) [CHANGELOG.md:625]
- Hoy dice de cuándo son sus datos y enseña la sesión (spec 0052) [CHANGELOG.md:618]
- Hoy enseña qué comer (spec 0053) [CHANGELOG.md:611]
- Calendario de comidas en Nutrición (spec 0054) [CHANGELOG.md:604]
- Zapatillas, estado de entrenamiento y técnica de carrera (spec 0055) [CHANGELOG.md:597]
- El plan sin contradicciones (spec 0056) [CHANGELOG.md:590]
- Los datos pertenecen a un usuario con roles (spec 0057) [CHANGELOG.md:583]
- Sincronizar con Garmin desde el dashboard (spec 0058) [CHANGELOG.md:576]
- El botón de sincronizar pasa a ser flotante (spec 0058) [CHANGELOG.md:569]
- App del reloj en Connect IQ (spec 0059, en curso) [CHANGELOG.md:562]

**Spec 0051 · sync-cambios-y-huecos** — cerrada [specs/0051-sync-cambios-y-huecos/spec.md:4]
- Decisión: La sincronización actualiza las actividades cambiadas, avisa de las borradas, rellena huecos diarios y reintenta detalles incompletos. [docs/fuente/historial.json:49]
- «Descarga el detalle de cada actividad (vueltas, zonas FC, series, gráficas) y lo guarda en la base local. Idempotente: solo pide los apartados que faltan (spec 0051). Uso: python backend\app\cli\garmin_details.py» [backend/app/cli/garmin_details.py:1-2]
- «Añade o sustituye los apartados que se pasan; el resto del detalle se conserva (spec 0051). `quitar` es el nombre de un apartado que deja de tener sentido.» [backend/app/repositories/garmin_data.py:91-92]

**Spec 0052 · hoy-al-dia** — cerrada [specs/0052-hoy-al-dia/spec.md:4]
- Decisión: Hoy dice de cuándo son sus datos, no recomienda sin señales del día, muestra la última sincronización y los pasos de la sesión. [docs/fuente/historial.json:50]
- «Las señales solo cuentan si son de hoy (spec 0052). Sueño y VFC llevan la fecha del día en que te despiertas. «fresca» dice si el dato es de hoy: si no, se pinta su fecha» [ui/salud.js:12-13]
- «Última sincronización con Garmin (spec 0052). PL.sync: 'AAAA-MM-DDTHH:MM' en hora local, o null» [ui/salud.js:42]

**Spec 0053 · dieta-en-hoy** — cerrada [specs/0053-dieta-en-hoy/spec.md:4]
- Decisión: Hoy enseña qué comer, con un menú de ejemplo por tipo de día y uno nuevo para el día medio. [docs/fuente/historial.json:51]
- «Un menú de ejemplo por tipo de día (spec 0053). Las cantidades son orientativas: no están calculadas para cuadrar» [ui/nutricion.js:13]
- «Qué comer un día (specs 0053 y 0054): null si está fuera del plan. M: dayPlan(). «Hoy sin déficit» solo si la fecha es la de hoy» [ui/nutricion.js:20-21]

**Spec 0054 · calendario-nutricion** — cerrada [specs/0054-calendario-nutricion/spec.md:4]
- Decisión: Calendario de comidas por meses en Nutrición: se pulsa un día y se ve qué comer. [docs/fuente/historial.json:52]
- «todos los días de una vez: sin «hoy», porque la app se puede abrir otro día (spec 0054)» [backend/app/services/proyeccion_vistas.py:400]
- «Calendario de comidas (spec 0054): meses del plan de lunes a domingo (null = hueco de otro mes), el detalle de cada día y el que sale elegido al abrir: hoy; si no está en el plan, el primero que venga o, si no queda, el último. hoy: null para que ningún …» [ui/nutricion.js:35-37]

**Spec 0055 · zapatillas-estado-tecnica** — cerrada [specs/0055-zapatillas-estado-tecnica/spec.md:4]
- Decisión: Zapatillas, estado de entrenamiento y equilibrio de carga de Garmin en Forma, y técnica de carrera en cada actividad. [docs/fuente/historial.json:53]
- «técnica de carrera (spec 0055): cm, ms, cm y %» [backend/app/domain/calculations/datos_garmin.py:11]
- «Zapatillas, estado y equilibrio de carga (spec 0055); None si aún no se han sincronizado» [backend/app/domain/calculations/datos_garmin.py:198]
- «Zapatillas en uso (spec 0055): solo consultas de lectura. None si no hay ninguna. Si faltan los kilómetros de un par, falla todo para no sustituir lo guardado por datos a medias.» [backend/app/services/sync_service.py:173-174]
- «(estado, equilibrio) del último día con datos entre hoy y los 7 anteriores (spec 0055); cada uno puede ser None.» [backend/app/services/sync_service.py:200]
- «Zapatillas, estado y equilibrio de carga de Garmin (spec 0055). Los códigos de Garmin que no estén aquí se enseñan como «Sin traducción»: no se inventa su significado» [ui/forma.js:19-20]
- Además, 1 comentarios repetidos con el mismo texto.

**Spec 0056 · plan-sin-contradicciones** — cerrada [specs/0056-plan-sin-contradicciones/spec.md:4]
- Decisión: Frases que miran el calendario, ritmos de carrera coherentes con 2:10, Resumen al día y plan corregido. [docs/fuente/historial.json:54]
- «Huecos que anuncian otro día (spec 0056). None: el día siguiente; el número es el de getDay() (domingo = 0)» [backend/app/domain/calculations/plan_pasos.py:11]
- «Referencia del plan (spec 0056): el domingo sin carrera ni tirada larga ya se mira la semana siguiente» [backend/app/domain/calculations/resumen.py:65]
- «solo lo que queda desde el día de referencia (spec 0056)» [backend/app/domain/calculations/resumen.py:251]
- «Huecos que anuncian otro día (spec 0056): se rellenan con la sesión real del calendario, así una frase no puede anunciar algo distinto de lo que toca. {manana}: el día siguiente; {miercoles}, {jueves}, {sabado}: el próximo» [ui/plan.js:10-11]

**Spec 0057 · usuario-y-roles** — cerrada [specs/0057-usuario-y-roles/spec.md:4]
- Decisión: Todos los datos pertenecen a un usuario con roles (ROLE_USER y ROLE_RUNNER), todavía sin inicio de sesión. [docs/fuente/historial.json:55]
- «Caracteres especiales en la contraseña: ? -> %3F, @ -> %40, # -> %23, / -> %2F Opcional (spec 0057): de quién son los datos. Solo hace falta si hay más de un usuario en la base. GARMIN_USUARIO=nombre-de-usuario» [.env.example:5-7]
- «El id del usuario activo (spec 0057). Todavía no hay inicio de sesión: es GARMIN_USUARIO o, si no está, el único usuario que haya. Cuando haya login, solo cambia esta función.» [backend/app/repositories/connection.py:196-197]
- «Vuelve al esquema anterior a la spec 0057. Solo con un único usuario: con dos se mezclarían sus datos. Ejecutar dentro de una transacción, junto con el código anterior.» [backend/db/migrations/0057_deshacer.sql:1-2]
- «Spec 0057: los datos pertenecen a un usuario con roles. Se aplica UNA vez sobre el esquema anterior, dentro de una transacción que ya tenga puesto el nombre de usuario (no se escribe en el repositorio): BEGIN; SELECT set_config('garmin.username', :nombre, …» [backend/db/migrations/0057_usuarios.sql:1-4]
- «Usuarios y roles (spec 0057). Cada fila de datos es de un usuario. Todavía no hay inicio de sesión y los roles no dan ni quitan permisos. En una instalación nueva, crea después tu usuario con sus roles: INSERT INTO garmin.users (username) VALUES …» [backend/db/schema.sql:6-10]

**Spec 0058 · sincronizar-desde-el-dashboard** — cerrada [specs/0058-sincronizar-desde-el-dashboard/spec.md:4]
- Decisión: Botón «Sincronizar con Garmin» en el dashboard del ordenador: trae lo último de Garmin y vuelve a leer, sin terminal. [docs/fuente/historial.json:56]
- «servidor (specs 0058 y 0091)» [comprobar.py:1187]

**Spec 0059 · app-del-reloj-connectiq** — descartada [specs/0059-app-del-reloj-connectiq/spec.md:4]

### 2026-11-30

**Eventos**

- Pestaña Peso con la báscula (spec 0060) [CHANGELOG.md:555]
- Calendario de diciembre con cargas reguladas (sin spec) [CHANGELOG.md:548]
- Regla para apuntar el peso y la báscula (spec 0061) [CHANGELOG.md:541]
- El test VAM vuelve al 23 de diciembre (sin spec) [CHANGELOG.md:534]
- Ciclo 1 de carrera (30/11–13/12) con los kilómetros recortados (sin spec) [CHANGELOG.md:527]
- Ciclos de carrera 2 a 10 hasta la media maratón (sin spec) [CHANGELOG.md:520]
- Plan de la media rehecho en 9 ciclos de 14 días (sin spec) [CHANGELOG.md:513]
- Menos kilómetros de enero a abril (sin spec) [CHANGELOG.md:506]
- Días de club en lila en el calendario (spec 0062) [CHANGELOG.md:499]
- Todas las pestañas coherentes con el plan (spec 0063) [CHANGELOG.md:492]
- Agenda de comidas del día (spec 0064) [CHANGELOG.md:485]
- Pestaña Artículos (spec 0065) [CHANGELOG.md:478]
- Un día de diciembre pasa a opcional (sin spec) [CHANGELOG.md:471]
- Ritmo de media, fuerza fija y preparación de las tiradas (sin spec) [CHANGELOG.md:464]
- Vuelta a la versión de máximo 35 km (sin spec) [CHANGELOG.md:457]
- Nuevo objetivo para la media (sin spec) [CHANGELOG.md:450]
- Regla de revisión de la media (spec 0066) [CHANGELOG.md:443]
- Media mañana en los menús de ejemplo (spec 0067) [CHANGELOG.md:436]
- VO2 máx. y predicciones de carrera por día (spec 0068) [CHANGELOG.md:429]
- Repasar siempre las actividades de los últimos 7 días (spec 0069) [CHANGELOG.md:422]
- Contradicciones entre pestañas (spec 0070) [CHANGELOG.md:415]
- Reglas de revisión de pestañas y de «pásalo» (spec 0071) [CHANGELOG.md:408]

**Spec 0060 · composicion-corporal-bascula** — cerrada [specs/0060-composicion-corporal-bascula/spec.md:4]
- Decisión: Pestaña Peso con la composición corporal de la báscula (tabla `bascula`), apuntada con `datos_bd.py bascula` y revisada los lunes. [docs/fuente/historial.json:57]
- «Campos de la báscula (spec 0060): (mínimo, máximo, decimales). Los mismos límites que la tabla.» [backend/app/repositories/garmin_data.py:18]
- «Mediciones de la báscula (specs 0060 y 0091). Todos los campos son opcionales: lo que no llega se conserva.» [backend/app/schemas/bascula.py:1]
- «Reglas de la báscula (specs 0060 y 0091): los límites son los de la tabla. El peso queda también como pesaje a mano.» [backend/app/services/bascula_service.py:1]
- «Spec 0060: mediciones de la báscula (composición corporal), una fila por usuario y día. Idempotente.» [backend/db/migrations/0060_bascula.sql:1-2]
- «Mediciones de la báscula (spec 0060)» [backend/db/schema.sql:50]
- «Cálculos de la pestaña Peso (spec 0060): mediciones de la báscula (composición corporal). Devuelve datos, no HTML. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). …» [ui/peso.js:1-4]

**Spec 0061 · regla-del-peso** — cerrada [specs/0061-regla-del-peso/spec.md:4]
- Decisión: Regla `peso.md`: el peso y la báscula se apuntan siempre igual, con `datos_bd.py bascula`. [docs/fuente/historial.json:58]

**Spec 0062 · dias-de-club-en-lila** — cerrada [specs/0062-dias-de-club-en-lila/spec.md:4]
- Decisión: Los días de club salen en lila fuerte en el calendario del plan. [docs/fuente/historial.json:59]
- «¿Día de entrenamiento con el club? Se marca en lila en el calendario (spec 0062)» [ui/plan.js:175]

**Spec 0063 · coherencia-de-pestanas** — cerrada [specs/0063-coherencia-de-pestanas/spec.md:4]
- Decisión: Todas las pestañas coherentes con el plan: un solo sitio para cada dato, comprobación de contradicciones y avisos. [docs/fuente/historial.json:60]
- «Contradicciones entre pestañas (spec 0063). Traslado de coherencia() de ui/plan.js (spec 0089, T015), sin cambios de lógica ni de frases. Solo stdlib. Equivalencia probada con casos_plan_resto.json.» [backend/app/domain/calculations/coherencia.py:1-3]
- «Los textos que el dashboard no puede suplir (spec 0063).» [backend/app/domain/calculations/datos_garmin.py:87]
- «(día de la semana 0–6 o None, texto) de la sesión clave: el día es el que tiene en el calendario (spec 0063).» [backend/app/domain/calculations/plan.py:35]
- «El objetivo de la media y la meta de peso vienen del plan (textos.objetivo, spec 0063)» [backend/app/domain/calculations/resumen.py:22]
- «Los huecos del objetivo (spec 0063): se pueden escribir en cualquier texto del plan.» [backend/app/domain/plan_formato.py:31]
- «Objetivo, bloques, semana tipo y periodos sin déficit (spec 0063).» [backend/app/domain/plan_validacion.py:46]
- «Contradicciones entre pestañas (spec 0063), con coherencia() del dominio Python (spec 0095): la misma lógica que enseña la web, sin Node ni ui/*.js. datos: el PL ya montado; ruta: un plan en un fichero JSON; sin nada, el de la base local.» [comprobar.py:185-188]
- «La meta de peso viene del plan (textos.objetivo, spec 0063)» [ui/nutricion.js:4]
- «La previsión va desde el primer día que puede tener déficit hasta la media del plan (spec 0063)» [ui/nutricion.js:64]
- «Sin déficit (spec 0063): toda semana con una carrera del plan y los periodos de textos.sin_deficit» [ui/plan.js:105]
- «El objetivo, los bloques y la semana tipo viven en el plan (textos, spec 0063)» [ui/plan.js:122]
- «coherencia entre pestañas (spec 0063)» [ui/plan.js:147]

**Spec 0064 · agenda-de-comidas** — cerrada [specs/0064-agenda-de-comidas/spec.md:4]
- Decisión: Agenda de comidas del día en Nutrición, guardada en Supabase. [docs/fuente/historial.json:61]
- «1 desayuno … 5 cena, 6 otro (spec 0064).» [backend/app/services/apuntes_service.py:22]
- «Spec 0064: agenda de comidas del día. La lee y escribe app/repositories/comidas.py. Idempotente.» [backend/db/migrations/0064_comidas.sql:1-2]
- «Agenda de comidas (spec 0064): la lee y escribe app/repositories/comidas.py» [backend/db/schema.sql:94]

**Spec 0065 · pestana-articulos** — cerrada [specs/0065-pestana-articulos/spec.md:4]
- Decisión: Pestaña Artículos con «Los cuatro entrenamientos clave». [docs/fuente/historial.json:62]
- «Forma de textos.articulos (spec 0065). La parte es opcional.» [backend/app/domain/plan_validacion.py:74]
- «Pestaña Artículos (spec 0065): prepara el contenido de textos.articulos. Sin DOM. Necesita PL, dayPlan() e iso().» [ui/articulos.js:1-2]

**Spec 0066 · regla-revision-media** — cerrada [specs/0066-regla-revision-media/spec.md:4]
- Decisión: Regla `revision-media.md`: la revisión del objetivo de la media se hace siempre igual cuando se pide. [docs/fuente/historial.json:63]

**Spec 0067 · media-manana-en-menus** — cerrada [specs/0067-media-manana-en-menus/spec.md:4]
- Decisión: Media mañana en los tres menús de ejemplo de Nutrición y Hoy. [docs/fuente/historial.json:64]

**Spec 0068 · vo2-y-predicciones-diarias** — cerrada [specs/0068-vo2-y-predicciones-diarias/spec.md:4]
- Decisión: VO2 máx. y predicciones de carrera por día en Forma. [docs/fuente/historial.json:65]
- «{fecha, valor} del VO2 máx. (spec 0068).» [backend/app/domain/calculations/datos_garmin.py:168]
- «VO2 max y predicciones de carrera por día (spec 0068), más la predicción de hoy: último año» [backend/app/services/sync_service.py:316]

**Spec 0069 · repasar-actividades-7-dias** — cerrada [specs/0069-repasar-actividades-7-dias/spec.md:4]
- Decisión: La sincronización repasa siempre las actividades de los últimos 7 días. [docs/fuente/historial.json:66]
- «días en los que se buscan cambios y borrados días en los que se buscan datos diarios que falten días cuyas actividades se vuelven a bajar completas aunque no cambien (spec 0069)» [backend/app/services/sync_service.py:29-31]
- «Las de los últimos días se repasan enteras aunque no cambien: Garmin recalcula VO2, carga, efecto… (spec 0069)» [backend/app/services/sync_service.py:116]

**Spec 0070 · contradicciones-pestanas** — cerrada [specs/0070-contradicciones-pestanas/spec.md:4]
- Decisión: Corrige cuatro contradicciones entre pestañas (peso, predicción, Agenda y Forma). [docs/fuente/historial.json:67]
- «Estado de entrenamiento y cargas de Garmin (sin la tendencia, spec 0070). None sin estado.» [backend/app/domain/calculations/forma_datos.py:100]
- ««hace 3 meses» = 90 días, igual que Forma (ago(P, 90) en ui/forma.js; spec 0070)» [backend/app/domain/calculations/resumen.py:178]
- «Si el día siguiente es hoy y ya hay algo hecho, el consejo sobra: la sesión está en la tarjeta de hoy (spec 0070)» [ui/agenda.js:53]
- «Garmin manda la tendencia como un número sin documentar: no se interpreta ni se enseña (spec 0070)» [ui/forma.js:37]
- «Lo que dice el plan y, al lado, lo que prevé esta misma pestaña con el gasto de Garmin (spec 0070)» [ui/nutricion.js:82]

**Spec 0071 · reglas-revision-y-pasar** — cerrada [specs/0071-reglas-revision-y-pasar/spec.md:4]
- Decisión: Reglas `revision-pestanas.md` y `pasar-a-main.md`: revisar las pestañas y pasar un cambio a main siempre igual. [docs/fuente/historial.json:68]

### 2026-12-01

**Eventos**

- Sesiones de pista de diciembre en el reloj (sin spec) [CHANGELOG.md:401]
- X45 de movilidad del 30/11 y Strong de hoy en el plan (sin spec) [CHANGELOG.md:394]
- Diciembre del plan igual que Villalba y que la pista cargada en Garmin (sin spec) [CHANGELOG.md:387]
- Pista de diciembre sin paso de técnica (sin spec) [CHANGELOG.md:380]
- Todo pensado para la Media Maratón de Madrid, en CLAUDE.md (sin spec) [CHANGELOG.md:373]
- Rodajes hasta la media con cuestas, club los miércoles y gym por confirmar (sin spec) [CHANGELOG.md:366]
- Cuarto día de carrera: trote después del gym del viernes (sin spec) [CHANGELOG.md:359]
- Martes de DIF suave en vez de yoga (sin spec) [CHANGELOG.md:351]
- Semana del 14/12 como «Competición» (sin spec) [CHANGELOG.md:344]

### 2026-12-03

**Eventos**

- Colores para las fases «Transición» y «Pico específico» (spec 0072) [CHANGELOG.md:337]
- Script `dashboard_al_dia.py` (spec 0073) [CHANGELOG.md:330]
- Los jueves, día «Suave» de comida (spec 0074) [CHANGELOG.md:323]
- Pista del 9/12 suave en Garmin, igual que el plan (sin spec) [CHANGELOG.md:316]

**Spec 0072 · colores-fases-plan** — cerrada [specs/0072-colores-fases-plan/spec.md:4]
- Decisión: Colores de las fases «Transición» y «Pico específico» en el plan, para que la coherencia pase sin errores de color. [docs/fuente/historial.json:69]

**Spec 0073 · script-dashboard-al-dia** — cerrada [specs/0073-script-dashboard-al-dia/spec.md:4]
- Decisión: `dashboard_al_dia.py`: los pasos del skill dashboard-al-dia en un solo comando, y el skill lo usa. [docs/fuente/historial.json:70]
- «Sincroniza Garmin Connect con la base local: garmin_sync.py y garmin_details.py en un solo comando (specs 0073 y 0095). Uso: .venv\Scripts\python.exe backend\app\cli\dashboard_al_dia.py 1. Actividades y métricas: garmin_sync.py, sin argumentos (nunca …» [backend/app/cli/dashboard_al_dia.py:1-11]

**Spec 0074 · jueves-dieta-suave** — cerrada [specs/0074-jueves-dieta-suave/spec.md:4]
- Decisión: Los jueves, día Suave de comida salvo series, tirada larga o carrera. [docs/fuente/historial.json:71]
- «Los jueves son el día con menos movimiento del usuario: comida «Suave» salvo sesión dura (spec 0074). getDay(): 4 = jueves» [ui/plan.js:111]

### 2026-12-06

**Eventos**

- Conexión cortada por el navegador, sin traza en la ventana (spec 0075) [CHANGELOG.md:309]
- Spec Kit como proceso de specs (spec 0076) [CHANGELOG.md:302]
- La comprobación de reglas no mira las copias de trabajo (spec 0077) [CHANGELOG.md:295]
- Pendientes de las specs 0075, 0076 y 0077 descartados (sin spec) [CHANGELOG.md:288]
- Política de Git en la constitución (spec 0078) [CHANGELOG.md:281]
- CLAUDE.md corto como memoria técnica (spec 0079) [CHANGELOG.md:274]
- La política de Git se cumple sola (spec 0080) [CHANGELOG.md:267]
- Comparar entrenamientos (spec 0081) [CHANGELOG.md:260]

**Spec 0075 · conexion-cortada-sin-traza** — cerrada [specs/0075-conexion-cortada-sin-traza/spec.md:4]
- Decisión: Si el navegador corta la conexión, el programa del dashboard no intenta contestar ni imprime trazas. [docs/fuente/historial.json:72]

**Spec 0076 · incorporar-spec-kit** — cerrada [specs/0076-incorporar-spec-kit/spec.md:4]
- Decisión: Spec Kit como proceso de specs: plantillas y constitución en español, 4 cifras y comprobación de los dos formatos. [docs/fuente/historial.json:73]
- «Spec cerrada con Spec Kit (spec 0076): tareas marcadas, nada sin aclarar, cierre registrado y pendientes citados en hecho.» [comprobar.py:104]
- «Spec Kit numera con 3 cifras de serie: el proyecto lo cambia a 4 (spec 0076) y una actualización podría deshacerlo» [comprobar.py:132]
- «Spec Kit (spec 0076): sus scripts son de terceros y los cubre su propia instalación, no las reglas» [comprobar.py:283]
- ««**Estado:** x» en el SDD antiguo y «**Estado**: x» en la plantilla de Spec Kit (spec 0076)» [docs/generar.py:135]
- «Criterios de un spec.md: [(id, texto)]. Las líneas siguientes con sangría forman parte del criterio. SDD antiguo: «- [x] CA1 — …». Spec Kit (spec 0076): los criterios de éxito «- **SC-001**: …».» [docs/generar.py:142-144]
- «Spec Kit (spec 0076): lo que trae de serie se describe solo; lo que cambia el proyecto va en ficheros.json» [docs/generar.py:261]

**Spec 0077 · reglas-sin-worktrees** — cerrada [specs/0077-reglas-sin-worktrees/spec.md:5]
- Decisión: La comprobación de reglas no mira las copias de trabajo, las specs de Spec Kit a medio hacer no dan error y las cerradas se comprueban en la documentación. [docs/fuente/historial.json:74]
- «Spec Kit crea los ficheros por fases (spec.md, plan.md, tasks.md): a medio hacer solo hace falta spec.md, y el resto se exige al cerrarla, más abajo (spec 0077, FR-006). Una carpeta con tareas.md o backlog.md es del SDD antiguo y lleva sus tres ficheros …» [comprobar.py:146-148]
- «Copias de trabajo de las sesiones de Claude (spec 0077): son otros checkouts del repositorio, no ficheros de este. Dentro de una copia, su raíz es la propia copia y no tiene .claude/worktrees/.» [comprobar.py:286-287]
- «Los dos formatos de estado, el antiguo y el de Spec Kit (spec 0077, FR-007)» [comprobar.py:1250]
- «Spec Kit desde la spec 0077 (spec 0076)» [docs/generar.py:220]

**Spec 0078 · politica-git** — cerrada [specs/0078-politica-git/spec.md:5]
- Decisión: Política de Git: rama por cambio, Conventional Commits, autorización para integrar y etiquetas, en la regla git.md y la constitución 1.1.0. [docs/fuente/historial.json:75]
- «desde este paso a main, cada merge lleva su etiqueta (spec 0078)» [comprobar.py:338]

**Spec 0079 · claude-md-corto** — cerrada [specs/0079-claude-md-corto/spec.md:5]
- Decisión: CLAUDE.md corto como memoria técnica; las reglas de producto en la constitución 2.0.0, que manda, y el estado del producto en specs/README.md. [docs/fuente/historial.json:76]

**Spec 0080 · git-obligatorio** — cerrada [specs/0080-git-obligatorio/spec.md:5]
- Decisión: La política de Git se cumple sola: extensión git de Spec Kit, bloqueo de Claude Code, hooks de Git (`.githooks/`) y `comprobar.py git`; constitución 2.1.0. [docs/fuente/historial.json:77]
- «Bloqueo de Claude Code (spec 0080, regla .claude/rules/git.md): antes de Edit, Write o NotebookEdit, un fichero de este repositorio que no esté ignorado por git solo se puede tocar en una rama de cambio. Sale con 2 y el motivo para que Claude Code no lo …» [.claude/hooks/rama-del-cambio.sh:2-5]
- «Scripts sh (spec 0080): siempre con LF, también en Windows, o sh no los ejecuta» [.gitattributes:4]
- «Exige Conventional Commits con el número de la spec de la rama (spec 0080, regla git.md).» [.githooks/commit-msg:2]
- «Expresiones de la política de Git (regla .claude/rules/git.md, spec 0080). Las comparten los hooks de Git y el bloqueo de Claude Code; comprobar.py git avisa si cambian.» [.githooks/comun.sh:1-2]
- «Rechaza commits fuera de una rama de cambio (spec 0080, regla git.md).» [.githooks/pre-commit:2]
- «Rechaza subir directamente a main o master (spec 0080, regla git.md): a main se llega con una PR y el «pásalo».» [.githooks/pre-push:2]
- «Caché de las extensiones de Spec Kit (spec 0080)» [.gitignore:36]
- «git (spec 0080)» [comprobar.py:331]
- «Lo que los hooks no pueden ver o se ha saltado: hooks activos, ramas, mensajes y etiquetas (spec 0080).» [comprobar.py:348]

**Spec 0081 · comparar-entrenamientos** — cerrada [specs/0081-comparar-entrenamientos/spec.md:5]
- Decisión: Comparar entrenamientos en la pestaña Actividad: dos actividades del mismo deporte, diferencias respecto a la más antigua, colores solo con condiciones parecidas, resumen local y «Copiar para Claude» (`ui/comparar.js`, `comprobar.py comparar`). [docs/fuente/historial.json:78]
- «Comparar entrenamientos (spec 0081, T015). Traslado de ui/comparar.js: métricas por deporte, diferencias, colores, avisos, resumen por reglas y texto para copiar en Claude. Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con …» [backend/app/domain/calculations/comparar.py:1-5]
- «Umbrales de la tabla de interpretación (supuestos de la spec 0081)» [backend/app/domain/calculations/comparar.py:13]
- «Los textos de una fila ya formateados, como los pinta la web (spec 0081).» [backend/app/services/vistas_service.py:40]
- «Pruebas de ui/comparar.js (spec 0081) con ui/comparar_pruebas.js: diferencias, colores, avisos y resumen.» [comprobar.py:211]
- «Comparar entrenamientos (spec 0081): métricas por deporte, diferencias respecto a la actividad más antigua, colores, avisos, resumen por reglas y texto para copiar en Claude. Devuelve datos y textos, no HTML. Sin DOM y sin red. comprobar.py comparar lo prueba …» [ui/comparar.js:1-4]
- «Umbrales de la tabla de interpretación (supuestos de la spec 0081), en un solo sitio» [ui/comparar.js:5]
- «Pruebas de ui/comparar.js (spec 0081). Lo lanza `comprobar.py comparar`: node ui/comparar_pruebas.js Carga formato.js, tipos.js y comparar.js como en el dashboard y comprueba los casos de la spec. Imprime JSON {errores, casos}.» [ui/comparar_pruebas.js:1-2]

### 2026-12-07

**Eventos**

- Gobernanza multiagente Codex y Claude (spec 0082) [CHANGELOG.md:253]
- Handoff verificable entre agentes (spec 0084) [CHANGELOG.md:246]
- Integración continua y calidad automática (spec 0085) [CHANGELOG.md:239]
- Auditoría independiente de las implementaciones (spec 0086, en curso) [CHANGELOG.md:232]
- Base de datos elegida en .env: Supabase o PostgreSQL local (spec 0088) [CHANGELOG.md:225]

**Spec 0082 · gobernanza-multiagente** — cerrada [specs/0082-gobernanza-multiagente/spec.md:5]
- Decisión: Gobernanza multiagente: Codex analiza y planifica y Claude Code implementa y verifica con un solo proceso SDD (`AGENTS.md`, constitución 2.2.0, integración `codex` de Spec Kit en `.agents/skills/`, commits automáticos de Spec Kit desactivados) y transferencia manual por la rama y los artefactos. [docs/fuente/historial.json:79]
- «Caché del catálogo de integraciones de Spec Kit (spec 0082)» [.gitignore:38]

**Spec 0084 · flujo-handoff** — cerrada [specs/0084-flujo-handoff/spec.md:5]
- Decisión: Handoff verificable entre agentes: `handoff.md` versionado por spec y `comprobar.py transferencia`, que valida rama, copia, hooks, commit base, aprobaciones, siguiente tarea y copias concurrentes antes de editar; 26 escenarios aislados en `pruebas_transferencia.py`. [docs/fuente/historial.json:80]
- «transferencia (spec 0084)» [comprobar.py:416]
- «Valida un handoff contra la copia y la rama activas (spec 0084).» [comprobar.py:441]

**Spec 0085 · ci-calidad-automatica** — cerrada [specs/0085-ci-calidad-automatica/spec.md:5]
- Decisión: Integración continua: `comprobar.py ci` (matriz única con obligatorias y opcionales, `OK`/`ERROR`/`OMITIDA`, fallo ante omisión obligatoria) y `.github/workflows/ci.yml` en cada PR contra `main`, sin credenciales ni datos, con el check «CI / calidad obligatoria». [docs/fuente/historial.json:81]
- «Matriz de CI (spec 0085): ejecuta `comprobar.py ci`, la misma matriz que en local. Sin credenciales ni datos: .env, .garmin_tokens y data/ están fuera de git y aquí no se piden secretos. Check estable para el ruleset de main (sin activar todavía, 0085/P1): …» [.github/workflows/ci.yml:1-3]
- «Dependencias de la matriz de CI (specs 0085 y 0089): el lock del backend, con versiones exactas y huellas. Incluye garminconnect (se usa sin red ni cuenta) y pg8000 (CI no tiene credenciales ni abre ninguna base real).» [ci/requirements.txt:1-2]
- «encadenar=False (matriz de CI, spec 0085): sin reglas, docs ni git, que la matriz ejecuta aparte.» [comprobar.py:125]
- «El checkout de una PR en GitHub Actions deja HEAD suelto: la rama es la de la PR (spec 0085)» [comprobar.py:380]
- «ci (spec 0085)» [comprobar.py:915]
- «La matriz de CI (spec 0085): la misma en local y en GitHub Actions. Sale con 0 solo si todas las obligatorias están en OK. Sin credenciales ni datos: las que los necesitan son opcionales y se omiten.» [comprobar.py:1131-1132]

**Spec 0086 · auditoria-independiente** — descartada [specs/0086-auditoria-independiente/spec.md:5]
- Decisión: Auditoría independiente: Codex revisa en solo lectura y emite `audit.md`; `comprobar.py auditoria` valida hallazgos, veredicto, riesgo, ciclos y vigencia del commit, con pruebas en un repositorio temporal dentro de la matriz de CI. [docs/fuente/historial.json:82]
- «auditoria (spec 0086)» [comprobar.py:527]
- «Puerta de integración (spec 0086): sale con 0 solo si el informe es válido, vigente y aprueba. Solo lee.» [comprobar.py:633]

**Spec 0087 · base-datos-local** — sustituida por 0088 [specs/0087-base-datos-local/spec.md:5]
- Decisión: Base de datos local configurable: sustituida por la 0088 antes de implementarse (alcance, motor y TLS sin decidir). [docs/fuente/historial.json:83]

**Spec 0088 · base-datos-local** — cerrada [specs/0088-base-datos-local/spec.md:5]
- Decisión: Base seleccionable en `.env`: `GARMIN_DB_URL` (PostgreSQL 19 local o Supabase) manda sobre `SUPABASE_DB_URL` para dashboard, plan, notas y sincronización; sin TLS solo en loopback, sin respaldo a otra base y errores sin la cadena; pruebas en `pruebas_conexion.py` dentro de la matriz de CI. [docs/fuente/historial.json:84]
- «La conexión solo admite la base local (specs 0088 y 0091). .env ficticio y pg8000 falso: ni red ni .env real.» [backend/tests/unit/test_conexion.py:1]

### 2026-12-08

**Eventos**

- Backend y frontend separados (spec 0089) [CHANGELOG.md:218]
- Cambiar de pestaña sin recalcular cuando nada ha cambiado (spec 0090) [CHANGELOG.md:211]
- Backend único con API y base de datos local (spec 0091) [CHANGELOG.md:203]
- Modernización del frontend: fixtures y referencia previa (spec 0093, en curso) [CHANGELOG.md:197]

**Spec 0089 · separacion-backend-frontend** — cerrada [specs/0089-separacion-backend-frontend/spec.md:5]
- Decisión: Backend y frontend separados: cálculos, base, Garmin y API local `/api/v1/` en `backend/`; la página en `frontend/` pinta vistas calculadas en Python. El camino anterior sigue por defecto y la web conectada se activa con `GARMIN_LEGACY_DASHBOARD=0`. [docs/fuente/historial.json:85]
- «Página del frontend conectado (spec 0089): se genera al abrirlo» [.gitignore:14]
- «Abre el dashboard (API y frontend en este ordenador, specs 0089 y 0091). Deja la ventana abierta mientras lo uses.» [Abrir dashboard.bat:2]
- «Documentación de la API (spec 0089, T041): OpenAPI generado y Swagger local en /api/v1/docs. La aplicación la crea app.main (decisiones §3); aquí solo se describe. Swagger usa los dos ficheros que ya están en el proyecto (spec 0050), con rutas fijas y sin …» [backend/app/api/app.py:1-6]
- «Errores de la API (spec 0089, T006). Sin dependencias de FastAPI: los manejadores se registran aparte.» [backend/app/api/errors.py:1]
- «Router raíz /api/v1 (specs 0089 y 0091).» [backend/app/api/router.py:1]
- «Defensas de la API local (spec 0089, T006): loopback, host, origen y cabecera. Sin login ni cookies.» [backend/app/api/security.py:1]
- «Agenda de comidas (spec 0089, T017). El texto nunca se escribe en el registro.» [backend/app/api/v1/comidas.py:1]
- «GET /api/v1/dashboard, /estado y /health (specs 0089, 0090, 0091 y 0096).» [backend/app/api/v1/dashboard.py:1]
- «Notas (spec 0089, T017). El texto nunca se escribe en el registro.» [backend/app/api/v1/notas.py:1]
- «Plan de entrenamiento (specs 0089 y 0091). El contenido nunca se escribe en el registro.» [backend/app/api/v1/plan.py:1]
- «Sincronizar con Garmin (spec 0089, T028): lanza la política fija del dashboard.» [backend/app/api/v1/sync.py:1]
- «GET /api/v1/vistas y /comparacion (spec 0089, T057). Solo lectura: no escriben ni llaman fuera.» [backend/app/api/v1/vistas.py:1]
- «Registro del backend sin secretos (spec 0089, T005). Oculta cadenas de conexión aunque se intenten escribir.» [backend/app/config/logging.py:1]
- «Configuración del backend (spec 0089, T005). Solo lee el entorno; no guarda ni muestra secretos.» [backend/app/config/settings.py:1]
- «Sección Actividad (spec 0089, T015). Traslado de ui/actividad.js. Sin cambios de lógica. Solo stdlib. Recibe las actividades y la fecha de hoy como argumentos (en el JS se leen del reloj y de D). Equivalencia probada con casos_actividad.json.» [backend/app/domain/calculations/actividad.py:1-5]
- «Agenda (spec 0089, T015). Traslado de ui/agenda.js: valoración de cada día y datos de días, semanas y actividades. Sin cambios de lógica ni de textos. Solo stdlib. Recibe el plan del día (dia_plan), las actividades, la salud y la fecha de hoy como argumentos. …» [backend/app/domain/calculations/agenda.py:1-5]
- «Pestaña Artículos (spec 0089, T015). Traslado de ui/articulos.js: los bloques «fechas» se resuelven contra el calendario del plan. Sin cambios de lógica. Solo stdlib. Equivalencia probada con casos_articulos.json.» [backend/app/domain/calculations/articulos.py:1-2]
- «Pestaña Peso: mediciones de la báscula y próxima revisión (spec 0089, T015). Traslado de ui/peso.js. Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_bascula.json.» [backend/app/domain/calculations/bascula.py:1-4]
- «Transformaciones de lo guardado de Garmin a los datos del dashboard (spec 0089, T015). Traslado de datos_dashboard.construir(), sin cambios de lógica. Solo stdlib. Las entradas son lo que devuelven las lecturas (actividades, detalles, diario, métricas y …» [backend/app/domain/calculations/datos_garmin.py:1-6]
- «Cálculos de las actividades para el entrenador (spec 0089, T015d). Traslado literal de coach.py. Solo números y ventanas de fechas: los textos siguen en coach.py. Solo stdlib.» [backend/app/domain/calculations/entrenamiento.py:1-4]
- «Cálculos de recuperación y forma (spec 0089, T015c). Traslado literal de coach.py: los textos se quedan allí. Entradas: H son los registros de salud (plan["health"]) ya filtrados hasta hoy; hoy es la fecha de referencia. Solo stdlib: no importa frontend, SQL, …» [backend/app/domain/calculations/forma.py:1-5]
- «Datos de la sección Forma (spec 0089, T015). Traslado de ui/forma.js. Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_forma.json. PL es el plan resuelto, D las actividades (de la más reciente a la más antigua) y hoy …» [backend/app/domain/calculations/forma_datos.py:1-5]
- «Formato de números y fechas en español (spec 0089, T015e). Traslado de ui/formato.js y de toLocaleString('es-ES'). Solo stdlib. Redondeo como Intl: el valor se toma en su forma decimal corta y el empate sube (en alejamiento de cero).» [backend/app/domain/calculations/formato_es.py:1-4]
- «Cifras derivadas de las vistas (spec 0089, T037): lo que antes calculaba la app nativa y hoy pinta React. Todo sale de la propia proyección (`proyeccion_vistas`), sin una segunda implementación. Puro: no lee ni escribe nada.» [backend/app/domain/calculations/instantanea.py:1-4]
- «Sección Nutrición (spec 0089, T015e): traslado de nutricionVista() de ui/nutricion.js. Sin cambios de lógica ni de textos. Solo stdlib. La equivalencia con el JS está probada con casos_nutricion.json. Usa dia_plan y nut_dia de plan_diario, y los textos fijos …» [backend/app/domain/calculations/nutricion.py:1-5]
- «Cálculos del peso (spec 0089, T015d). Traslado de la parte numérica de coach.py; el texto se queda allí. Series: plan["weight"]["series"], lista de {fecha, kg} de la más antigua a la más nueva. Solo stdlib: no importa frontend, SQL, Garmin ni HTTP.» [backend/app/domain/calculations/peso.py:1-5]
- «Cálculos del plan y de las carreras (spec 0089, T015b). Única implementación: coach.py los importa de aquí. Traslado literal de coach.py (sin cambios de lógica); la equivalencia está probada con casos_plan.json, capturados del código anterior. Solo stdlib: no …» [backend/app/domain/calculations/plan.py:1-5]
- «Plan de cada día y su nutrición (spec 0089, T015e). Traslado de dayPlan() y nutDay() de ui/plan.js. Sin cambios de lógica. Solo stdlib: no importa frontend, SQL, Garmin ni HTTP. La equivalencia con el JS está probada con casos_dia.json (capturados con Node …» [backend/app/domain/calculations/plan_diario.py:1-6]
- «Qué hacer en cada sesión (spec 0089, T015). Traslado de steps(), pasosBase() y huecosDelCalendario() de ui/plan.js, sin cambios de lógica. Solo stdlib. Equivalencia probada con casos_plan_resto.json. pl es el plan interno (weeks, races, detail, dias, textos).» [backend/app/domain/calculations/plan_pasos.py:1-5]
- «Tarjeta de Hoy, semanas, fases y cumplimiento (spec 0089, T015). Traslado de ui/plan.js, sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_plan_resto.json. pl es el plan interno (weeks, races, detail, dias, textos); d, las …» [backend/app/domain/calculations/plan_semana.py:1-5]
- «Pestaña Resumen (specs 0089 y 0091): las barras del volumen semanal (traslado de ui/resumen.js, equivalencia en casos_articulos.json) y coach(), el entrenador personal que analiza actividades, recuperación y plan y redacta los textos del Resumen. Devuelve …» [backend/app/domain/calculations/resumen.py:1-4]
- «el cálculo de la media vive en el dominio (spec 0089, T015c)» [backend/app/domain/calculations/resumen.py:39]
- «Recuperación, sincronización y pasos de la sección Hoy (spec 0089, T015). Traslado de ui/salud.js. Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_salud.json. Los `??` de JavaScript son `valor if valor is not None else …`; los …» [backend/app/domain/calculations/salud.py:1-5]
- «Textos fijos de la sección Nutrición (spec 0089, T015e). Traslado literal de ui/nutricion.js. Generado una vez desde los valores de nutricion.js (sin cambios de texto). Solo datos: la lógica está en nutricion.py.» [backend/app/domain/calculations/textos_nutricion.py:1-4]
- «Tipos de actividad de Garmin: nombre, icono y color (spec 0089, T015). Traslado de ui/tipos.js. Solo datos.» [backend/app/domain/calculations/tipos_actividad.py:1]
- «Utilidades numéricas de los cálculos (spec 0089, T015c). Solo stdlib.» [backend/app/domain/calculations/util.py:1]
- «Entidades del dominio (spec 0089, T009; data-model.md). Sin credenciales, SQL ni HTTP.» [backend/app/domain/entities.py:1]
- «Errores del dominio (spec 0089). Sus mensajes se pueden enseñar: nunca llevan la cadena de conexión.» [backend/app/domain/errors.py:1]
- «La forma del plan de entrenamiento (spec 0089, T027): montar, resolver y cambiar. Sin base ni red.» [backend/app/domain/plan_formato.py:1]
- «Puertos del dominio (spec 0089, T007). Interfaces que implementan repositorios e integraciones. Regla: este módulo no importa FastAPI, pg8000, garminconnect, ui/ ni frontend/.» [backend/app/domain/ports.py:1-4]
- «Credenciales de Garmin Connect (spec 0089, T025). El único sitio que sabe dónde están los tokens. Los tokens no se leen ni se muestran aquí: solo se pasa su ruta a garminconnect. La contraseña no se guarda. Nada de este módulo se expone por HTTP.» [backend/app/integrations/garmin_auth.py:1-5]
- «Conexión con Garmin Connect con los tokens guardados (spec 0089, T025).» [backend/app/integrations/garmin_client.py:1]
- «Frontera para una futura integración MCP (spec 0089, T044; FR-018). No hay ninguna herramienta MCP. Un adaptador MCP, cuando tenga su propia spec, entrará por aquí y recibirá los casos de uso ya montados: no importará repositorios, routers ni el frontend. …» [backend/app/integrations/mcp_boundary.py:1-6]
- «Lanza los programas de la sincronización (spec 0089, T028): siempre estos dos, sin ningún argumento.» [backend/app/integrations/sync_runner.py:1]
- «API local (spec 0089, T017; decisiones §1, §4 y §5). Solo en 127.0.0.1:5182. Arranque: .venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 5182 Aquí se unen las piezas: los routers no conocen la base.» [backend/app/main.py:1-5]
- «Agenda de comidas (spec 0089, T017). Mismo SQL que operar_comidas() de notas_local.py, filtrado por usuario.» [backend/app/repositories/comidas.py:1]
- «Conexión a la base PostgreSQL local y usuario activo (specs 0089 y 0091). Una sola base, en este ordenador: GARMIN_DB_URL (entorno o .env) con host de loopback. Cualquier otro host se rechaza antes de abrir la conexión; no hay otra base de reserva. Ningún …» [backend/app/repositories/connection.py:1-5]
- «Los datos de Garmin en la base (spec 0089, T014 y T029): lo que hacía datos_bd.py. Siempre del usuario activo y con upsert.» [backend/app/repositories/garmin_data.py:1-2]
- «Notas del usuario (spec 0089, T017). Mismo SQL que operar() de notas_local.py, siempre filtrado por usuario.» [backend/app/repositories/notas.py:1]
- «El plan en la base (spec 0089, T014 y T029): lo que hacía plan_bd.py. El historial lo escribe la base sola.» [backend/app/repositories/training_plan.py:1]
- «Contexto del usuario activo (spec 0089, T008): el mismo criterio que connection.usuario_actual().» [backend/app/repositories/user_context.py:1]
- «Esquemas de notas y comidas (spec 0089, T017; contracts/api-v1.md). Campos desconocidos: 422.» [backend/app/schemas/apuntes.py:1]
- «Base común de los esquemas (spec 0089, T009). Entradas estrictas: campos desconocidos dan 422.» [backend/app/schemas/common.py:1]
- «Respuesta de /api/v1/dashboard (spec 0089, T013; decisiones §5). Forma fija: version, generated_at, data, details, plan, sync y capabilities. data/details/plan conservan la forma semántica de api/datos (D, X, PL).» [backend/app/schemas/dashboard.py:1-2]
- «Forma única de error de la API (spec 0089, T006 y decisiones §5).» [backend/app/schemas/errors.py:1]
- «Plan (specs 0089 y 0091). Todo cambio o borrado lleva la versión que se leyó.» [backend/app/schemas/plan.py:1]
- «Sincronización (spec 0089, T028): no admite ningún dato de entrada y devuelve solo recuentos y estado.» [backend/app/schemas/sync.py:1]
- «Vistas calculadas y comparación (spec 0089, T057; contracts/api-v1.md).» [backend/app/schemas/vistas.py:1]
- «Reglas de notas y comidas (spec 0089, T017): las mismas y con los mismos mensajes que notas_local.py.» [backend/app/services/apuntes_service.py:1]
- «Caso de uso del dashboard (spec 0089, T016): lee, calcula y compone la respuesta. Sin presentación. Equivale a datos_dashboard.construir(). Las dependencias se pueden sustituir para probar sin base.» [backend/app/services/dashboard_service.py:1-4]
- «El plan como caso de uso (spec 0089, T027): leerlo resuelto y cambiar una entrada con control de versión. La validación es la de siempre (el plan entero antes de escribir) y el historial lo guarda la base. La versión es la huella del plan sin resolver: no …» [backend/app/services/plan_service.py:1-5]
- «Proyección de las vistas de la web (specs 0089 y 0095): lo que /api/v1/vistas devuelve en `views`. Calculada con el dominio del backend; React solo la pinta. Recibe (D, X, PL) como los del dashboard; no lee nada. Antes era el OfflineSnapshot de las apps; la …» [backend/app/services/proyeccion_vistas.py:1-5]
- «Sincronizar desde la API (spec 0089, T028; spec 0058): una sola a la vez, con límite de tiempo y devolviendo solo recuentos. Nunca borra actividades ni escribe en Garmin.» [backend/app/services/sync_launcher.py:1-2]
- «Sincronización con Garmin Connect (spec 0089, T026): lo que hacían garmin_sync.py y garmin_details.py. Solo lee de Garmin. `bd` es el repositorio de datos y `api` el cliente: se pasan desde fuera. Perder la base (PlanError) interrumpe; cualquier otro fallo …» [backend/app/services/sync_service.py:1-6]
- «Vistas calculadas de la web (spec 0089, T057): la página solo pinta. No lee nada: recibe (D, X, PL). Las vistas son la proyección de `proyeccion_vistas` más lo que solo tiene la web: Peso, Artículos y los avisos de coherencia. No hay cálculos propios: solo se …» [backend/app/services/vistas_service.py:1-5]
- «Backend de garmin-claude (spec 0089, T001). Rangos según implementation-decisions.md §2. El lock exacto está en requirements.lock y lo instala CI.» [backend/pyproject.toml:1-2]
- «topologia (spec 0089)» [comprobar.py:719]
- «contrato de la API v1 (spec 0089)» [comprobar.py:885]
- «docs/openapi-v1.json es lo que genera la API (spec 0089, T043). «actualizar» lo reescribe.» [comprobar.py:901]
- «Servidor local de ficheros sin caché: siempre muestra lo recién generado. Solo en 127.0.0.1. Uso: python frontend/serve.py [puerto] [carpeta] También sirve el frontend conectado (spec 0089): backend/app/cli/servidor_local.py lo lanza sobre frontend/dist/.» [frontend/serve.py:1-5]
- «Captura de referencia de ui/actividad.js (spec 0089, T015, paso 8). El reloj se fija a 2026-12-08 12:00. node backend/tests/golden/capturar_actividad.js» [backend/tests/golden/capturar_actividad.js:1-2]
- «Captura de referencia de la Agenda de ui/agenda.js (spec 0089, T015, paso 9). Plan y salud sintéticos en 2026. node backend/tests/golden/capturar_agenda.js» [backend/tests/golden/capturar_agenda.js:1-2]
- «Captura de referencia de ui/articulos.js y ui/resumen.js (spec 0089, T015, paso 11). node backend/tests/golden/capturar_articulos.js» [backend/tests/golden/capturar_articulos.js:1-2]
- «Captura de referencia de basculaDatos() y proximaRevision() de ui/peso.js (spec 0089, T015, paso 6). node backend/tests/golden/capturar_bascula.js» [backend/tests/golden/capturar_bascula.js:1-2]
- «Captura de referencia de comidaDelDia() y calendarioNutricion() de ui/nutricion.js (spec 0089, T015e, paso 4). node backend/tests/golden/capturar_calendario.js» [backend/tests/golden/capturar_calendario.js:1-2]
- «Captura de referencia de coach() con variantes de la forma, la recuperación y la última carrera (spec 0089, T015c). Se ejecuta antes de extraer los cálculos; el test compara después. .\.venv\Scripts\python.exe backend\tests\golden\capturar_coach.py» [backend/tests/golden/capturar_coach.py:1-5]
- «Captura de referencia de ui/comparar.js (spec 0089, T015, paso 10): todas las parejas de un conjunto de actividades sintéticas, con su resumen y su texto para Claude, y la selección. node backend/tests/golden/capturar_comparar.js» [backend/tests/golden/capturar_comparar.js:1-3]
- «Captura de referencia de dayPlan() y nutDay() de ui/plan.js (spec 0089, T015e, paso 2). Parte de la referencia sintética (referencia.json) y cambia solo lo que cada variante prueba. Guarda, por variante, el plan de entrada y la salida de Node. node …» [backend/tests/golden/capturar_dia.js:1-4]
- «Captura de referencia de ui/forma.js (spec 0089, T015). El reloj se fija a 2026-12-08 12:00. node backend/tests/golden/capturar_forma.js» [backend/tests/golden/capturar_forma.js:1-2]
- «Captura de referencia de la sección Nutrición (spec 0089, T015e). Evalúa ui/*.js en un contexto aislado (vm) y guarda nutricionVista() con la referencia sintética. Sin DOM ni red. node backend/tests/golden/capturar_nutricion.js» [backend/tests/golden/capturar_nutricion.js:1-3]
- «Captura de referencia del resto de ui/plan.js (spec 0089, T015): qué hacer, tarjeta de Hoy, semanas y fases, cumplimiento y coherencia. DATOS SINTÉTICOS. Se ejecuta antes del traslado. node backend/tests/golden/capturar_plan_resto.js» [backend/tests/golden/capturar_plan_resto.js:1-3]
- «Captura de referencia de recuperacionDatos(), sincronizacionDatos() y pasosDatos() de ui/salud.js (spec 0089, T015, paso 7). node backend/tests/golden/capturar_salud.js» [backend/tests/golden/capturar_salud.js:1-2]
- «Referencia de equivalencia del dashboard (spec 0089, T015a). DATOS SINTÉTICOS, sin base ni Garmin. Llama a dashboard_service.construir() sustituyendo solo las dos lecturas (datos y plan) por datos fabricados con la forma real y el plan ficticio de …» [backend/tests/golden/referencia.py:1-7]
- «T015a: la salida de construir() con datos sintéticos no cambia sin querer (spec 0089, decisión §6). Si cambia a propósito (un cálculo corregido con su spec), regenera con referencia.py y revisa el diff.» [backend/tests/golden/test_referencia.py:1-4]
- «Un PostgreSQL desechable para las pruebas de integración (spec 0089, T030). Crea un clúster vacío en una carpeta temporal, escucha solo en 127.0.0.1 en un puerto libre y se borra al terminar. No usa la base del usuario ni lee .env: la cadena y el usuario van …» [backend/tests/integration/pg_efimero.py:1-6]
- «Arranque y cierre del frontend y el backend (specs 0089 y 0091). Con procesos falsos: sin puertos ni base. .\.venv\Scripts\python.exe -m unittest discover -s frontend/tests» [frontend/tests/test_lanzador.py:1-4]

**Spec 0090 · pestanas-sin-recalcular** — cerrada [specs/0090-pestanas-sin-recalcular/spec.md:5]
- Decisión: Cambiar de pestaña sin recalcular: `api/datos` marca la versión y contesta 304 si la página ya la tiene; las vistas se calculan una vez por lectura. [docs/fuente/historial.json:86]
- «Algo que cambia cuando cambia cualquier dato del dashboard (spec 0090): filas y última modificación de cada tabla. También cuando una publicación a medias caduca (spec 0099): pasa a verse de otra forma sin que se escriba nada.» [backend/app/repositories/huella.py:1-2]
- «Lo último leído, para no recalcular ni reenviar si nada ha cambiado (spec 0090; en la API desde la 0091). La marca es un valor al azar de cada lectura: no sale de los datos. También cambia con el día y cuando cambian los ficheros del programa, y entonces la …» [backend/app/services/dashboard_cache.py:1-5]
- «Specs 0090 y 0091: cambiar de pestaña sin recalcular ni reenviar si nada ha cambiado. DATOS INVENTADOS. La API de verdad con huella() y construir() falsos: sin base, sin .env y sin Garmin.» [backend/tests/unit/test_pestanas.py:1-4]
- «La API de verdad mira primero la huella de la base: con la base caída responde «sin_base» (spec 0090)» [frontend/tests/fixtures/generar.py:134]

**Spec 0091 · backend-api-local** — cerrada [specs/0091-backend-api-local/spec.md:5]
- Decisión: Backend único con API y base de datos local: el PostgreSQL local es la única base; el Python de producto vive en `backend/` (órdenes en `backend/app/cli/`, esquema en `backend/db/`) y la web solo lee y escribe por `/api/v1/`. [docs/fuente/historial.json:87]
- «Por carpetas (spec 0091). Ninguno de estos patrones coge los de .venv (spec 0011); un .py fuera de ellas se añade aquí.» [.claude/rules/python.md:12]
- «Doble clic: sincroniza Garmin Connect con la base local y baja los detalles de las actividades nuevas. (run_sync.bat hace lo mismo sin ventana; no está programado.) Solo sincroniza: no genera ni compila nada. Necesita el PostgreSQL local encendido: ahí están …» [Actualizar dashboard.bat:2-5]
- «Báscula (spec 0091). Los valores nunca se escriben en el registro.» [backend/app/api/v1/bascula.py:1]
- «Pesajes (spec 0091). Solo se escriben y borran los apuntados a mano.» [backend/app/api/v1/peso.py:1]
- «Comandos de producto del backend (spec 0091): lo que no tiene sentido pedir por HTTP.» [backend/app/cli/__init__.py:1]
- «Pesajes y báscula del usuario activo para la API (spec 0091). El SQL de escritura es el de garmin_data.BD.» [backend/app/repositories/peso.py:1]
- «Pesajes (spec 0091). Las fechas van en la ruta.» [backend/app/schemas/peso.py:1]
- «Deja backend/ en la ruta: el plan se lee y se resuelve con sus módulos (spec 0091).» [comprobar.py:177]
- «Spec 0091: el Python de producto vive en backend/ y no queda ninguna conexión a una base remota» [comprobar.py:826]
- «el código del dashboard: la página, ui/ y, desde la spec 0091, todo el backend» [docs/generar.py:182]
- «Ejecución sin ventana (no programada). Los scripts ya escriben su propio registro en sync.log; la salida de consola va a otro fichero para no bloquear sync.log (PermissionError). Necesita el PostgreSQL local encendido: ahí están los datos y el plan (spec …» [run_sync.bat:2-5]
- «Spec 0091: reglas de las rutas nuevas (peso, báscula y entradas del plan). DATOS INVENTADOS, todo en memoria.» [backend/tests/contract/test_peso_plan.py:1]

**Spec 0093 · modernizacion-frontend** — cerrada [specs/0093-modernizacion-frontend/spec.md:5]
- Decisión: La web del dashboard pasa a React y TypeScript (Vite, TanStack Query, ECharts): diez pestañas, fichero sin conexión y APK con los datos dentro; se retira la web anterior. Las apps del móvil siguen sin actualizarse solas (spec nueva pendiente). [docs/fuente/historial.json:88]
- «Web de React (spec 0093). Solo fixtures inventados: sin base, sin Garmin y sin datos» [.github/workflows/ci.yml:59]
- «Código del frontend que lee los datos (spec 0093): no contiene datos» [.gitignore:6]
- «Pone en el OpenAPI la forma de los datos que las respuestas declaran como objetos (spec 0093). Solo cambia el documento: ni la validación ni lo que devuelven las rutas.» [backend/app/api/app.py:97-99]
- «Forma de los datos que viajan dentro de dashboard, vistas, plan y comparación (spec 0093, FR-004). Solo documentan el contrato: se vuelcan en OpenAPI (app/api/openapi.py) para generar los tipos del frontend. Las respuestas siguen declaradas como objetos y …» [backend/app/schemas/formas.py:1-6]
- «La respuesta de /dashboard con datos ya construidos: la usan la API y el snapshot del dashboard (spec 0093).» [backend/app/services/dashboard_service.py:70]
- «Web de React (spec 0093): lo que cada carpeta de src/ no puede importar» [comprobar.py:726]
- «Monta la web de React conectada (specs 0093 y 0095): la compila si ha cambiado. No calcula ni lee datos. python frontend/montaje.py dist escribe frontend/dist/, la web conectada (GARMIN_API_ORIGIN si la API está en otro puerto) Compila con Node solo cuando …» [frontend/montaje.py:1-8]
- «Las respuestas sintéticas caben en las formas que el OpenAPI declara para sus datos (spec 0093, FR-004).» [backend/tests/contract/test_formas.py:1]
- «Spec 0093 (T034, T036, T066): cada gráfica se dibuja y tiene su tabla. Con GARMIN_CAPTURAS=carpeta se guardan capturas de las pestañas y de la ficha. DATOS INVENTADOS.» [frontend/tests/e2e/charts.spec.ts:1-2]
- «Spec 0093 (T056): recorrido completo con datos inventados.» [frontend/tests/e2e/full-regression.spec.ts:1]
- «La web React compilada y una API de mentira con los fixtures de la spec 0093. DATOS INVENTADOS: sin base, sin Garmin y sin .env. Un solo puerto en 127.0.0.1; en /base-caida/ la misma página apuntando a una API sin base. Las escrituras de notas y comidas se …» [frontend/tests/e2e/servidor.cjs:1-3]
- «Fixtures del frontend React (spec 0093, T003). DATOS INVENTADOS: sin base, sin Garmin, sin .env y sin red. Cada fichero es la respuesta de la API v1 de verdad (app.main.crear_app) con repositorios en memoria y los datos inventados de las pruebas del backend, …» [frontend/tests/fixtures/generar.py:1-7]
- «Servidor de fixtures y Edge o Chrome sin ventana, por CDP y sin dependencias (spec 0093, T004 y T005). PYTHON: el intérprete; por defecto, el de .venv. GARMIN_PRUEBA_BASE: primer puerto (usa base, base+1 y base+2).» [frontend/tests/lib/navegador.cjs:1-2]
- «La web conectada con los fixtures de la spec 0093 (T004 y T005). DATOS INVENTADOS: sin base, sin Garmin y sin .env. python frontend/tests/lib/servidor_fixtures.py PUERTO Solo en 127.0.0.1: PUERTO sirve la página (y en /base-caida/ la misma apuntando a una API …» [frontend/tests/lib/servidor_fixtures.py:1-8]
- «Rendimiento de la web con los fixtures inventados (spec 0093, T005; SC-007). Se repite igual tras cada fase. node frontend/tests/performance/benchmark.cjs [--json fichero] [--build "orden de compilación"] Cinco ejecuciones de cada flujo en un navegador sin …» [frontend/tests/performance/benchmark.cjs:1-7]
- «Spec 0093 (T055): comprobar.py topologia vigila la web de React. Con proyectos inventados. .\.venv\Scripts\python.exe -m unittest discover -s frontend/tests» [frontend/tests/test_arquitectura.py:1-4]
- «Spec 0093 (T053): el programa local con procesos de verdad, en puertos libres. Sin base ni Garmin: solo se piden la documentación de la API y la página, que no leen datos.» [frontend/tests/test_arranque_real.py:1-3]
- «Fixtures del frontend React (spec 0093, T003): salen del generador y no llevan nada sensible. .\.venv\Scripts\python.exe -m unittest discover -s frontend/tests» [frontend/tests/test_fixtures.py:1-4]
- «Spec 0093 (T048): qué hacen los .bat, ejecutados en una carpeta temporal con órdenes de mentira. Solo Windows. Ni Garmin ni la base: cada orden se limita a apuntar su nombre.» [frontend/tests/test_lanzadores_bat.py:1-4]
- «El montaje de la web de React (spec 0093). Sin npm ni red: la compilación se simula. .\.venv\Scripts\python.exe -m unittest discover -s frontend/tests» [frontend/tests/test_montaje.py:1-4]
- «Referencia visual de la web de hoy con los fixtures inventados (spec 0093, T004). node frontend/tests/visual/capturar.cjs [carpeta] por defecto, frontend/tests/visual/referencias Ver frontend/tests/visual/README.md. Sale con error si alguna vista da un error …» [frontend/tests/visual/capturar.cjs:1-6]

### 2026-12-09

**Eventos**

- La web del dashboard pasa a React (spec 0093) [CHANGELOG.md:189]
- Retirada de la web anterior (spec 0093) [CHANGELOG.md:183]
- Diseño premium de la web (spec 0094) [CHANGELOG.md:176]
- El chequeo del navegador espera a que la pestaña quede activa (sin spec) [CHANGELOG.md:169]
- Corrección de la auditoría de la spec 0094 (spec 0094) [CHANGELOG.md:162]
- Retirada de las aplicaciones antiguas y de la distribución sin conexión (spec 0095) [CHANGELOG.md:155]

**Spec 0094 · diseno-premium** — cerrada [specs/0094-diseno-premium/spec.md:5]
- Decisión: La web gana un diseño premium: barra lateral, cabecera, navegación móvil, tema claro y oscuro con fuente Inter local y la pantalla Hoy con indicadores, semana actual y evolución. Solo frontend; sin cambios de datos. [docs/fuente/historial.json:89]
- «Inter 4.1 variable, local (spec 0094): sin CDN; el build sin conexión la incrusta en el HTML» [frontend/src/styles/theme.css:4]
- «Diseño premium (spec 0094): paleta, tipografía, radios y sombras de los dos temas. Los estados (spec 0008) siguen en --ok/--warn/--bad/--neutral. Todo texto cumple 4,5:1 sobre --bg y --card.» [frontend/src/styles/tokens.css:1-2]
- «Spec 0094 (A-01): lo que la revisión manual de accesibilidad encontró queda cubierto por pruebas. DATOS INVENTADOS.» [frontend/tests/e2e/accesibilidad-manual.spec.ts:1]
- «Spec 0094 (T034, T038): tema automático, claro u oscuro; cambio inmediato y preferencia que se conserva.» [frontend/tests/e2e/tema.spec.ts:1]
- «Capturas de la web React con los fixtures inventados (spec 0094, T005/T014). DATOS INVENTADOS. node tests/visual/capturar-react.mjs [carpeta] [--tamanos=1672x941,390x844] [--pestanas=hoy,forma] [--temas=dark,light] Por defecto: las diez pestañas, los nueve …» [frontend/tests/visual/capturar-react.mjs:1-4]
- «Revisión de accesibilidad con el navegador real y los fixtures inventados (spec 0094, T040). node tests/visual/revision-accesibilidad.mjs [salida.json] (necesita `npm run build`) Mide lo que un lector de pantalla y el teclado ven en cada pestaña: encabezados, …» [frontend/tests/visual/revision-accesibilidad.mjs:1-5]

**Spec 0095 · eliminar-aplicaciones-antiguas** — cerrada [specs/0095-eliminar-aplicaciones-antiguas/spec.md:5]
- Decisión: Retirada de las apps del móvil, la del reloj, el HTML sin conexión y los snapshots: la única interfaz es la web de React conectada a la API local; la sincronización solo trae datos de Garmin. Constitución 5.0.0 y guarda `comprobar.py retirado`. [docs/fuente/historial.json:90]
- «Restos locales del HTML autocontenido retirado (spec 0095): nunca se suben» [.gitignore:12]
- «Claves y certificados de firma (de las apps móviles, también las retiradas en la spec 0095): nunca se suben» [.gitignore:29]
- «retirado (spec 0095)» [comprobar.py:838]
- «Que no vuelva nada de lo retirado en la spec 0095: rutas versionadas y términos en los ficheros vigentes.» [comprobar.py:863]
- «De dónde salen los datos: siempre de la API local (spec 0095: ya no hay snapshot ni modo sin conexión).» [frontend/src/app/config.ts:1]
- «Entradas inventadas para las pruebas del backend y del frontend (spec 0095: antes, test_snapshots.py). (D, X, PL) como los del dashboard, relativos a hoy porque algunos cálculos miran el reloj. Sin pruebas propias: las usan las del backend y …» [backend/tests/integration/entradas_sinteticas.py:1-5]
- «Spec 0095 (T004/T005): la proyección de las vistas no depende de ninguna salida retirada. DATOS INVENTADOS. Las cifras derivadas (antes de la app nativa) y el formato de `views` que sirve /api/v1/vistas se fijan aquí.» [backend/tests/integration/test_proyeccion_vistas.py:1-4]
- «Spec 0095 (A-03): `comprobar.py coherencia` usa el dominio Python con un plan sintético, sin Node ni ui/*.js.» [backend/tests/unit/test_comprobar_coherencia.py:1]
- «Spec 0095 (T020): el flujo de sincronización solo llama a garmin_sync.py y garmin_details.py. Sin Garmin ni red.» [backend/tests/unit/test_dashboard_al_dia.py:1]
- «Spec 0095 (T023): la guarda de lo retirado detecta los términos y las rutas antiguas y no prohíbe lo legítimo.» [backend/tests/unit/test_retirado.py:1]
- «Compiladores y generador retirados (spec 0095): si algún lanzador los llamara, quedaría apuntado» [frontend/tests/test_lanzadores_bat.py:35]
- «Spec 0095: ni generadores, ni compiladores de apps, ni empaquetadores.» [frontend/tests/test_lanzadores_bat.py:66]

### 2026-12-10

**Eventos**

- Auditoría de rendimiento (spec 0096) [CHANGELOG.md:148]

**Spec 0096 · auditoria-rendimiento** — cerrada [specs/0096-auditoria-rendimiento/spec.md:5]
- Decisión: Auditoría de rendimiento con datos inventados (arranque, API, SQL, las diez pestañas, escala y sincronización) y su ampliación: lectura incremental y detalle compacto, vistas sin la ficha de cada actividad, conexiones reutilizadas, copia de seguridad y mejoras de gráficas, hasta 20 000 actividades. [docs/fuente/historial.json:91]
- «Aparte: el lock exige huellas y las dependencias de desarrollo (spec 0096) van sin ellas» [.github/workflows/ci.yml:47]
- «Informe de sincronización - Versión: 5.0.0 → 6.0.0 (mayor: excepción temporal de los principios III, VII, VIII y IX, spec 0096; decisión expresa del propietario de 2026-12-11). - Se conserva el proceso ordinario y todos los controles de privacidad, seguridad, …» [.specify/memory/constitution.md:1-20]
- «Copia de seguridad y restauración de la base local (spec 0096, P6-B). copia.py crear CARPETA guarda el esquema «garmin» en CARPETA/garmin-AAAAMMDD-HHMMSS.dump y lo verifica copia.py verificar FICHERO comprueba que la copia se puede leer y trae las tablas del …» [backend/app/cli/copia.py:1-9]
- «Espera a que escuchen los dos puertos (spec 0096, P21). False si un proceso propio se cierra o pasa el límite. Solo mira los procesos que se han lanzado aquí y los puertos de siempre: no cierra ni toca nada ajeno.» [backend/app/cli/servidor_local.py:83-86]
- «{día: [km de cada carrera]} en el orden de D. Se calcula una vez: agenda_semana ya no recorre todas las actividades por cada día de cada semana (spec 0096, P1).» [backend/app/domain/calculations/agenda.py:237-238]
- «Prepara la primera lectura mientras el navegador se abre (spec 0096, P21). Es la misma que haría la primera petición, con el mismo cerrojo: si llega una petición mientras tanto, espera ese resultado y no se repite. Un fallo no se guarda: la petición siguiente …» [backend/app/main.py:54-56]
- «Conexiones reutilizables solo con la base real y mientras corre el servidor (spec 0096, P12)» [backend/app/main.py:72]
- «Se mira la longitud declarada antes de leer nada: un cuerpo enorme no llega a ocupar memoria (spec 0096, P5-D)» [backend/app/main.py:113]
- «reutilización (spec 0096, P12)» [backend/app/repositories/connection.py:70]
- «Las claves del detalle que lee datos_garmin._detalle_de (spec 0096, P15). El resto del JSON de Garmin no lo usa nadie y se queda en la base: no se lee ni se convierte. Una prueba comprueba que no falte ninguna.» [backend/app/repositories/garmin_data.py:224-225]
- «Las series son casi todo el detalle (≈47 KB de 57 en datos reales) y el cálculo solo lee seis columnas de cada muestra (spec 0096, P36): clave de Garmin y su posición nueva, en el orden de datos_garmin._detalle_de.» [backend/app/repositories/garmin_data.py:228-229]
- «Solo las claves que el detalle tenga (sin añadir nulos); lo que no sea un objeto JSON se deja tal cual. «@c@» es la columna o el parámetro con el detalle. La misma expresión es el cuerpo de garmin.compactar_detalle(d) (schema.sql, lo vigila una prueba) y la …» [backend/app/repositories/garmin_data.py:249-251]
- «Lo que el cálculo lee del resumen de cada actividad (datos_garmin.filas_actividades): sus CLAVES, el tipo y los mejores tramos. El resto (≈9 KB por actividad en datos reales) no se trae de la base ni se decodifica (spec 0096, P36).» [backend/app/repositories/garmin_data.py:264-265]
- «El detalle completo (sin proyectar) de una actividad del usuario activo, para pedirlo bajo demanda (spec 0096, P16). NoExiste si la actividad no existe o es de otro usuario; None si existe y no tiene detalle.» [backend/app/repositories/garmin_data.py:308-309]
- «Lectura incremental (spec 0096, P35): lo ya decodificado se guarda y solo se piden las filas nuevas o cambiadas. Los objetos guardados los comparte cada lectura: nadie aguas abajo los modifica (lo vigila una prueba).» [backend/app/repositories/garmin_data.py:329-330]
- «{tipo: {fecha: datos}} con la misma lectura incremental que las actividades (spec 0096, P35).» [backend/app/repositories/garmin_data.py:373]
- «Lo que la página necesita de /dashboard para su cabecera y su pie: sin las actividades ni el plan (spec 0096, P17). `actividades` es cuántas hay; la marca (ETag) es la misma que la de /dashboard.» [backend/app/schemas/dashboard.py:36-37]
- «La ficha de una actividad, pedida al abrirla (spec 0096, P33): /vistas ya no lleva el detalle de todas.» [backend/app/schemas/vistas.py:15]
- «`codigo_en_disco` sin repetir el escaneo en cada petición (spec 0096, P13). Reutiliza el último resultado hasta `intervalo` segundos: un fichero cambiado, añadido o borrado se nota como mucho pasado ese tiempo (el aviso de reiniciar, que no es crítico, llega …» [backend/app/services/dashboard_cache.py:26-31]
- «Las vistas sin la ficha de cada actividad (spec 0096, P33): van aparte, se piden al abrir una.» [backend/app/services/dashboard_cache.py:95]
- «Los números como los escribe JavaScript: sin «.0» en los enteros y sin NaN. Un solo recorrido por tipo exacto (spec 0096, P19 y P31): las listas y los diccionarios de valores simples (las series de cada actividad) se resuelven sin una llamada por elemento. …» [backend/app/services/proyeccion_vistas.py:60-65]
- «Las vistas calculadas. generado: «AAAA-MM-DDTHH:MM»; hoy: «AAAA-MM-DD». normalizado: quien llama ya pasó (D, X, PL) por JSON (claves de texto, nada que no sea JSON) y no los reutiliza: se evita la segunda copia (spec 0096, P31). sesiones: las publicadas (spec …» [backend/app/services/proyeccion_vistas.py:371-374]
- «La lista de actividades de Garmin ha fallado: lo demás se ha guardado, pero no se puede decir «Sync OK» (spec 0096, P11). Un reintento es seguro: lo guardado se escribe con upsert.» [backend/app/services/sync_service.py:245-246]
- «Detalle compacto de cada actividad (spec 0096, P37): solo las claves y las columnas de las series que lee el cálculo. Se rellena solo (disparador) cada vez que se escribe `detalle`; la lectura del dashboard usa esta columna y no tiene que recortar el JSON de …» [backend/db/schema.sql:192-195]
- «Dependencias de desarrollo (spec 0096, A3: aprobadas por el propietario el 2026-12-12). No van al producto ni al lock. Cobertura: python -m coverage run --branch --source=backend/app -m unittest discover -s backend/tests/unit -t .» [backend/requirements-dev.txt:1-2]
- «El formato lo valida backend/app/domain/plan_validacion.py (spec 0096, P3-B); aquí solo se lee y se informa.» [comprobar.py:174]
- «tests/fixtures: src/test/render.tsx los importa y `tsc -b` los comprueba al compilar (spec 0096, P34). Sin ellos una copia aislada de la compilación (la medición del arranque en frío) no compilaba.» [frontend/montaje.py:21-22]
- «en dist: de qué compilación y para qué API se montó (spec 0096, P21)» [frontend/montaje.py:27]
- «Una sola instancia por montaje: crearla es lo caro (spec 0096, P22)» [frontend/src/components/charts/EChart.tsx:32]
- «Devuelve el valor anterior mientras el nuevo sea igual: la página crea sus series de nuevo en cada renderizado y sin esto cada gráfica se rehacía aunque los datos no hubieran cambiado (spec 0096, P22/P23).» [frontend/src/components/charts/useEstable.ts:3-6]
- «La cabecera y el pie de la página: lo que necesitan de /dashboard, sin su cuerpo (spec 0096, P17)» [frontend/src/data/source.ts:26]
- «La ficha de una actividad, al abrirla: /vistas ya no lleva la de todas (spec 0096, P33)» [frontend/src/data/source.ts:29]
- «La ficha se pide al abrirla: /vistas ya no lleva la de todas las actividades (spec 0096, P33)» [frontend/src/features/actividad/ActivityDetailPage.tsx:169]
- «P17 (spec 0096): /estado da lo que la cabecera y el pie necesitan, sin el cuerpo de /dashboard.» [backend/tests/contract/test_dashboard.py:164]
- «una respuesta por actividad (spec 0096, P33)» [backend/tests/contract/test_formas.py:20]
- «P16 (spec 0096): un id que no es de ninguna actividad da 404 y uno mal escrito 422, con la forma de error.» [backend/tests/contract/test_openapi.py:176]
- «Spec 0096, P6-B: copia y restauración en un clúster efímero con datos inventados. Nada fuera de la carpeta temporal.» [backend/tests/integration/test_copia.py:1]
- «Spec 0096, T195 (P35): la lectura incremental da exactamente lo mismo que leer todo, y nadie modifica lo guardado.» [backend/tests/integration/test_lectura_incremental.py:1]
- «Spec 0096, P36: el detalle que se trae de la base da exactamente las mismas fichas que el completo.» [backend/tests/integration/test_lectura_incremental.py:117]
- «Spec 0096, P37: la columna se rellena sola, el esquema se puede reaplicar y sin columna se sigue leyendo.» [backend/tests/integration/test_lectura_incremental.py:172]
- «Spec 0096, P5-C: una conexión reutilizada no arrastra al usuario anterior ni deja nada a medias.» [backend/tests/integration/test_repositories.py:58]
- «Spec 0096, P11: el fallo se ve (salida distinta de 0, sin «Sync OK»), lo demás se guarda y reintentar sirve.» [backend/tests/integration/test_sync.py:133]
- «Auditoría de rendimiento (spec 0096). Solo pruebas: datos inventados y una base desechable propia.» [backend/tests/performance/auditoria/__init__.py:1]
- «La orden de la auditoría de rendimiento (spec 0096, T010). Solo datos inventados. .\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil smoke .\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil base --salida CARPETA …» [backend/tests/performance/auditoria/__main__.py:1-8]
- «Aislamiento de las mediciones (spec 0096, T004): si algo no es seguro, no se empieza. Una base desechable propia, en un puerto que no es el de la base del usuario, con una marca al azar que se comprueba antes de usarla. El entorno de los procesos se construye …» [backend/tests/performance/auditoria/aislamiento.py:1-6]
- «Latencia y tamaño de cada operación de la API (spec 0096, T014 y T018), de dos maneras que no se mezclan: api.asgi.* la aplicación dentro de este proceso: cálculo y serialización, sin red api.http.* un uvicorn propio en 127.0.0.1: además el transporte; su CPU …» [backend/tests/performance/auditoria/api.py:1-7]
- «Cuánto se tarda en abrir el dashboard (spec 0096, T011 y T012): las fases del lanzador, medidas desde fuera. Hace lo que servidor_local.py (montar la página, arrancar web y API en 5180 y 5182) con procesos propios y la base desechable. Si esos puertos están …» [backend/tests/performance/auditoria/arranque.py:1-8]
- «Una copia temporal de frontend/ para medir la compilación en frío sin tocar la compilación local (spec 0096, P28). Antes (A-001) el arranque en frío borraba frontend/dist-react/.huella y, si la compilación fallaba, dejaba la web del usuario sin marca. Ahora …» [backend/tests/performance/auditoria/compilacion.py:1-6]
- «Duplicidades reales entre dos respuestas JSON (spec 0096, P18-A y P18-B): subárboles idénticos en las dos. Coincidir en contenido no es duplicar: un valor pequeño (un 0, una fecha) coincide por azar. Solo se cuentan los subárboles de al menos `minimo` bytes …» [backend/tests/performance/auditoria/duplicidad.py:1-6]
- «Cómo crece todo con el número de actividades (spec 0096, T025 y T026): 100, 500, 2500, 5000 y 20000. El mismo método en todos los tamaños: la base se vacía y se carga (con ANALYZE) fuera del cronómetro, la API es un proceso nuevo y la web se mide conectada …» [backend/tests/performance/auditoria/escala.py:1-6]
- «Bytes por actividad que puede llegar a pedir el servidor (pico de RSS). Medido el 2026-12-12 (spec 0096, T192) con datos sintéticos: 280 000 con 2500 actividades y 260 000 con 5000 (pendiente 239 000 sobre una base de 103 MB). 300 000 deja un margen de ≈7 % …» [backend/tests/performance/auditoria/escala.py:20-22]
- «Datos inventados y reproducibles para las mediciones (spec 0096, T006). `generar(n, semilla, hoy)` da las filas de todas las tablas; `cargar(instancia, conjunto)` las mete en la base desechable y hace ANALYZE. Mismo tamaño, semilla y fecha dan el mismo hash. …» [backend/tests/performance/auditoria/fixtures.py:1-5]
- «La web con las respuestas guardadas (spec 0096, T020): reutiliza las piezas de frontend/tests/lib/servidor_fixtures.py. python -m backend.tests.performance.auditoria.fixtures_web PUERTO Como aquel (PUERTO la página, PUERTO+1 la API de fixtures, PUERTO+2 la …» [backend/tests/performance/auditoria/fixtures_web.py:1-8]
- «Un proceso de la aplicación, vigilado (spec 0096): la API o el servidor de la web. python -m backend.tests.performance.auditoria.hijo api PUERTO python -m backend.tests.performance.auditoria.hijo web PUERTO CARPETA Solo lo lanza `servicios.py`, con el entorno …» [backend/tests/performance/auditoria/hijo.py:1-7]
- «Cronómetro, estadística y formato de las evidencias (spec 0096, T008). Formato 1 de data-model.md. Percentiles por rango más cercano; p95 solo con 20 muestras buenas o más y p99 con 200. Lo que no se puede medir es None con su motivo, nunca 0. Antes de …» [backend/tests/performance/auditoria/medidas.py:1-5]
- «2 añade «procedencia» (spec 0096, P27); las evidencias de formato 1 siguen siendo válidas» [backend/tests/performance/auditoria/medidas.py:22]
- «En qué se va el tiempo por dentro (spec 0096, T016). Es diagnóstico: no se mezcla con la línea base. Cada fase se llama por separado, con la salida de la anterior, así que los tiempos son exclusivos y se pueden sumar (salvo las marcadas como «incluye»). La …» [backend/tests/performance/auditoria/perfiles.py:1-6]
- «Arranca y cierra los procesos propios de una medición (spec 0096). Si un puerto está ocupado, no se empieza.» [backend/tests/performance/auditoria/servicios.py:1]
- «spec 0096, P7-B: nunca fuera del equipo» [backend/tests/performance/auditoria/servicios.py:16]
- «Qué le pide la API a la base en cada operación (spec 0096, T015 y T018). Envuelve, solo en este proceso, la conexión y las consultas de pg8000: cuántas conexiones, cuántas consultas, cuánto tarda la ida y vuelta (no es el tiempo del servidor), filas y tamaño …» [backend/tests/performance/auditoria/sql.py:1-6]
- «La sincronización con un Garmin falso (spec 0096, T027–T029). Nunca llega a Garmin. Ejecuta los mismos programas que el usuario (garmin_sync.main y garmin_details.main) contra la base desechable, con el módulo «garminconnect» sustituido entero antes de …» [backend/tests/performance/auditoria/sync.py:1-8]
- «spec 0096, P11: ya no termina «bien»» [backend/tests/performance/auditoria/test_sincronizacion.py:64]
- «La web en las diez pestañas (spec 0096, T020–T024). Lanza frontend/tests/performance/auditoria.cjs y resume. fixtures respuestas guardadas: lo que cuesta la web sola conectado web en 5180 y API en 5182 sobre la base desechable (si están ocupados, no mide) …» [backend/tests/performance/auditoria/web.py:1-7]
- «Spec 0096, P1: agenda_semana con el índice por día da exactamente lo mismo que recorrer todas las actividades.» [backend/tests/unit/test_agenda_semana_indice.py:1]
- «Los módulos que importa un fichero, absolutos: resuelve los relativos y `from paquete import modulo` (spec 0096, P3-C).» [backend/tests/unit/test_architecture.py:23]
- «La implementación anterior a la spec 0096, tal cual.» [backend/tests/unit/test_como_json_de_js.py:11]
- «Spec 0096, P31 (T196): la copia JSON de entrada de `componer` normaliza las claves y no se puede quitar. `DashboardResponse.details` es un `dict` sin tipo: en memoria sus claves pueden ser enteros (así las dan los datos inventados de las fixtures). Sin la …» [backend/tests/unit/test_componer_sin_copia.py:1-5]
- «Una actividad por traer: con la lectura incremental (spec 0096, P35) sin filas nuevas no se pide el detalle» [backend/tests/unit/test_detalle_proyectado.py:51]
- «Spec 0096, P36: del resumen de cada actividad solo se trae lo que el cálculo lee.» [backend/tests/unit/test_detalle_proyectado.py:109]
- «Spec 0096, T193 (P29): la guarda de memoria de la capa escala, con valores fijos.» [backend/tests/unit/test_guarda_memoria_escala.py:1]
- «Spec 0096, P7-B y P4-B: guardas deterministas de regresión y propiedades con semilla fija. Sin red, sin tiempos absolutos.» [backend/tests/unit/test_guardas_regresion.py:1]
- «Spec 0096, P5-D: el límite del cuerpo se decide con la longitud declarada, antes de leerlo.» [backend/tests/unit/test_limite_cuerpo.py:1]
- «Spec 0096, P3-B: la validación del plan es de dominio puro y da lo mismo que `comprobar.py plan`.» [backend/tests/unit/test_plan_validacion.py:1]
- «Spec 0096, P4 (T144): propiedades con `hypothesis` (dependencia solo de desarrollo, aprobada por el propietario). Semilla fija (`derandomize`): la misma ejecución en cada máquina. Cálculos puros, sin base ni red.» [backend/tests/unit/test_propiedades.py:1-4]
- «Spec 0096, P37: schema.sql lleva la misma expresión que usa el código para compactar el detalle.» [backend/tests/unit/test_schema_detalle_compacto.py:1]
- «Spec 0096, P11: un fallo de la lista de actividades llega al usuario con un mensaje fijo y sin datos de la conexión.» [backend/tests/unit/test_sync_launcher_fallo.py:1]
- «La página ya no baja el cuerpo de /dashboard (actividades, detalles y plan): spec 0096, P17» [frontend/tests/e2e/dashboard.spec.ts:36]
- «La ficha de cada actividad se pide al abrirla (spec 0096, P33): {id: respuesta} de las que tienen ficha» [frontend/tests/fixtures/generar.py:168]
- «Edge o Chrome (spec 0096, P10: sustituye a comprobar._buscar_navegador, retirado en la 0095). COMPROBAR_NAVEGADOR fija la ruta, o «ninguno» para probar el caso sin navegador. Sin navegador, None.» [frontend/tests/lib/servidor_fixtures.py:35-38]
- «la ficha de una actividad se pide al abrirla (spec 0096, P33)» [frontend/tests/lib/servidor_fixtures.py:98]
- «Rendimiento de la web en las diez pestañas (spec 0096, T020–T023). Solo datos inventados y solo 127.0.0.1. La lanza backend/tests/performance/auditoria/web.py, que resume las muestras. node tests/performance/auditoria.cjs --modo fixtures --salida F.json …» [frontend/tests/performance/auditoria.cjs:1-14]
- «Lo común de la auditoría de rendimiento de la web (spec 0096): navegador sin ventana, con perfil temporal y sin salida a la red, y las condiciones de «ya está pintado». Usa el Playwright del proyecto y el Edge instalado.» [frontend/tests/performance/comun.cjs:1-2]
- «Una carga de la web desde cero (spec 0096, T011): cuánto tarda en verse el contenido. La lanza arranque.py. node frontend/tests/performance/visible.cjs http://127.0.0.1:PUERTO/» [frontend/tests/performance/visible.cjs:1-2]
- «spec 0096, P21: no montar de nuevo lo que ya está montado» [frontend/tests/test_montaje.py:68]
- «Spec 0096, P22/P23: volver a pintar la página con los mismos datos no rehace las gráficas» [frontend/tests/unit/components/charts/graficas.test.tsx:68]

### 2026-12-12

**Eventos**

- Optimización hasta 20 000 actividades (spec 0096, ampliación A–Q) [CHANGELOG.md:138]

**Spec 0098 · importar-pdf-entrenamientos** — cerrada [specs/0098-importar-pdf-entrenamientos/spec.md:5]
- Decisión: Pestaña «Entrenamientos»: cargar el PDF del mes, interpretarlo en este ordenador y crear y programar en Garmin Connect la sesión revisada, solo al confirmarla. [docs/fuente/historial.json:92]
- «Importar el PDF mensual y crear en Garmin una sesión revisada (spec 0098). Los errores llevan mensajes fijos: nunca texto del PDF, de la IA ni de Garmin.» [backend/app/api/v1/entrenamientos_pdf.py:1-4]
- «Spec 0098: la única ruta que admite más, y solo para un PDF (10 MB, inclusive).» [backend/app/config/settings.py:20]
- «Subir y programar un entrenamiento de carrera revisado (spec 0098). No lo envía al reloj. Usa los tokens que ya gestiona garmin_auth; nada de aquí se expone ni se registra. Cada operación se llama una sola vez: si no se sabe cómo ha terminado, quien llama no …» [backend/app/integrations/garmin_entrenamientos.py:1-5]
- «La IA local (spec 0098): Ollama en este ordenador, con salida restringida por un esquema JSON. Solo admite un host de loopback, no usa proxy, no sigue redirecciones y no escribe en el registro ni el texto que envía ni la respuesta. No descarga modelos ni hay …» [backend/app/integrations/ollama_local.py:1-5]
- «Aquí solo lo declarado: el cuerpo lo lee la ruta, contando, para no pasar del límite (spec 0098)» [backend/app/main.py:106]
- «Importaciones de PDF y publicaciones (spec 0098). Toda consulta filtra por el usuario actual. Aquí no llega el PDF ni su texto: solo la sesión estructurada y sus extractos de evidencia.» [backend/app/repositories/entrenamientos_pdf.py:1-4]
- «Modelos cerrados de la importación del PDF mensual y de su publicación (spec 0098). Los pasos son los mismos al interpretar, al guardar y al confirmar: el servidor vuelve a validarlos siempre. Duración en segundos, distancia en metros y ritmo en segundos por …» [backend/app/schemas/entrenamientos_pdf.py:1-5]
- «Leer el PDF mensual (spec 0098): un calendario con las columnas L M X J V S D y un entrenamiento bajo cada día. La fecha de una sesión sale de su casilla (fila, columna y título del mes), nunca del orden en que se extrae el texto, y se comprueba con el día de …» [backend/app/services/importador_pdf_entrenamientos.py:1-6]
- «La notación habitual de los calendarios de club (spec 0098), leída con reglas fijas: «10’ calentamiento», «Series: 6 x 1.000 m (rec 2’)», «Soltar 2’», «55’ rodaje suave». Devuelve lo mismo que la IA, con el texto que respalda cada paso. Si una casilla tiene …» [backend/app/services/notacion_entrenamientos.py:1-5]
- «Crear en Garmin la sesión revisada (specs 0098 y 0099): solo con confirmación y sin repetir nunca una subida. La acción y la versión definitiva se guardan en la base antes de llamar a Garmin, y la fase se apunta antes de cada llamada. Subir y programar son …» [backend/app/services/publicacion_entrenamiento.py:1-7]
- «Importar el PDF mensual (spec 0098): la interpretación estructurada, nunca el PDF ni su texto completo. Las lee y escribe app/repositories/entrenamientos_pdf.py. Importaciones y sesiones caducan a las 24 horas; el estado de cada publicación se guarda 180 días …» [backend/db/schema.sql:115-117]
- «Los pasos de la vista previa: se pueden corregir, quitar y añadir antes de confirmar (spec 0098).» [frontend/src/features/entrenamientos/EditorPasos.tsx:1]
- «Entrenamientos (spec 0098): cargar el PDF del mes, ver todas sus sesiones y elegir una para revisarla.» [frontend/src/features/entrenamientos/EntrenamientosPage.tsx:1]
- «Vista previa de una sesión: revisar, corregir y, solo con confirmación, crearla en Garmin (spec 0098).» [frontend/src/features/entrenamientos/RevisionSesion.tsx:1]
- «Las dos llamadas de Entrenamientos (spec 0098): el PDF va tal cual, como cuerpo binario, a la API de este ordenador.» [frontend/src/features/entrenamientos/api.ts:1]
- «Spec 0098: las dos rutas nuevas, sus defensas, su contrato y el aislamiento por usuario (con una base efímera).» [backend/tests/contract/test_api_entrenamientos_pdf.py:1]
- «Spec 0098: las rutas del PDF no están en el contrato de la 0091; las prueba test_api_entrenamientos_pdf.py» [backend/tests/contract/test_openapi.py:23]
- «Dobles para las pruebas de la spec 0098: la IA, el repositorio en memoria y Garmin. Todo inventado.» [backend/tests/unit/dobles_pdf.py:1]
- «PDF inventados para las pruebas de la spec 0098: texto Helvetica colocado en coordenadas, sin dependencias.» [backend/tests/unit/pdf_sintetico.py:1]
- «Spec 0098, historia 1: leer el PDF mensual. PDF inventados, IA simulada y ninguna llamada a Garmin ni a la red.» [backend/tests/unit/test_importador_pdf_entrenamientos.py:1]
- «Spec 0098, historia 2: crear en Garmin la sesión confirmada. Garmin simulado y la red cerrada.» [backend/tests/unit/test_publicacion_entrenamiento.py:1]
- «Spec 0098: cargar un PDF, elegir las series del miércoles, cancelar, confirmar una vez y errores de Garmin. La API del PDF está simulada en el navegador: ni backend, ni Ollama ni Garmin. Datos inventados.» [frontend/tests/e2e/entrenamientos-pdf.spec.ts:1-2]
- «Spec 0098: cargar, elegir, revisar y crear, con la API simulada y datos inventados.» [frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx:1]

### 2026-12-13

**Eventos**

- Importar el PDF mensual y crear una sesión en Garmin (spec 0098) [CHANGELOG.md:130]
- La lectura del PDF, ajustada a un calendario real (spec 0098) [CHANGELOG.md:123]
- Correcciones de la auditoría (spec 0098) [CHANGELOG.md:116]
- Sin duración inventada y CI opcional en la auditoría (spec 0098) [CHANGELOG.md:109]
- Cierre de la spec 0098 [CHANGELOG.md:105]
- La CI conoce las rutas nuevas (spec 0098) [CHANGELOG.md:99]
- PLAN con varias sesiones por día (spec 0099, en curso, sin verificar) [CHANGELOG.md:92]
- Correcciones de la auditoría y sin sesiones duplicadas (spec 0099, en curso, sin verificar) [CHANGELOG.md:86]
- Correcciones de la reauditoría (spec 0099, en curso, sin verificar) [CHANGELOG.md:80]
- El aviso de sesión repetida ya no se queda desfasado (spec 0099, en curso, sin verificar) [CHANGELOG.md:74]
- La sesión ya programada deja de salir como «enviándose» (spec 0099, en curso, sin verificar) [CHANGELOG.md:68]
- Verificación de varias sesiones por día (spec 0099, en curso) [CHANGELOG.md:62]
- La ingeniería inversa atrasada ya no bloquea (spec 0099) [CHANGELOG.md:56]
- Descargar y sincronizar el plan con Garmin (spec 0100, en curso) [CHANGELOG.md:50]

**Spec 0099 · plan-multisesion** — cerrada [specs/0099-plan-multisesion/spec.md:5]
- Decisión: PLAN enseña varias sesiones por día: cada entrenamiento creado desde «Entrenamientos» queda guardado con su detalle y no se puede publicar dos veces la misma sesión. [docs/fuente/historial.json:93]
- «Valoración de un día: texto corto (v), color (c) y explicación (txt). p: sesión del plan; a: actividades; extra: {fecha: [títulos publicados]} (spec 0099), para anunciar lo de mañana entero.» [backend/app/domain/calculations/agenda.py:46-47]
- «La valoración de un día con sesiones publicadas (spec 0099): cuenta sesiones y no atribuye una actividad a una sesión cuando no se sabe. descanso: la previsión base no es un entrenamiento.» [backend/app/domain/calculations/agenda.py:190-191]
- «El día que enseña la tarjeta Hoy en cada fecha: el siguiente si lo de ese día está hecho y está en el plan. con_sesiones: fechas con sesiones publicadas, que también cuentan como «en el plan» (spec 0099).» [backend/app/domain/calculations/instantanea.py:15-17]
- «Todo lo de cada fecha (spec 0099): la previsión base de dia_plan, las sesiones publicadas y lo realizado. Devuelve {fecha: {"base": sesión o None, "sesiones": [...], "pendientes": [...], "actividades": [...]}} con la unión de las fechas. `sesiones` llega en …» [backend/app/domain/calculations/plan_diario.py:154-158]
- «Qué sesión de un día se puede dar por hecha (spec 0099, FR-011). sesiones: [{"id", "deporte"}]. Devuelve ({id: (cumplimiento, actividadId)}, hechas, previstas). Una sesión solo se da por hecha con una pareja inequívoca en los dos sentidos: una sesión y una …» [backend/app/domain/calculations/plan_semana.py:50-54]
- «Km previstos frente a hechos, sesión clave, larga, carrera y días con entreno, de la semana más reciente. publicadas: {fecha: [sesiones programadas]} (spec 0099). Con ello se añade el recuento de sesiones, aparte del de días; los kilómetros y los objetivos no …» [backend/app/domain/calculations/plan_semana.py:170-173]
- «Situación y contenido de una publicación (spec 0099): el estado que se puede afirmar, si cabe reintentar y cuándo dos publicaciones son la misma sesión. Puro: no lee, no escribe ni llama fuera. Lo usan el publicador, el repositorio y la lectura del plan.» [backend/app/domain/calculations/publicacion.py:1-5]
- «Rechazado si consta que no se programó; con cualquier otro error no se sabe (spec 0099).» [backend/app/integrations/garmin_entrenamientos.py:136]
- «Borra, solo del usuario actual, lo caducado de la importación. No toca las sesiones del plan (spec 0099): de garmin.plan_sesiones solo salen los intentos fallidos antiguos, y las operaciones sin resolver se conservan.» [backend/app/repositories/entrenamientos_pdf.py:40-41]
- «Sesiones publicadas que el plan enseña (spec 0099), por fecha y orden de incorporación. estado: «programado» o lo que queda sin confirmar («creado_sin_programar», «programacion_incierta», «resultado_desconocido»). No salen la clave de publicación ni el …» [backend/app/repositories/training_plan.py:30-32]
- «Sesiones publicadas (spec 0099): van de la lectura a las vistas y no salen en /dashboard» [backend/app/schemas/dashboard.py:29]
- «Una publicación sin resolver o sin programar, recuperada de la base (spec 0099).» [backend/app/schemas/entrenamientos_pdf.py:103]
- «Una sesión de un día en PLAN (spec 0099). guion: momento y texto de la base; pasos: los publicados.» [backend/app/schemas/formas.py:271]
- «Sesiones publicadas desde Entrenamientos (spec 0099): aspecto propio, para distinguir la procedencia» [backend/app/services/proyeccion_vistas.py:34]
- «El «Descanso» de la previsión no cuenta si ese día hay una sesión en el plan (spec 0099).» [backend/app/services/proyeccion_vistas.py:107]
- «Todo lo de cada fecha para PLAN (spec 0099, contracts/vistas.md): sesiones, pendientes y actividades.» [backend/app/services/proyeccion_vistas.py:137]
- «Si el plan tiene sesiones en lo que queda de semana, mandan sobre la previsión semanal (spec 0099)» [backend/app/services/proyeccion_vistas.py:345]
- «{version, generated_at, today, views}. momento: la hora del ordenador; sesiones: las publicadas (spec 0099).» [backend/app/services/vistas_service.py:17]
- «Spec 0099: sesiones publicadas como parte duradera del plan. La lee y escribe app/repositories/entrenamientos_pdf.py (y la lee training_plan.py). Idempotente. No toca garmin.plan ni garmin.publicaciones_pdf.» [backend/db/migrations/0099_plan_sesiones.sql:1-2]
- «Sesiones publicadas desde Entrenamientos (spec 0099): el plan duradero, aparte del plan base y de la limpieza de las tablas del PDF. El paso de las publicaciones anteriores está en migrations/0099_plan_sesiones.sql.» [backend/db/schema.sql:198-199]
- «Avisa sin bloquear (decisión del propietario, spec 0099): la ingeniería inversa se regenera cuando la pida» [comprobar.py:1016]
- «Las sesiones publicadas de un día (spec 0099), cada una con su ficha.» [frontend/src/features/agenda/AgendaPage.tsx:14]
- «Publicaciones que quedaron sin resolver o sin programar, recuperadas de este ordenador (spec 0099).» [frontend/src/features/entrenamientos/Pendientes.tsx:1]
- «Lo que queda por resolver y la recarga de lo que cambia al publicar (spec 0099). Recargar nunca publica.» [frontend/src/features/entrenamientos/usePublicaciones.ts:1]
- «La ficha de un día: con una sola sesión, su detalle; con varias, la lista para elegir (spec 0099).» [frontend/src/features/fichas/FichaSesion.tsx:115]
- «La ficha abierta va en la dirección: «atrás» la cierra. `?sesion=` es la fecha (el día), `&entrada=` una sesión concreta de ese día (spec 0099) y `?actividad=` una actividad.» [frontend/src/features/fichas/useFicha.ts:11-14]
- «Lo publicado desde Entrenamientos (spec 0099), además de la previsión del plan» [frontend/src/features/hoy/HoyPage.tsx:25]
- «Textos de las sesiones de un día (spec 0099). Solo formato: qué hay y qué está hecho lo decide el backend.» [frontend/src/features/plan/dia.ts:1]
- «las dos pruebas publican la misma sesión: cada una parte de un plan vacío (spec 0099)» [backend/tests/contract/test_api_entrenamientos_pdf.py:144]
- «Spec 0099: la migración, la lectura del plan y los casos de aceptación contra una base efímera y Garmin simulado.» [backend/tests/integration/test_plan_sesiones.py:1]
- «Spec 0099 (SC-001 y SC-006): la previsión y dos publicaciones el mismo día son tres fichas estables.» [backend/tests/integration/test_proyeccion_vistas.py:73]
- «El calendario llega hasta el primer mes con algo, también actividades anteriores al plan (spec 0099)» [frontend/tests/e2e/agenda.spec.ts:17]
- «Spec 0099 (SC-005 y SC-006): un día con la previsión y dos publicaciones, a 375 px y en escritorio. Datos inventados.» [frontend/tests/e2e/plan-varias-sesiones.spec.ts:1]

**Spec 0100 · sincronizacion-plan-garmin** — aprobada [specs/0100-sincronizacion-plan-garmin/spec.md:5]
- «El botón «Sincronizar» de PLAN (spec 0100). Lee Garmin y escribe en la base; en Garmin no escribe nada.» [backend/app/api/v1/plan_garmin.py:1]
- «Los días en descanso que tienen sesiones de Garmin pasan a ser días de entrenamiento (spec 0100). Se aplica una vez al plan, antes de calcular nada: comida, semana, cumplimiento y resumen salen de lo mismo. No escribe en la base. Los kilómetros son una …» [backend/app/domain/calculations/dias_garmin.py:1-5]
- «Calendario de Garmin, solo lectura (spec 0100): no se escribe, ni se borra, ni se desprograma nada allí. Lo que Garmin no entrega no se reconstruye desde el título: la sesión queda sin pasos. De las respuestas solo salen los campos de cada sesión.» [backend/app/integrations/garmin_plan.py:1-5]
- «Los entrenamientos del calendario de Garmin como sesiones del plan (spec 0100). Toda consulta filtra por el usuario actual. La base queda como Garmin desde el día de inicio: se crea lo que falta, se pone al día lo que ha cambiado y se borra lo futuro que ya …» [backend/app/repositories/plan_garmin.py:1-5]
- «La copia del calendario de Garmin (spec 0100): igual, solo para las vistas» [backend/app/schemas/dashboard.py:31]
- «Sincronizar el plan con Garmin (spec 0100): sin datos de entrada y solo recuentos de salida.» [backend/app/schemas/plan_garmin.py:1]
- «El botón «Sincronizar» de PLAN (spec 0100): lo que hay en el calendario de Garmin pasa a la base. Solo lee Garmin. Si la lectura falla, la base no se toca.» [backend/app/services/sincronizacion_plan.py:1-4]
- «Spec 0100: PLAN solo tiene «Sincronizar». Borra las tablas de la comparación anterior. NO SE PUEDE DESHACER: copia antes. Se puede repetir. No toca Garmin ni las sesiones del plan.» [backend/db/migrations/0100_un_solo_boton.sql:1-2]
- «El botón «Sincronizar» de PLAN (spec 0100): guarda en el plan lo que hay en el calendario de Garmin.» [frontend/src/features/plan/SincronizarPlan.tsx:1]
- «Spec 0100: la del botón «Sincronizar» de PLAN tampoco; la prueba test_plan_garmin.py» [backend/tests/contract/test_openapi.py:28]
- «Spec 0100: la ruta de «Sincronizar», sus defensas y su contrato, con dobles y sin red.» [backend/tests/contract/test_plan_garmin.py:1]
- «Datos sintéticos de la spec 0100: respuestas del calendario de Garmin. Todo inventado.» [backend/tests/fixtures/plan_garmin.py:1]
- «Spec 0100: «Sincronizar» con el repositorio real, una base efímera y Garmin simulado.» [backend/tests/integration/test_sincronizacion_plan.py:1]
- «Dobles de la spec 0100: el repositorio en memoria y Garmin. Sin red ni base.» [backend/tests/unit/dobles_plan_garmin.py:1]
- «Spec 0100: PLAN consulta la sincronización al abrirse. Sin nada descargado, comparado ni aplicado.» [frontend/tests/e2e/servidor.cjs:25]

### 2026-12-14

**Eventos**

- IMC en la báscula (spec 0101, en curso) [CHANGELOG.md:42]
- La prueba de PLAN ya no depende del día (spec 0100, en curso) [CHANGELOG.md:36]
- PLAN pinta en negrita lo marcado en el objetivo (sin spec) [CHANGELOG.md:30]
- Borrar es borrar (spec 0100, FR-008) [CHANGELOG.md:23]
- «Conservar ambas» guarda en el plan (spec 0100) [CHANGELOG.md:16]

**Spec 0101 · imc-bascula** — en curso [specs/0101-imc-bascula/spec.md:5]
- Decisión: La báscula guarda también el IMC y la pestaña Peso lo enseña. [docs/fuente/historial.json:94]
- «Spec 0101: el IMC que da la báscula, opcional. Idempotente; las mediciones anteriores quedan sin él.» [backend/db/migrations/0101_imc_bascula.sql:1]
- «IMC (spec 0101): para una base anterior; ver migrations/0101_imc_bascula.sql» [backend/db/schema.sql:69]
- «el IMC es posterior a ui/peso.js (spec 0101)» [backend/tests/integration/test_vistas.py:76]
- «El IMC es posterior a ui/peso.js (spec 0101): sin datos, su única huella es la columna» [backend/tests/unit/test_bascula.py:31]

**Spec 0102 · sin carpeta en specs/** — sin spec escrita
- «Seguimiento diario (spec 0102).» [backend/app/api/v1/seguimiento.py:1]
- «Seguimiento diario (spec 0102): un registro por día y usuario. El contenido nunca se escribe en el registro.» [backend/app/repositories/seguimiento.py:1]
- «Registro diario de seguimiento (spec 0102): la sesión hecha, cómo te has encontrado y la fuerza.» [backend/app/schemas/seguimiento.py:1]
- «Spec 0102: registro diario de seguimiento (sesión hecha, recuperación y fuerza). Idempotente.» [backend/db/migrations/0102_seguimiento.sql:1]
- «Seguimiento diario (spec 0102): lo lee y escribe app/repositories/seguimiento.py» [backend/db/schema.sql:106]
- «Reglas del seguimiento (spec 0102): semáforo, ritmos de carrera y CSV. Todo a la vista, sin diagnósticos.» [frontend/src/features/seguimiento/reglas.ts:1]

**Spec 0103 · sin carpeta en specs/** — sin spec escrita
- «Recalcular las dos semanas siguientes (spec 0103). El GET no escribe nada.» [backend/app/api/v1/recalculo.py:1]
- «Recalcular las dos semanas siguientes (spec 0103) con reglas fijas, sin IA. Sin base ni red. Parte siempre de los kilómetros originales («orig»), así que pulsar dos veces no recorta dos veces. Solo cambia los rodajes y las tiradas (y la calidad en amarillo), …» [backend/app/domain/calculations/recalculo.py:1-5]
- «Recalcular (spec 0103).» [backend/app/schemas/recalculo.py:1]
- «Proponer y aplicar el recálculo (spec 0103): el plan en la base y, solo al aceptar, el calendario de Garmin.» [backend/app/services/recalculo_service.py:1]
- «Sincroniza, propone las dos semanas siguientes con reglas fijas y solo cambia algo al aceptar (spec 0103).» [frontend/src/features/hoy/Recalcular.tsx:10]

## 3. Reglas y motivos que no citan spec

No se pueden fechar. Van agrupados por fichero.


**`.github/workflows/ci.yml`**
- «Solo lectura: CI verifica; publicar y mezclar siguen siendo decisión del propietario («pásalo»)» [.github/workflows/ci.yml:11]

**`backend/app/api/app.py`**
- «El esquema como lo escribe FastAPI en las rutas: sin los «default: null».» [backend/app/api/app.py:90]

**`backend/app/api/v1/dashboard.py`**
- «Cabecera y pie de la página sin el cuerpo de /dashboard (2-3 MB con el histórico entero).» [backend/app/api/v1/dashboard.py:32]

**`backend/app/api/v1/entrenamientos_pdf.py`**
- «El cuerpo, contando mientras llega: nunca se guardan en memoria más bytes que el límite.» [backend/app/api/v1/entrenamientos_pdf.py:24]
- «Publicaciones sin resolver o sin programar. Solo lee la base local.» [backend/app/api/v1/entrenamientos_pdf.py:53]
- «Reintenta solo la programación de una sesión que quedó creada sin programar.» [backend/app/api/v1/entrenamientos_pdf.py:69]

**`backend/app/cli/copia.py`**
- «Restaura en una base local vacía y distinta de la activa; la activa no se toca.» [backend/app/cli/copia.py:97]

**`backend/app/cli/garmin_login.py`**
- «Login interactivo (una sola vez). Pide email/contraseña/MFA en la Terminal y guarda solo los tokens en .garmin_tokens (la contraseña NO se guarda).» [backend/app/cli/garmin_login.py:1-2]

**`backend/app/cli/garmin_sync.py`**
- «Primero la base: sin ella no merece la pena pedir nada a Garmin» [backend/app/cli/garmin_sync.py:36]

**`backend/app/cli/plan.py`**
- «Valida el plan y enseña al usuario lo que está mal (la API no escribe este detalle).» [backend/app/cli/plan.py:26]

**`backend/app/cli/servidor_local.py`**
- «Abre el dashboard en este ordenador: la API (127.0.0.1:5182) y el frontend (127.0.0.1:5180). Uso: python backend\app\cli\servidor_local.py [--abrir] Solo arranca y cierra procesos: no lee la base ni atiende peticiones. La API es app.main; la página la monta …» [backend/app/cli/servidor_local.py:1-7]
- «La API, solo en 127.0.0.1 y sin registro de direcciones.» [backend/app/cli/servidor_local.py:28]
- «Los procesos de un dashboard de este proyecto que siguen abiertos, sin contar este ni quienes lo han lanzado.» [backend/app/cli/servidor_local.py:51]
- «Cierra el dashboard que ya esté abierto (también la API que se haya quedado sola). Lo ajeno no se toca.» [backend/app/cli/servidor_local.py:70]

**`backend/app/domain/calculations/actividad.py`**
- «RUN() de formato.js: solo carreras a pie «running» y «treadmill_running».» [backend/app/domain/calculations/actividad.py:13]
- «v > limite con la semántica de JavaScript: null o ausente nunca es mayor.» [backend/app/domain/calculations/actividad.py:18]
- «Datos de la cabecera del detalle, en orden y solo los que se enseñan: [clave, valor].» [backend/app/domain/calculations/actividad.py:128]
- «Serie de ritmo del detalle: sin los puntos de casi parado (< 0,8 m/s).» [backend/app/domain/calculations/actividad.py:149]

**`backend/app/domain/calculations/agenda.py`**
- «Consejo para el día siguiente (solo ayer y hoy)» [backend/app/domain/calculations/agenda.py:161]

**`backend/app/domain/calculations/articulos.py`**
- «Días del calendario cuyo título encaja con «buscar» (sin distinguir mayúsculas), desde una fecha si la hay.» [backend/app/domain/calculations/articulos.py:12]

**`backend/app/domain/calculations/bascula.py`**
- «Próxima revisión: el primer lunes después de la última medición, y nunca antes de hoy.» [backend/app/domain/calculations/bascula.py:40]
- «estado: «ok» si mejora, «bad» si empeora, None si igual, neutro o sin anterior» [backend/app/domain/calculations/bascula.py:68]

**`backend/app/domain/calculations/coherencia.py`**
- «Las contradicciones, en frases. Km, larga y textos de días solo se miran desde la semana en curso.» [backend/app/domain/calculations/coherencia.py:26]
- «Textos: carreras retiradas y objetivos de media que ya no valen» [backend/app/domain/calculations/coherencia.py:66]

**`backend/app/domain/calculations/comparar.py`**
- «Etiqueta y sentido de mejora (-1: menos es mejor, 1: más es mejor, 0: no se interpreta)» [backend/app/domain/calculations/comparar.py:26]
- «Resumen en lenguaje sencillo (2 a 5 frases), solo con las cifras de la comparación.» [backend/app/domain/calculations/comparar.py:208]
- «Texto para pegar en Claude a mano: deporte, métricas y diferencias; sin nombre, fecha exacta ni lugar.» [backend/app/domain/calculations/comparar.py:244]

**`backend/app/domain/calculations/datos_garmin.py`**
- «sin perfil o sin peso: no hay respaldo» [backend/app/domain/calculations/datos_garmin.py:108]
- «(D, X, PL) a partir de lo leído de la base y del plan interno. PL va sin «coach».» [backend/app/domain/calculations/datos_garmin.py:185]

**`backend/app/domain/calculations/forma.py`**
- «Sueño de los últimos 14 días: horas con dato, media, noches cortas (<6 h), puntuación media y noches sin dato.» [backend/app/domain/calculations/forma.py:13]

**`backend/app/domain/calculations/forma_datos.py`**
- «Umbral de lactato: por métrica, último valor, cambios y serie. None sin mediciones.» [backend/app/domain/calculations/forma_datos.py:44]
- ««PRODUCTIVE_3» → «Productivo». Un código que no está en la tabla no se interpreta.» [backend/app/domain/calculations/forma_datos.py:74]
- «Equilibrio de carga, con todas las barras en la misma escala. None sin datos.» [backend/app/domain/calculations/forma_datos.py:117]
- «VO2 máx.: último valor y cambio en 3 meses y desde el primer registro. None sin datos.» [backend/app/domain/calculations/forma_datos.py:142]
- «Predicción de carrera por distancia, con las diferencias en segundos. None sin predicciones.» [backend/app/domain/calculations/forma_datos.py:157]
- «Como en el JS: sin tiempo actual, la resta lo toma como 0» [backend/app/domain/calculations/forma_datos.py:166]
- «Media de los cinco últimos valores hasta i, sin los nulos.» [backend/app/domain/calculations/forma_datos.py:185]

**`backend/app/domain/calculations/formato_es.py`**
- «Un número como lo concatena JavaScript: sin «.0» en los enteros («70», no «70.0»).» [backend/app/domain/calculations/formato_es.py:12]
- «fN de formato.js: decimales con coma, sin separador de miles. None o NaN → «–».» [backend/app/domain/calculations/formato_es.py:19]
- «toLocaleString('es-ES') con los decimales dados. Agrupa miles solo desde 10 000 (regla de es-ES).» [backend/app/domain/calculations/formato_es.py:31]
- «fD de formato.js: «9 mar 99» a partir de «AAAA-MM-DD» (con o sin hora).» [backend/app/domain/calculations/formato_es.py:44]

**`backend/app/domain/calculations/nutricion.py`**
- «fN(v, 1) de formato.js: un decimal con coma, sin separador de miles.» [backend/app/domain/calculations/nutricion.py:16]

**`backend/app/domain/calculations/peso.py`**
- «por debajo, el cambio no se menciona la comparación es con la medición de hace 21 días o más» [backend/app/domain/calculations/peso.py:10-11]
- «El peso a partir del cual aún no se ha llegado a la meta: el entero superior de la meta.» [backend/app/domain/calculations/peso.py:15]

**`backend/app/domain/calculations/plan.py`**
- «Fecha AAAA-MM-DD de un texto ISO (con o sin hora).» [backend/app/domain/calculations/plan.py:12]
- «Kilómetros de una etiqueta de carrera («10K», «21,1», «42,195»); None si no se entiende.» [backend/app/domain/calculations/plan.py:17]

**`backend/app/domain/calculations/plan_diario.py`**
- «Un número como lo escribe JavaScript al concatenarlo a un texto (sin «.0» en los enteros).» [backend/app/domain/calculations/plan_diario.py:46]
- ««calidad» solo cuenta si es un número (typeof === 'number').» [backend/app/domain/calculations/plan_diario.py:59]
- «La copia en Garmin de la sesión del plan (mismo día y nombre) no es otra sesión: no se cuenta dos veces» [backend/app/domain/calculations/plan_diario.py:170]

**`backend/app/domain/calculations/plan_pasos.py`**
- «FR: {hueco} se sustituye por su valor; un hueco sin valor se deja para que se vea.» [backend/app/domain/calculations/plan_pasos.py:18]

**`backend/app/domain/calculations/plan_semana.py`**
- «Carrera a pie: hace falta una carrera; resto: una actividad que no lo sea. Descanso y libre, nunca.» [backend/app/domain/calculations/plan_semana.py:35]
- «El total semanal del plan; solo fuera de sus semanas se suman los días.» [backend/app/domain/calculations/plan_semana.py:130]
- «La tabla km a km solo la lleva la carrera de Zara.» [backend/app/domain/calculations/plan_semana.py:163]

**`backend/app/domain/calculations/publicacion.py`**
- «consta que no se llegó a enviar: la fase «creando» se guarda antes de subir» [backend/app/domain/calculations/publicacion.py:15]
- «Solo si consta que se creó y que no se programó.» [backend/app/domain/calculations/publicacion.py:34]
- «600, 600.0 y 6e2 son el mismo valor; no se redondea.» [backend/app/domain/calculations/publicacion.py:39]
- «Identidad deportiva de la versión confirmada: deporte y pasos en orden, sin el nombre. Con el usuario y la fecha decide si dos publicaciones son la misma sesión.» [backend/app/domain/calculations/publicacion.py:55-56]

**`backend/app/domain/calculations/recalculo.py`**
- «sin amarillo, la calidad se queda (o vuelve) como estaba» [backend/app/domain/calculations/recalculo.py:115]

**`backend/app/domain/calculations/salud.py`**
- «Pasos y calorías del último día con datos, medias de 7 días y días con objetivo en 30. None sin datos.» [backend/app/domain/calculations/salud.py:146]

**`backend/app/domain/errors.py`**
- «No se puede leer o escribir en la base.» [backend/app/domain/errors.py:5]
- «No se pueden construir los datos del dashboard.» [backend/app/domain/errors.py:9]
- «El recurso pedido no existe o no es del usuario.» [backend/app/domain/errors.py:17]
- «Un cambio que el plan no admite: no se escribe nada.» [backend/app/domain/errors.py:25]
- «No se ha podido sincronizar. El mensaje es fijo: nunca la salida de Garmin ni de la base.» [backend/app/domain/errors.py:29]
- «El recurso ha cambiado desde que se leyó: no se escribe nada.» [backend/app/domain/errors.py:33]

**`backend/app/domain/plan_formato.py`**
- «Filas (seccion, clave, datos) → el plan con su forma de siempre.» [backend/app/domain/plan_formato.py:14]
- «Devuelve una copia del plan con el cambio aplicado (sin escribir nada).» [backend/app/domain/plan_formato.py:69]

**`backend/app/domain/plan_validacion.py`**
- ««orig»: antes de recalcular (0103)» [backend/app/domain/plan_validacion.py:13]
- «Se compara con la semana anterior (no con la posición), para que un hueco se informe una sola vez» [backend/app/domain/plan_validacion.py:220]

**`backend/app/integrations/garmin_auth.py`**
- «Pide email, contraseña y MFA en la terminal y guarda solo los tokens.» [backend/app/integrations/garmin_auth.py:18]

**`backend/app/integrations/garmin_client.py`**
- «Un cliente con la sesión iniciada. `garminconnect` solo se importa al usarlo.» [backend/app/integrations/garmin_client.py:6]

**`backend/app/integrations/garmin_entrenamientos.py`**
- «No se ha podido abrir la sesión de Garmin: no se ha escrito nada.» [backend/app/integrations/garmin_entrenamientos.py:16]
- «Garmin ha contestado que no: se sabe que no se ha creado.» [backend/app/integrations/garmin_entrenamientos.py:20]
- «Sin ritmo en el PDF no se inventa cuánto se tarda» [backend/app/integrations/garmin_entrenamientos.py:51]
- «Lo que se envía a Garmin. Si el PDF no da ningún tiempo, va sin duración estimada.» [backend/app/integrations/garmin_entrenamientos.py:104]
- «Sube el entrenamiento y devuelve su identificador, o None si no se sabe cuál es; Rechazado si consta que no se creó.» [backend/app/integrations/garmin_entrenamientos.py:121-122]
- «lo que la librería validaría antes de enviar» [backend/app/integrations/garmin_entrenamientos.py:137]

**`backend/app/integrations/garmin_plan.py`**
- «(entradas de entrenamiento del intervalo, cuántas sin fecha legible). Sin repetir las que salen en dos meses.» [backend/app/integrations/garmin_plan.py:39]
- «Los pasos en la forma del plan, o None si no se pueden representar sin inventar nada.» [backend/app/integrations/garmin_plan.py:77]
- «La sesión a partir de su entrada del calendario y, si se pudo leer, su detalle. Sin pasos legibles: [].» [backend/app/integrations/garmin_plan.py:97]

**`backend/app/integrations/ollama_local.py`**
- «El modelo ha contestado algo que no es el JSON pedido.» [backend/app/integrations/ollama_local.py:24]
- «La URL de Ollama, solo si apunta a este ordenador.» [backend/app/integrations/ollama_local.py:70]

**`backend/app/integrations/sync_runner.py`**
- «(código, salida, errores) de uno de SCRIPTS, con el mismo Python y sin ventana.» [backend/app/integrations/sync_runner.py:13]

**`backend/app/main.py`**
- «La longitud declarada cabe en el límite. Sin longitud (troceado) no se acepta cuerpo: no se sabría cuándo parar.» [backend/app/main.py:47]
- «huella(): lo que cambia cuando cambian los datos. Sin ella (y con un dashboard propio) no se cachea.» [backend/app/main.py:66]

**`backend/app/repositories/connection.py`**
- «Los argumentos de pg8000 para la cadena. Solo loopback, y por eso sin TLS.» [backend/app/repositories/connection.py:51]
- «el texto de la excepción no se muestra: puede llevar datos de la conexión» [backend/app/repositories/connection.py:66]
- «Conexiones reutilizables y acotadas, solo para la API (un proceso largo). No añade ninguna dependencia. Cada préstamo es de una sola petición: al devolverla se hace ROLLBACK (lo que quedara a medias se deshace, como al cerrar) y, si eso falla, se descarta. …» [backend/app/repositories/connection.py:89-95]
- «el sitio se reserva antes de abrir, fuera del cerrojo» [backend/app/repositories/connection.py:117]

**`backend/app/repositories/entrenamientos_pdf.py`**
- «una publicación «en_progreso» más vieja se quedó a medias (reinicio): su resultado no se sabe filas caducadas que se borran como mucho en cada llamada» [backend/app/repositories/entrenamientos_pdf.py:14-15]
- «Una publicación sin entrada duradera (anterior a la migración): se puede consultar, pero no avanza.» [backend/app/repositories/entrenamientos_pdf.py:107]
- «Si hay otra entrada no fallida con la misma fecha y el mismo contenido que la de esa clave. Se calcula del contenido, así que vale para las filas sin huella. Con dos iguales ninguna se reintenta: se concilian a mano.» [backend/app/repositories/entrenamientos_pdf.py:131-132]
- «Lo que sigue sin resolver o sin programar, lo más reciente primero. Solo lee.» [backend/app/repositories/entrenamientos_pdf.py:158]
- «Apunta «en_progreso» y la versión definitiva, en una transacción, antes de llamar a Garmin. True: reservada. La entrada existente: la misma sesión ya está publicada o en camino. False: la clave o la sesión importada ya tienen publicación. En los dos últimos …» [backend/app/repositories/entrenamientos_pdf.py:197-200]
- «Cambia una operación en curso solo si sigue siendo del mismo intento (y, si se pide, en esa fase y caducada). False si ya no lo es: quien llama no envía ni insiste.» [backend/app/repositories/entrenamientos_pdf.py:235-236]
- «Apunta la fase antes de cada llamada a Garmin.» [backend/app/repositories/entrenamientos_pdf.py:257]
- «Nada más subir: si el programa se corta antes de programar, el identificador no se pierde.» [backend/app/repositories/entrenamientos_pdf.py:262]
- «Cierra una operación a medias solo si sigue como se leyó: mismo intento, misma fase y caducada.» [backend/app/repositories/entrenamientos_pdf.py:267]
- «El resultado de un intento. Uno ya cerrado o sustituido no se cambia.» [backend/app/repositories/entrenamientos_pdf.py:272]

**`backend/app/repositories/garmin_data.py`**
- «mismos mensajes sin la cadena de conexión» [backend/app/repositories/garmin_data.py:10]
- «si no se puede, ErrorBD para todo» [backend/app/repositories/garmin_data.py:65]
- «escritura (siempre upsert)» [backend/app/repositories/garmin_data.py:68]
- «El detalle que ya hubiera se conserva si no se pasa otro.» [backend/app/repositories/garmin_data.py:75]
- «Solo para las borradas en Garmin y solo si se pide (garmin_sync.py --borrar-eliminadas).» [backend/app/repositories/garmin_data.py:98]
- «Apunta o completa la medición de ese día; los campos que no se pasan se conservan. El peso, si viene, queda también como pesaje a mano (en una sola transacción).» [backend/app/repositories/garmin_data.py:139-140]
- «Solo las claves, sin tocar las series: recortarlas al leer cuesta más que traerlas enteras (medido, T202), así que sin la columna guardada se lee como antes de P36.» [backend/app/repositories/garmin_data.py:256-257]
- «Con la columna (migración de schema.sql) se lee ya compactado; una fila sin rellenar se lee con sus claves.» [backend/app/repositories/garmin_data.py:260]
- «La serie con solo las columnas que se leen, con su posición nueva; lo que no es un objeto se deja tal cual.» [backend/app/repositories/garmin_data.py:284]

**`backend/app/repositories/plan_garmin.py`**
- «En una transacción. sesiones: [{garmin_id, fecha, nombre, deporte, pasos}]. Devuelve los recuentos. Las publicaciones sin terminar (estado distinto de «programado») no se tocan ni se duplican.» [backend/app/repositories/plan_garmin.py:15-17]
- «Con huella, para que Entrenamientos no vuelva a subir la misma sesión; si otra igual ya la tiene, sin ella.» [backend/app/repositories/plan_garmin.py:76]

**`backend/app/repositories/training_plan.py`**
- «Bloqueo hasta el COMMIT: dos cambios a la vez no pueden validarse sobre un plan que ya no existe» [backend/app/repositories/training_plan.py:83]
- «cerrar sin COMMIT deshace la transacción» [backend/app/repositories/training_plan.py:108]

**`backend/app/schemas/entrenamientos_pdf.py`**
- «Un solo nivel: dentro no puede haber otro grupo.» [backend/app/schemas/entrenamientos_pdf.py:47]
- «Una sesión interpretada tal como se enseña: sin texto del PDF ni evidencias.» [backend/app/schemas/entrenamientos_pdf.py:57]
- «no se sabe si se creó o si quedó programada ya existía la misma sesión: no se ha enviado nada» [backend/app/schemas/entrenamientos_pdf.py:98-99]

**`backend/app/schemas/formas.py`**
- «sin confirmar: no se sabe si se creó o si quedó programada» [backend/app/schemas/formas.py:302]

**`backend/app/schemas/plan_garmin.py`**
- «Vacía a propósito: cualquier campo da 422.» [backend/app/schemas/plan_garmin.py:6]

**`backend/app/schemas/sync.py`**
- «Vacía a propósito: ni fechas, ni tokens, ni borrados. Cualquier campo da 422.» [backend/app/schemas/sync.py:6]

**`backend/app/services/dashboard_cache.py`**
- «construir() da la respuesta del dashboard. Sin huella no hay caché: se lee cada vez.» [backend/app/services/dashboard_cache.py:53]
- ««fresco» no se fía de lo guardado, tampoco de la marca de código» [backend/app/services/dashboard_cache.py:69]
- «la página pide las dos cosas a la vez: nunca vistas de una lectura vieja» [backend/app/services/dashboard_cache.py:90]

**`backend/app/services/dashboard_service.py`**
- «los días con sesiones de Garmin, antes de calcular nada» [backend/app/services/dashboard_service.py:45]

**`backend/app/services/importador_pdf_entrenamientos.py`**
- «una fila que no cuadra deja sin fecha las siguientes» [backend/app/services/importador_pdf_entrenamientos.py:232]
- «La sesión como la enseña la API: sin texto del PDF ni evidencias.» [backend/app/services/importador_pdf_entrenamientos.py:386]
- «Lee, interpreta y guarda la estructura. Nunca llama a Garmin.» [backend/app/services/importador_pdf_entrenamientos.py:435]

**`backend/app/services/notacion_entrenamientos.py`**
- «un solo descanso vale detrás de cada distancia» [backend/app/services/notacion_entrenamientos.py:75]

**`backend/app/services/proyeccion_vistas.py`**
- «el día está hecho solo si lo están todas sus sesiones» [backend/app/services/proyeccion_vistas.py:116]
- «Añade las cifras derivadas que React solo pinta y deja los números como los escribe JavaScript.» [backend/app/services/proyeccion_vistas.py:366]
- «Como en el fichero que recibía el exportador: claves de texto y nada que no sea JSON» [backend/app/services/proyeccion_vistas.py:378]

**`backend/app/services/publicacion_entrenamiento.py`**
- «La sesión interpretada no se puede publicar.» [backend/app/services/publicacion_entrenamiento.py:41]
- «La misma sesión ya está publicada o en camino: se dice cómo está, sin su clave y sin enviar nada.» [backend/app/services/publicacion_entrenamiento.py:57]
- «(estado, fase), o None si la operación ha cambiado mientras tanto. Lo que se quedó a medias (reinicio) se cierra sin volver a enviar nada.» [backend/app/services/publicacion_entrenamiento.py:78-79]
- «Vuelve a poner en el calendario lo que se creó sin programar. Nunca sube nada.» [backend/app/services/publicacion_entrenamiento.py:134]
- «Lo que queda por resolver, para recuperarlo tras recargar. Solo lectura local.» [backend/app/services/publicacion_entrenamiento.py:166]
- «Guarda el resultado. Si la base falla, se informa sin repetir ninguna escritura en Garmin.» [backend/app/services/publicacion_entrenamiento.py:181]
- «sin la fase guardada no se programa» [backend/app/services/publicacion_entrenamiento.py:224]

**`backend/app/services/recalculo_service.py`**
- «antes de tocar el plan: sin Garmin no se cambia nada» [backend/app/services/recalculo_service.py:31]

**`backend/app/services/sincronizacion_plan.py`**
- «Con entradas sin fecha legible no se sabe si algo falta: no se borra» [backend/app/services/sincronizacion_plan.py:34]
- «sin entrenamiento detrás no hay nada que guardar» [backend/app/services/sincronizacion_plan.py:51]

**`backend/app/services/sync_launcher.py`**
- «Mensaje fijo para un fallo: la salida de error no se envía (puede llevar detalles de la conexión).» [backend/app/services/sync_launcher.py:15]
- «La línea «Sync OK (...)» solo lleva recuentos: días, actividades y huecos» [backend/app/services/sync_launcher.py:49]

**`backend/app/services/sync_service.py`**
- «(fecha, tipo) sin fila en los últimos 90 días, antes de los `dias` que ya se van a descargar. `guardados` es {tipo: fechas guardadas}; de cada tipo solo cuenta desde su primer día.» [backend/app/services/sync_service.py:78-79]
- «Los campos cuyo cambio obliga a actualizar. Lo demás Garmin lo recalcula y daría cambios falsos.» [backend/app/services/sync_service.py:94]
- «Nuevas, cambiadas y borradas con una sola lista de Garmin. Si la lista falla, no se toca nada.» [backend/app/services/sync_service.py:109]
- «una lista vacía puede ser un fallo: no se marca ni se borra nada» [backend/app/services/sync_service.py:113]
- «El dato del reloj principal. No se guarda ningún identificador.» [backend/app/services/sync_service.py:194]
- «Huecos: días y tipos sin guardar, anteriores a los que se acaban de descargar» [backend/app/services/sync_service.py:281]
- «Baja los apartados que falten de cada actividad. `conectar()` solo se llama si hay algo pendiente.» [backend/app/services/sync_service.py:341]

**`backend/app/services/vistas_service.py`**
- «Las vistas que se incrustan en la página: sin lo que ella ya lleva en sus datos (lista y series).» [backend/app/services/vistas_service.py:32]

**`backend/constraints.txt`**
- «Versiones ya verificadas en el proyecto (ci/requirements.txt y .venv); no se duplican con otras.» [backend/constraints.txt:1]

**`backend/db/migrations/0057_usuarios.sql`**
- «La columna nace con el usuario como valor inicial y después se le quita: las filas quedan asignadas sin actualizarlas (no salta el historial del plan ni cambia «actualizado») y ninguna escritura nueva se asigna sola.» [backend/db/migrations/0057_usuarios.sql:26-27]

**`backend/db/migrations/0099_plan_sesiones.sql`**
- «La misma sesión no se sube dos veces (FR-005): solo un fallo seguro libera la fecha y el contenido» [backend/db/migrations/0099_plan_sesiones.sql:27]
- «Publicaciones anteriores no fallidas y con fecha (FR-013): una fila por usuario y clave, sin inventar el contenido. No consta que ninguna programación se rechazara: las que quedaron sin programar no ofrecen reintento.» [backend/db/migrations/0099_plan_sesiones.sql:34-35]

**`backend/db/schema.sql`**
- «Una sesión no se sube dos veces: solo una publicación que falló del todo deja repetirla con otra clave» [backend/db/schema.sql:160]
- «La misma sesión no se sube dos veces (FR-005): solo un fallo seguro libera la fecha y el contenido» [backend/db/schema.sql:222]
- «Relleno de las filas anteriores a la columna (no cambia `actualizado`; si ya está hecho, no toca nada)» [backend/db/schema.sql:261]

**`comprobar.py`**
- «Ficheros del proyecto como rutas relativas POSIX (o solo los de .venv).» [comprobar.py:274]
- «Lee campos de un handoff sin ejecutarlo ni modificarlo.» [comprobar.py:427]
- «Estado y aprobaciones de la spec (regla sdd.md): sin ellas no se implementa.» [comprobar.py:494]
- «Filas de la tabla Markdown que sigue a «## titulo», sin la cabecera; None si falta la sección o la tabla.» [comprobar.py:540]
- «Devuelve los motivos por los que las comprobaciones impiden aprobar (FR-012).» [comprobar.py:551]
- «FR-007: el informe solo vale para lo auditado. Después solo pueden cambiar su audit.md y su handoff.md.» [comprobar.py:607]
- «Commit a commit, para que un cambio deshecho después no pase desapercibido» [comprobar.py:622]
- «El veredicto declarado tiene que salir de lo anterior (FR-005, FR-006). BLOQUEADA siempre se admite» [comprobar.py:704]
- «Capas, ciclos, un solo cliente de la API, ECharts en un solo sitio, nada externo ni HTML sin escapar.» [comprobar.py:749]
- «Rutas versionadas que no pueden volver: Cordova, la app nativa de Kotlin, Connect IQ y la distribución offline. No se prohíbe `android/` en general, ni Java, Kotlin ni Gradle: una aplicación móvil futura (p. ej. Capacitor) tendría su spec y su propia …» [comprobar.py:840-842]
- «Historia y esta propia guarda: nombran lo retirado a propósito. Las specs, el CHANGELOG, los criterios y el historial son el registro; la guarda y su prueba son las que lo buscan. `garminconnect` (Garmin Connect) no coincide con nada.» [comprobar.py:852-853]
- «workflow «CI», job «calidad obligatoria»: el nombre que verá el ruleset de main» [comprobar.py:917]
- «La matriz de CI: (id, qué comprueba, obligatoria, requisitos, función o motivo de la omisión). Requisitos: ("programa", nombre), ("modulo", nombre) o ("fichero", ruta). Se miran antes de ejecutar: algunos modos salen con 0 y un aviso si no tienen Node, y eso …» [comprobar.py:1007-1010]
- «Ejecuta la matriz y devuelve (resultados, código): 0 solo si todas las obligatorias están en OK.» [comprobar.py:1054]
- «Las defensas de la API local y de sincronizar: host, origen, cabecera, una sola a la vez y errores sin la salida de los programas. Con repositorios en memoria y un ejecutor falso: ni Garmin ni la base.» [comprobar.py:1193-1194]
- «Plan: secciones y partes de textos (del backend, sin red); huecos de plantillas» [comprobar.py:1237]
- «Sin recursos externos (las direcciones locales del servidor de serve.py no cuentan) Solo cuenta el uso real (un @import con comillas o url(), o un src= de atributo), no el texto que los nombra» [comprobar.py:1256-1257]

**`docs/generar.py`**
- «En git y también los nuevos aún sin añadir (no ignorados): así el resultado no cambia al hacer el commit.» [docs/generar.py:60]
- «Hasta qué commit se lista el histórico. El HTML no puede contener el hash del commit que lo guarda, así que: si el HTML tiene cambios sin subir (se acaba de generar), HEAD; si no, el anterior al último commit que lo tocó. Así comprobar.py docs da lo mismo …» [docs/generar.py:79-81]
- «[(hash corto, fecha, título, ficheros, +líneas, −líneas)] del más reciente al más antiguo. Sin autor ni correo.» [docs/generar.py:89]
- «Mapa de ficheros: reglas y skills se describen solos; el resto, en ficheros.json» [docs/generar.py:252]

**`frontend/montaje.py`**
- «La carpeta compilada de ese guion de npm, compilando solo si hace falta.» [frontend/montaje.py:58]
- «Deja en destino la web conectada, sin ningún dato dentro: los pide a la API. origen_api: la dirección de la API si no es la de siempre; solo del propio ordenador.» [frontend/montaje.py:73-76]
- «ya está montada esta compilación para esta API: no se copia de nuevo» [frontend/montaje.py:83]
- «Si destino es esa misma web, completa y sin tocar.» [frontend/montaje.py:108]

**`frontend/playwright.config.ts`**
- «Navegador ya instalado (no se descarga ninguno) y servidor de fixtures inventados: ni Garmin ni la base.» [frontend/playwright.config.ts:6]

**`frontend/src/api/client.ts`**
- «Cliente tipado de la API local: loopback, cabecera X-Notas, sin credenciales y sin caché del navegador.» [frontend/src/api/client.ts:1]

**`frontend/src/api/errors.ts`**
- «Un solo tipo de error para la interfaz: «message» ya está en español. No se registran cuerpos ni textos.» [frontend/src/api/errors.ts:1]
- «Sin el programa (otro servidor en ese puerto) no llega el JSON de la API» [frontend/src/api/errors.ts:40]

**`frontend/src/api/etagCache.ts`**
- «ETag e If-None-Match por recurso (FR-005): ante un 304 se devuelve el cuerpo guardado, nunca uno vacío.» [frontend/src/api/etagCache.ts:1]
- «304 sin nada guardado: se repite la petición sin validador» [frontend/src/api/etagCache.ts:25]

**`frontend/src/api/mutations.ts`**
- «Lectura y escritura de apuntes (notas y comidas). Tras escribir se vuelve a leer lo guardado; sin reintentos.» [frontend/src/api/mutations.ts:4]

**`frontend/src/api/types.ts`**
- «Nombres cortos para los tipos generados del OpenAPI: aquí no se define ninguna forma a mano.» [frontend/src/api/types.ts:1]

**`frontend/src/app/providers.tsx`**
- «Solo se reintenta lo que puede arreglarse solo» [frontend/src/app/providers.tsx:14]

**`frontend/src/components/charts/EChart.tsx`**
- «En un entorno sin tamaño (pruebas) no se dibuja: queda la tabla alternativa» [frontend/src/components/charts/EChart.tsx:35]
- «ECharts es lo que más pesa: la web conectada lo carga con la primera gráfica. Sin conexión va dentro del HTML.» [frontend/src/components/charts/EChart.tsx:39]

**`frontend/src/components/charts/echarts.ts`**
- «Solo lo que se usa de ECharts (importación selectiva).» [frontend/src/components/charts/echarts.ts:1]

**`frontend/src/components/common/AlEntrarEnPantalla.tsx`**
- «Monta su contenido cuando se acerca a la pantalla: la gráfica no se descarga ni se dibuja hasta entonces.» [frontend/src/components/common/AlEntrarEnPantalla.tsx:3]

**`frontend/src/components/common/Drawer.tsx`**
- «Quién tenía el foco al abrir la ficha, para devolvérselo al cerrarla (la lista puede haberse repintado: si ya no está, a «main»)» [frontend/src/components/common/Drawer.tsx:8]

**`frontend/src/components/common/KpiCard.tsx`**
- «Línea suave con relleno, solo decorativa: el dato real está escrito al lado.» [frontend/src/components/common/KpiCard.tsx:17]
- «Barras pequeñas, solo decorativas.» [frontend/src/components/common/KpiCard.tsx:50]
- «Aro de estado, solo decorativo.» [frontend/src/components/common/KpiCard.tsx:72]
- «Valor principal ya formateado; null: sin dato.» [frontend/src/components/common/KpiCard.tsx:91]

**`frontend/src/components/common/StatusIndicator.tsx`**
- «El color nunca va solo: quien no lo ve oye el estado.» [frontend/src/components/common/StatusIndicator.tsx:8]

**`frontend/src/components/common/Table.tsx`**
- «Tabla ancha con su propio desplazamiento, accesible con teclado: la página no se mueve de lado.» [frontend/src/components/common/Table.tsx:4]

**`frontend/src/components/layout/SyncButton.tsx`**
- «La sincronización solo se lanza al pulsar; nunca al cambiar de pestaña.» [frontend/src/components/layout/SyncButton.tsx:7]

**`frontend/src/components/layout/useTheme.ts`**
- «sin almacenamiento, el tema dura lo que la pestaña» [frontend/src/components/layout/useTheme.ts:25]

**`frontend/src/features/actividad/ActivityComparison.tsx`**
- «La comparación la calcula FastAPI (métricas, colores, avisos, resumen y texto para copiar): aquí solo se pinta. Sin conexión no se pide ni se calcula nada.» [frontend/src/features/actividad/ActivityComparison.tsx:1-2]

**`frontend/src/features/actividad/ActivityListPage.tsx`**
- «Los filtros se conservan al cambiar de pestaña, como en la web de siempre.» [frontend/src/features/actividad/ActivityListPage.tsx:24]
- ««soloAncho»: en el móvil no cabe y el nombre de la actividad se cortaba.» [frontend/src/features/actividad/ActivityListPage.tsx:79]

**`frontend/src/features/articulos/ArticulosPage.tsx`**
- «El contenido es texto: React lo escapa, así que ningún artículo puede meter HTML ni scripts.» [frontend/src/features/articulos/ArticulosPage.tsx:1]
- «Cada fila es una ficha: se lee igual en el móvil, sin tablas anchas» [frontend/src/features/articulos/ArticulosPage.tsx:25]

**`frontend/src/features/entrenamientos/EntrenamientosPage.tsx`**
- «De hoy en adelante, las que se pueden crear sin corregir nada» [frontend/src/features/entrenamientos/EntrenamientosPage.tsx:110]

**`frontend/src/features/entrenamientos/RevisionSesion.tsx`**
- «una doble pulsación llega antes de que la pantalla cambie» [frontend/src/features/entrenamientos/RevisionSesion.tsx:53]
- «Con un duplicado no se ha enviado nada: se puede corregir la fecha o los pasos y volver a confirmar» [frontend/src/features/entrenamientos/RevisionSesion.tsx:55]
- «Un envío anterior sin confirmar para ese día: se avisa antes de confirmar otro» [frontend/src/features/entrenamientos/RevisionSesion.tsx:60]
- ««Ver en PLAN» solo cuando la ficha ya está allí: una operación en curso todavía no aparece» [frontend/src/features/entrenamientos/RevisionSesion.tsx:64]
- «Un duplicado que se estaba enviando: el texto sigue a lo que se lee ahora, nunca a la primera respuesta. Que desaparezca de pendientes no dice cómo acabó: solo se afirma lo que se ve» [frontend/src/features/entrenamientos/RevisionSesion.tsx:70-71]
- «Sin respuesta, con un fallo del servidor o aún en curso, no se sabe cómo acabó» [frontend/src/features/entrenamientos/RevisionSesion.tsx:126]
- «También tras un error: lo guardado puede haber cambiado. Recargar solo lee» [frontend/src/features/entrenamientos/RevisionSesion.tsx:129]

**`frontend/src/features/entrenamientos/api.ts`**
- «Lo sin resolver, leído de la base de este ordenador: no consulta a Garmin.» [frontend/src/features/entrenamientos/api.ts:28]
- «Repetir la llamada con la misma clave solo devuelve lo que ya pasó: no vuelve a subir nada.» [frontend/src/features/entrenamientos/api.ts:42]

**`frontend/src/features/entrenamientos/pasos.ts`**
- «Cómo se enseñan y se corrigen los pasos de una sesión. Solo formato y lectura de campos: valida el servidor.» [frontend/src/features/entrenamientos/pasos.ts:1]

**`frontend/src/features/fichas/FichaSesion.tsx`**
- «Una identidad que no existe vuelve al día: no se elige otra sesión en su lugar» [frontend/src/features/fichas/FichaSesion.tsx:122]

**`frontend/src/features/hoy/HoyPage.tsx`**
- «La comida es siempre la de hoy, aunque la tarjeta de la sesión ya enseñe mañana» [frontend/src/features/hoy/HoyPage.tsx:232]

**`frontend/src/features/hoy/Recalcular.tsx`**
- «Sin Garmin se calcula con lo guardado, y se dice» [frontend/src/features/hoy/Recalcular.tsx:16]

**`frontend/src/features/nutricion/CalendarioDietas.tsx`**
- «La comida de hoy dice «Hoy sin déficit» solo si las vistas son de hoy» [frontend/src/features/nutricion/CalendarioDietas.tsx:26]

**`frontend/src/features/nutricion/MealCalendar.tsx`**
- «Borradores por día, solo en memoria.» [frontend/src/features/nutricion/MealCalendar.tsx:16]

**`frontend/src/features/nutricion/NutricionPage.tsx`**
- «Los objetivos, calorías y escenarios llegan calculados: aquí no se recomputa nada.» [frontend/src/features/nutricion/NutricionPage.tsx:1]

**`frontend/src/features/peso/PesoPage.tsx`**
- «Mediciones de la báscula. Las diferencias y su estado vienen del backend. La web no escribe pesos.» [frontend/src/features/peso/PesoPage.tsx:1]

**`frontend/src/features/plan/Calendario.tsx`**
- «Sin sesiones y con una sola actividad no hace falta la lista del día» [frontend/src/features/plan/Calendario.tsx:43]

**`frontend/src/features/plan/PlanPage.tsx`**
- «El plan llega resuelto del backend: aquí no se calculan ni se reescriben sesiones.» [frontend/src/features/plan/PlanPage.tsx:1]

**`frontend/src/features/plan/dia.ts`**
- «Las sesiones que cuentan como entrenamiento: el descanso y el libre son solo contexto.» [frontend/src/features/plan/dia.ts:26]

**`frontend/src/features/seguimiento/RegistroDia.tsx`**
- «Un día sin apuntar: lo que Garmin ya sabe de las carreras de ese día.» [frontend/src/features/seguimiento/RegistroDia.tsx:11]
- «Lo último apuntado de cada ejercicio antes de este día, para ver la progresión.» [frontend/src/features/seguimiento/RegistroDia.tsx:37]

**`frontend/src/features/seguimiento/reglas.ts`**
- ««2:10» o «2:09:59» en segundos; null si no se entiende.» [frontend/src/features/seguimiento/reglas.ts:58]
- «Lee un CSV exportado desde aquí. Lanza un error con la fila que no se entiende.» [frontend/src/features/seguimiento/reglas.ts:113]

**`frontend/src/styles/theme.css`**
- «Los campos de fecha pasan el foco entre sus partes (día, mes, año) y en ellas :focus-visible no siempre se cumple» [frontend/src/styles/theme.css:75]

**`frontend/src/utils/dates.ts`**
- «Fechas del calendario del dispositivo, solo para decidir qué se enseña.» [frontend/src/utils/dates.ts:1]

**`frontend/src/utils/format.ts`**
- «Presentación de números y fechas en español (decimales con coma). Solo formato: ningún cálculo deportivo.» [frontend/src/utils/format.ts:1]

**`frontend/vite.config.ts`**
- «La página conectada se sirve en 5180 y la API vive en 5182, las dos solo en 127.0.0.1.» [frontend/vite.config.ts:8]

**`scripts/entrenamientos/arnes.py`**
- «1) Red bloqueada antes de importar nada que pueda conectarse» [scripts/entrenamientos/arnes.py:25]

**`scripts/entrenamientos/create_pista_diciembre.py`**
- «Crea en Garmin las cinco sesiones de pista de diciembre de 2026 (miércoles 2, 9, 16, 23 y 30). Calentamiento (con la técnica de carrera dentro) y enfriamiento terminan al pulsar LAP. Las series llevan ritmo objetivo (±5 s/km; el 200, ±10) y el tiempo de cada …» [scripts/entrenamientos/create_pista_diciembre.py:1-4]
- «Calentamiento hasta LAP + cuerpo + enfriamiento hasta LAP. La técnica va dentro del calentamiento: el usuario no quiere un segundo LAP antes de las series.» [scripts/entrenamientos/create_pista_diciembre.py:46-47]

**`scripts/entrenamientos/create_workout_300_800.py`**
- «miércoles OBSOLETO: entrenamiento ya borrado, no reutilizar · versión intensa (5 rondas), se borra antes de crear la conservadora» [scripts/entrenamientos/create_workout_300_800.py:6-7]

**`scripts/entrenamientos/garmin_comun.py`**
- «Sale sin tocar Garmin salvo que el script se lance con --ejecutar.» [scripts/entrenamientos/garmin_comun.py:21]

**`ui/actividad.js`**
- «Datos de la cabecera del detalle, en orden y solo los que se enseñan: [clave, valor]» [ui/actividad.js:31]
- «Serie de ritmo del detalle: sin los puntos de casi parado (< 0,8 m/s)» [ui/actividad.js:38]

**`ui/agenda.js`**
- «Consejo para el día siguiente (solo ayer y hoy)» [ui/agenda.js:50]

**`ui/comparar.js`**
- «Etiqueta, unidad de la diferencia y sentido de mejora (-1: menos es mejor, 1: más es mejor, 0: no se interpreta)» [ui/comparar.js:13]
- «Métricas de una pareja: las de su familia; en «otros», distancia y desnivel solo si las dos los tienen» [ui/comparar.js:22]
- «Resumen en lenguaje sencillo (3–5 frases), solo con las cifras de la comparación; sin consejos médicos ni predicciones» [ui/comparar.js:73]
- «Texto para pegar en Claude a mano (opción C): deporte, métricas y diferencias; sin nombre, fecha exacta ni lugar» [ui/comparar.js:89]

**`ui/nutricion.js`**
- «a mediodía, para que ningún cambio de hora mueva la fecha» [ui/nutricion.js:43]

**`ui/peso.js`**
- «Próxima revisión: el primer lunes después de la última medición, y nunca antes de hoy» [ui/peso.js:21]
- «estado: 'ok' si mejora, 'bad' si empeora, null si igual, neutro o sin anterior» [ui/peso.js:30]

**`ui/plan.js`**
- «Sesiones concretas por fecha (plan → dias). Van después de la semana tipo para sustituirla; «nota» no se muestra» [ui/plan.js:87]
- «¿Está hecho el entrenamiento del día? Carrera a pie: hace falta una carrera; resto: una actividad que no lo sea. Descanso y libre nunca cuentan como hechos. acts: actividades de ese día» [ui/plan.js:92-93]
- «Devuelve las contradicciones del plan, en frases. Los kilómetros, la larga y los textos de días solo se miran desde la semana en curso: lo ya pasado no se toca» [ui/plan.js:148-149]
- «Textos: carreras retiradas y objetivos de media que ya no valen» [ui/plan.js:165]
- «¿La ficha del día lleva la tabla km a km? (solo la carrera de Zara)» [ui/plan.js:179]

**`ui/salud.js`**
- «hoy: 'AAAA-MM-DD' (la app usa el día de la generación); sin él, el día del navegador «a, b y c»» [ui/salud.js:9-10]

## 4. Huecos

- Números de spec sin carpeta ni comentario que los cite: 0038, 0039, 0083, 0092, 0097. No se ha encontrado en el repositorio el motivo de cada salto.
- Los comentarios solo cuentan lo que sigue en el código: lo borrado no aparece aquí (está en el historial de Git).
