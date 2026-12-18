<!--
Informe de sincronización
- Versión: 12.0.0 → 13.0.0 (mayor: el propietario retira el tercer auditor en todo el proceso, porque solo tiene a Codex y Claude Code, el 2026-12-18; con un solo implementador sigue la auditoría cruzada; si implementan los dos, la sustituyen la verificación de quien implementa y la revisión del propietario. En 0106 se retira T064). Se sincronizan AGENTS.md, CLAUDE.md, reglas SDD y los documentos de 0106.
- Versión: 11.0.0 → 12.0.0 (mayor: excepción temporal al reparto del principio IX para la spec 0106; autorización expresa del propietario el 2026-12-17). No cambia el régimen ordinario ni las garantías de auditoría independiente, seguridad, coste e integración. Se sincronizan AGENTS.md, CLAUDE.md, reglas SDD y los documentos de 0106.
- Versión: 10.0.0 → 11.0.0 (mayor: cambia el requisito de acceso exclusivo del propietario del principio II; spec 0106, aprobación expresa del propietario el 2026-12-17).
- Principio I: el objetivo individual se lee solo del plan de cada corredor; sin plan se muestra ausencia de objetivo.
- Principio II: permitir registro público y sesiones verificadas con aislamiento de datos, permisos y secretos por usuario. El acceso de terceros se mantiene deshabilitado hasta aprobar las pruebas, el coste y el despliegue.
- Principio III: no habilitar planes de pago ni excedentes; objetivo de 0 €/mes, con cierre preventivo y consulta ante límites no acreditados.
- Se actualizan en el mismo cambio `.claude/rules/privacidad.md` y `CLAUDE.md`. La spec 0105 de Capacitor conserva su propia aprobación del principio VI.
- Versión: 9.0.0 → 10.0.0 (mayor: cambia una garantía del principio II; spec 0104, decisiones M1–M3 del propietario el 2026-12-16).
- Principio II: un conector MCP de producción, de solo lectura y con token personal, en la web de Amplify (`/mcp`), para Claude Code y Codex; el propietario autoriza que lo que lean llegue a Anthropic y OpenAI.
- Versión: 8.1.0 → 9.0.0 (mayor: cambia una garantía del principio II; spec 0103, decisión D7 del propietario el 2026-12-16).
- Principio II: crear y programar en Garmin los entrenamientos revisados de un PDF también desde producción, con la sesión de D5 y las mismas protecciones (confirmación, clave de idempotencia, nunca borrar). El plan en Garmin y `.garmin_tokens` siguen solo en este ordenador.
- Se actualizan en el mismo cambio `.claude/rules/privacidad.md` y `CLAUDE.md`.
- Versión: 8.0.0 → 8.1.0 (menor: amplía el principio II; spec 0103, decisión D6 del propietario el 2026-12-16).
- Principio II: en producción, interpretar un PDF de entrenamientos usa la API de OpenAI con la clave del propietario (secreto de Amplify); solo se envía el texto de cada casilla, nunca el PDF, datos de salud ni nombres. En el PC sigue Ollama.
- Se actualiza en el mismo cambio `.claude/rules/privacidad.md`.
- Versión: 7.1.0 → 8.0.0 (mayor: cambia una garantía del principio II; spec 0103, decisión D5 confirmada por el propietario el 2026-12-16).
- Principio II: en producción, la Lambda privada sincroniza con Garmin iniciando sesión con el usuario y la contraseña de Garmin que el propietario pone en variables de entorno de producción. Ningún agente la pide, lee, escribe ni muestra; nunca va a git, código, ficheros ni registros. Escribir en Garmin sigue solo desde este ordenador.
- Se actualizan en el mismo cambio `.claude/rules/privacidad.md` y `CLAUDE.md`.
- Versión: 7.0.0 → 7.1.0 (menor: amplía el principio II; spec 0103, decisión D2 aprobada por el propietario el 2026-12-15).
- Principio II: la API de Amplify puede ejecutar el Python de `backend/` en una Lambda privada (sin URL pública), que solo invoca el servidor de Amplify tras comprobar la sesión, con permisos mínimos y el token de la base por SigV4.
- Se actualizan en el mismo cambio `.claude/rules/privacidad.md` y `CLAUDE.md`.
- Versión: 6.0.0 → 7.0.0 (mayor: cambia el principio II; spec 0103, aprobada por el propietario el 2026-12-15).
- Principio II: dos modos de una sola base, local (loopback) o amplify (`*.db.amplify.app`, TLS verificado y token temporal de la CLI de AWS); la API de Amplify exige la sesión de la cuenta propietaria; Garmin solo desde este ordenador.
- Se actualizan en el mismo cambio `.claude/rules/privacidad.md` y `CLAUDE.md`.
- Versión: 5.0.0 → 6.0.0 (mayor: excepción temporal de los principios III, VII, VIII y IX, spec 0096; decisión expresa del propietario de 2026-12-11).
- Se conserva el proceso ordinario y todos los controles de privacidad, seguridad, verificación, auditoría e integración. La excepción solo aplica al programa ampliado de 0096 y caduca con su cierre.
- Versión: 4.0.1 → 5.0.0 (mayor: cambian los principios VI y VII; spec 0095)
- Principio VI: «Una interfaz conectada». Se retiran el HTML autocontenido, la APK de Cordova, la app nativa en Kotlin, Connect IQ y la paridad entre salidas; queda React conectado a FastAPI y PostgreSQL.
- Principio VII: la verificación pasa a ser API, React (diez secciones, accesibilidad, fixtures) y CI; ya no hay regeneración del dashboard ni navegador sobre HTML.
- Principios II y III: se quitan las citas a `connectiq/resources/jsonData/` y al skill `dashboard-al-dia`.
- Anterior: 4.0.1 (2026-12-06).
- Versión: 2.3.0 → 3.0.0 (mayor: cambia el principio II; la única base es PostgreSQL local, spec 0091)
- Principio II: los datos viven solo en el PostgreSQL de este ordenador, en loopback; ni base remota ni de reserva; la API local es la puerta de la interfaz.
- Principios I, III, V y VI y restricciones técnicas: las órdenes de producto pasan a `backend/app/cli/` y los cálculos son del backend.
- Anterior, 2.2.0 → 2.3.0 (spec 0088): la base la elegía `.env`.
- Anterior, 2.1.0 → 2.2.0 (spec 0082). Principio IX: colaboración entre agentes. Codex analiza y planifica, Claude Code implementa y verifica, el usuario aprueba; contrato común en AGENTS.md; transferencia manual por la rama y los artefactos de la spec; un solo agente escribiendo por cambio; si no hay Codex, Claude hace el flujo completo como hasta ahora.
- Principio III: los skills de Spec Kit para Codex (.agents/skills/) los genera Spec Kit y no cuentan como skills propios; «nada programado» vale para cualquier agente.
- Gobierno: la constitución manda también sobre AGENTS.md.
- Quitado: nada.
- Plantillas: no cambian.
- Pendiente: nada.
-->

# Constitución de garmin-claude

Panel de entrenamiento a partir de Garmin Connect, personal por usuario; el acceso público multiusuario requiere las puertas de la spec 0106. **Aquí viven las reglas de producto** (spec 0079). Las reglas de `.claude/rules/` las desarrollan por tema, `AGENTS.md` es el contrato común de los agentes (spec 0082) y `CLAUDE.md` es la memoria técnica de Claude (stack, arranque, convenciones). Si alguna vez no coinciden, **manda esta constitución** y se corrige el otro fichero en el mismo cambio.

## Principios

### I. La media maratón manda

Todo el entrenamiento va pensado para la media maratón objetivo de la temporada. El objetivo de tiempo y su ritmo salen **solo** de `textos.objetivo` del plan (`resolver()` de `backend/app/domain/plan_formato.py`).

- El objetivo de cada corredor se lee solo de su propio plan; sin plan se muestra que no hay objetivo, nunca el de otra cuenta.
- Cada spec DEBE decir qué aporta a la media: ritmo de media, umbral, tiradas largas o volumen. Si no aporta, lo DEBE decir.
- Al explicar una sesión, análisis o propuesta, se dice qué aporta a la media; si no aporta, también.
- Las series y las carreras intermedias son preparación, no objetivos propios. NO se propone trabajo pensado solo para mejorar una distancia corta.
- Ninguna spec, plan, tarea ni código copia fechas, tiempos, ritmos o pesos del plan: se usan los huecos (`{objetivo_media}`, `{ritmo_media}`, `{peso_meta}`, `{peso_limite}`) o se leen del plan.

### II. Privacidad de los datos de salud (NO NEGOCIABLE)

- NUNCA van datos personales concretos (peso, salud, resultados con nombre) a commits, specs, backlog, changelog, README ni servicios externos. Se habla de lógica y de números agregados.
- NUNCA se suben a git `data/`, `.garmin_tokens`, `.env`, logs ni ficheros con credenciales.
- Ningún agente pide, lee, escribe ni muestra la contraseña de Garmin. Solo existe, además de en la cabeza del propietario, en las variables de entorno de producción que pone él (spec 0103, D5), de donde la lee únicamente la sincronización de la nube al iniciar sesión. Nunca va a git, código, `.env` versionado, ficheros, registros ni respuestas de la API.
- Los datos viven en **una sola** base PostgreSQL, esquema `garmin`, en uno de dos modos que fija `GARMIN_DB_MODO`: **local** (spec 0091), el PostgreSQL de este ordenador, con `GARMIN_DB_URL` y solo `localhost`, `127.0.0.1` o `::1`, sin abrir el servidor de la base a la red; o **amplify** (spec 0103), la base de Amplify del propietario, que aloja exclusivamente las filas aisladas de cada cuenta cuando se autorice el modelo multiusuario, solo en `*.db.amplify.app`, con TLS verificado (`verify-full`) y un token temporal que da la CLI de AWS al conectar, que nunca se guarda en `.env`, en código ni en registros. La identidad de AWS que lo pide tiene solo los permisos de conectar a esa base. Cualquier otro host se rechaza antes de conectar. No hay base de reserva ni dos bases escribiendo a la vez. La cadena de conexión nunca se muestra. Toda lectura o escritura nueva filtra por `usuario_actual()`.
- La interfaz llega a los datos solo por la API. La API local (`backend/`) solo escucha en `127.0.0.1`, con rutas fijas, y valida host, origen y cabecera local. La API de Amplify (spec 0103) protege las sesiones (cookie `HttpOnly`, `Secure`, `SameSite=Strict`), exige la cabecera `X-Notas` y valida su propio origen; una sesión anónima no lee ni escribe datos protegidos. Detrás de ella, el mismo Python de `backend/` puede correr en una Lambda privada (spec 0103, D2): sin URL pública, solo la invoca el servidor de Amplify después de comprobar la sesión, sin la cookie, y con un rol que solo puede pedir el token de esa base (por SigV4) y escribir sus registros. Ninguna registra el texto de las notas ni de las comidas.
- Acceso multiusuario (spec 0106): se permite ofrecer registro público, verificación de correo y sesiones propias con la autenticación integrada de Amplify Basic. Hasta que la spec y el plan sean aprobados, la implementación verificada y auditada y el despliegue autorizado, el acceso sigue siendo exclusivo de la cuenta propietaria. Cada alta nueva comienza sin actividades, planificación, mediciones ni registros de otros usuarios. El repositorio permanece privado.
- En el modo público, la identidad y los permisos DEBEN derivarse de la sesión verificada por el servidor, no de parámetros aportados por el cliente, una variable ambiental, el primer usuario de la base ni una identidad por defecto. Toda operación, política de acceso a datos, consulta indirecta, caché, conexión reutilizada y exportación DEBE quedar aislada por usuario. Una identidad ausente, desconocida o ambigua se deniega. La API local conserva el contexto inequívoco configurado por el propietario; no se abre a la red.
- Ninguna cuenta pública puede utilizar las credenciales de Garmin, la clave de IA ni el token MCP del propietario o leer, modificar o inferir datos ajenos. El permiso de integración individual de terceros, el envío de sus datos a otros servicios y sus costes exigen una spec y autorización propias. Antes de abrir el servicio, se deben verificar el aislamiento con datos sintéticos, la seguridad, el tratamiento de datos de salud, la gestión de acceso, exportación y borrado, la migración sin pérdida y la auditoría independiente.
- La sincronización con Garmin (descargar) se hace desde este ordenador o, en producción, desde la Lambda privada cuando la cuenta propietaria la pide (spec 0103, D5): misma sincronización, sin argumentos de la petición y nunca con `--borrar-eliminadas`; si Garmin pide verificación, captcha o bloquea, se avisa sin datos y no se reintenta en bucle; los tokens que obtiene la nube no se escriben en ficheros ni registros. Crear y programar en Garmin los entrenamientos revisados de un PDF se puede hacer también desde producción (spec 0103, D7), con la misma sesión de D5 y las mismas protecciones: solo tras confirmar, con clave de idempotencia, sin repetir una subida y sin borrar nada en Garmin. El resto de escrituras en Garmin (el plan en Garmin) se hace **solo desde este ordenador**, y `.garmin_tokens` no sale de él.
- Conector MCP de producción (spec 0104): la web de Amplify sirve en `/mcp` herramientas **solo de lectura** que piden a la Lambda privada rutas GET de `/api/v1/`, sin credenciales de Garmin ni la clave de OpenAI. Exige el token personal del propietario (`Authorization: Bearer`, secreto `GARMIN_MCP_TOKEN` de Amplify, comparado en tiempo constante) y rechaza peticiones de navegador. El token no se lee, escribe ni muestra por ningún agente, ni va a git o registros. Por decisión del propietario (M3), lo que lean Claude o Codex con él llega a Anthropic u OpenAI: es la única excepción a no mandar datos de salud a servicios externos.
- Interpretar un PDF de entrenamientos usa en el PC la IA local (Ollama) y, en producción, la API de OpenAI con la clave del propietario, guardada como secreto de Amplify (spec 0103, D6). A OpenAI solo va el texto de cada casilla del calendario con el esquema fijo; nunca el PDF, datos de salud, peso ni nombres. La clave no se lee, escribe ni muestra, y ni el texto ni la respuesta se registran.

### III. Decide el usuario

- Sin la aprobación del usuario de la spec y del plan, NO se implementa. Si aparece algo nuevo, se vuelve a la spec.
- Los cambios del plan de entrenamiento (kilómetros, series, descansos, objetivos) se proponen; NO se cambian por cuenta propia.
- Para la apertura pública (spec 0106), objetivo de coste total de 0 €/mes en Amplify Basic, sin activar planes de pago, excedentes ni servicios nuevos de pago. Si no se acredita un modelo compatible con el límite para todos los servicios, no se abre el registro; los límites preventivos y el cierre de operaciones facturables se verifican antes de desplegar. Las alertas de gasto no son una garantía de coste cero. Cualquier excepción económica requiere aprobación expresa del propietario.
- Commits solo en la rama del cambio; push, PR, merge, etiquetas y despliegues, solo con su autorización (principio VIII). Para pasar a main, la regla `pasar-a-main.md`.
- NADA se escribe en Garmin Connect (entrenamientos, material) sin confirmación explícita (`--ejecutar`).
- Los datos de Garmin de la base se escriben solo con la sincronización; el peso y la báscula, con la API local o `backend/app/cli/datos.py`.
- Todo se ejecuta a mano, cuando el usuario lo pide; no hay nada programado que dependa de un agente. El proyecto no tiene skills propios; los `/speckit-*` de Claude son del usuario y los `$speckit-*` de Codex (`.agents/skills/`) los genera Spec Kit y no se editan a mano. Sincronizar con Garmin es una orden aparte: abrir o recompilar la interfaz NO sincroniza.
- NO se toca sin preguntar: la zapatilla y los entrenamientos ya cargados en Garmin; la carpeta antigua `C:\Develop\garmin-apk` (spec 0032); la carpeta `data/`, que ya no se usa.

### IV. En español

Todo en español: textos visibles, specs, planes, tareas, listas, commits y respuestas, con fechas y decimales con coma. Los nombres de ficheros, funciones y variables se quedan como están en el código.

### V. Un solo sitio para cada dato

Cada dato vive en un sitio (carreras, objetivo, fases, bloques, semana tipo, artículos: secciones del plan) y todas las pestañas dicen lo mismo. Tras cambiar el plan, las carreras, el objetivo o la interfaz, DEBE pasar `comprobar.py coherencia` y se revisan las pestañas afectadas. Un cambio no se da por terminado con contradicciones.

### VI. Una interfaz conectada

- La interfaz es **una sola**: la web de React (`frontend/`), conectada a la API local de FastAPI y a PostgreSQL. Con tema claro y oscuro, usable a 375 px sin scroll horizontal y accesible.
- No hay otras salidas: ni HTML autocontenido, ni APK de Cordova, ni app nativa de Kotlin, ni app del reloj (Connect IQ), ni modo sin conexión con datos incrustados. Una aplicación móvil futura (por ejemplo con Capacitor) exigirá su propia spec y su propia modificación de este principio.
- React solo pinta: los cálculos de producto son del backend y el frontend no accede a la base ni a Garmin. Si la API no responde, se muestra el error conectado; no hay datos de reserva.
- `ui/*.js`, sin DOM, solo se conserva como referencia de las pruebas de equivalencia de los cálculos.

### VII. Verificado y documentado

- Nada se da por hecho sin verificarlo: las comprobaciones de `comprobar.py` que toquen en OK; las pruebas del backend con dobles y del frontend (tipos, estilo, Vitest, compilación, Playwright y accesibilidad) con datos inventados; y, en una interfaz, revisión en el navegador, en escritorio y a 375 px, con la consola sin errores. Lo que exigiría la base real o Garmin y no se ha podido ejecutar se registra como pendiente, sin darlo por superado.
- Cada cambio se documenta en la misma sesión: `ARQUITECTURA.md` (cada fichero, función, pestaña o tarea nueva; y `docs/fuente/` + `python docs/generar.py` si afecta a la arquitectura; `docs/ingenieria-inversa.html` NUNCA a mano), `CHANGELOG.md`, `docs/criterios.md` y el README si cambia el uso.

### VIII. Control de versiones con Git

Todo cambio de ficheros, del tamaño que sea, sigue la regla `git.md` (spec 0078):

- Se conserva todo el historial: NUNCA se reescribe ni se borra, y NUNCA se sobrescriben ni se borran cambios del usuario.
- NUNCA se desarrolla sobre `main`. Antes de modificar nada se comprueban el estado de Git y la rama activa; si hay cambios pendientes ajenos a la tarea, se dice antes de seguir.
- Cada cambio va en su propia rama, creada desde `main` **antes** de tocar ningún fichero, con prefijo y número de spec (`feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `chore/` + `NNNN-nombre`), y sin mezclar cambios de otras funcionalidades. Con spec, la rama la crea la extensión `git` de Spec Kit con `GIT_BRANCH_NAME`, sin duplicarla.
- Durante la implementación, commits pequeños, coherentes y descriptivos en esa rama, con Conventional Commits: tipo en inglés y descripción en español (`docs(0078): …`).
- Antes de integrar: pruebas y comprobaciones en OK, y se enseñan los ficheros modificados, los commits y el resultado.
- Push, PR, merge en `main`, etiquetas y despliegues, SOLO con la autorización del usuario para ese cambio («pásalo»).
- Cada paso a `main` es una versión publicada y lleva su etiqueta anotada `vAAAA.MM.DD-N`.
- NINGÚN comando destructivo de Git (`reset --hard`, `push --force`, `rebase` o `--amend` de lo subido, `clean`, borrar ramas o etiquetas…) sin autorización expresa.
- La política se hace cumplir sola (spec 0080): la extensión `git` de Spec Kit crea la rama, Claude Code no edita fuera de una rama de cambio, los hooks de `.githooks/` (activos con `core.hooksPath`) rechazan commits y pushes que incumplen, y `comprobar.py git` avisa de lo que se escape. NUNCA se saltan los hooks (`--no-verify`) sin autorización expresa para ese caso.

Flujo obligatorio de cada petición: estado del repositorio → rama base → rama del cambio → spec → plan → tareas → análisis → implementación → commits → pruebas → resumen → autorización → integración.

### IX. Colaboración entre agentes

Codex y Claude Code trabajan con **un solo proceso SDD**, esta constitución y las mismas reglas (spec 0082). El detalle está en `AGENTS.md`.

Solo hay dos agentes, Codex y Claude Code (decisión del propietario del 2026-12-18): no se exige un tercer auditor. Si uno implementa, audita el otro como siempre; si los dos han implementado el candidato, la auditoría independiente se sustituye por la verificación de quien implementa, con sus pruebas y evidencias, y la revisión del propietario.

- Una sola autoridad: esta constitución. `AGENTS.md` (contrato común), `CLAUDE.md` y las reglas la desarrollan sin copiarla; si no coinciden, manda la constitución y el agente lo dice.
- Roles por defecto: **Codex** analiza, especifica, planifica, prepara las tareas y hace el análisis de coherencia, sin implementar código de producción; **Claude Code** implementa, prueba, documenta, registra y cierra, sin cambiar requisitos aprobados por su cuenta; **el usuario** aprueba la spec, el plan y la integración.
- La transferencia es manual y solo con lo versionado: número de spec, rama, fase terminada y siguiente fase autorizada. Quien recibe comprueba Git, documentos y aprobaciones antes de tocar nada; con una discrepancia, se para y lo dice.
- Un solo agente escribe en cada cambio y copia de trabajo a la vez. No hay orquestación ni ejecución automática de agentes.
- Si Codex no está disponible, Claude Code hace el flujo completo como hasta ahora, con las mismas aprobaciones.
- Cada agente dice qué verificaciones ha ejecutado y cuáles no; una prueba no hecha nunca se da por superada. Las instrucciones escritas no son una barrera técnica: los controles automáticos son los del principio VIII.

## Restricciones técnicas

- Python siempre con `.venv\Scripts\python.exe`; JSON con `encoding="utf-8"` y `ensure_ascii=False`.
- Todo el SQL está en `backend/app/repositories/` (`pg8000`, escrituras *upsert*): `training_plan.py` es el único que lee y escribe el plan y `garmin_data.py` la única puerta a los datos de Garmin. El código de producto en Python vive en `backend/`.
- Entre llamadas a la API de Garmin en bucle se mantiene la pausa existente.
- Windows 11, PowerShell y Git Bash (rutas con `\` en PowerShell y `/c/...` en Git Bash); los `.bat` con CRLF y rutas relativas.

## Excepción temporal aprobada: programa 0096 (2026-12-11)

Solo para la spec `0096-auditoria-rendimiento` en la rama `chore/0096-auditoria-rendimiento`, el propietario aprueba ampliar el cambio de auditoría a un programa único de mejora A–N, conforme a sus decisiones definitivas. La referencia normativa detallada es `specs/0096-auditoria-rendimiento/planificacion-futura/DECISIONES-DEFINITIVAS.md`. Esta excepción prevalece únicamente sobre las disposiciones ordinarias incompatibles de los principios III, VII, VIII y IX y el flujo de trabajo: se amplían spec/plan/tasks/analysis existentes sin recrear rama; no se requieren 14 nuevas ramas ni aprobaciones repetidas del contenido aprobado. Una batería de aceptación global al terminar A–N; preparar tests durante implementación, mantener guardas, hooks, diagnósticos previos imprescindibles, verificación focalizada necesaria y auditorías intermedias obligatorias. Corregir fallos propios y verificar sin permiso rutinario; metas de rendimiento no alcanzadas se registran y no detienen el avance si invariantes y criterios obligatorios siguen satisfechos. Adaptación técnica, dependencias justificadas, API y migraciones compatibles dentro de alcance aprobadas, preservando privacidad, seguridad, funciones y recuperación; nuevos defectos fuera de alcance al backlog. Nunca leer datos reales, modificar objetivos deportivos, abrir red, debilitar controles ni marcar tareas no verificadas. Auditoría independiente final obligatoria por riesgo crítico, CI y validadores reales en OK antes del cierre; dos ciclos de auditoría como máximo según AGENTS.md. No push de futuras implementaciones, PR nueva, merge, etiqueta ni despliegue sin permiso específico; integración 0096 sigue denegada. Commits locales en rama válida y hooks activos. La única excepción de publicación por API es este registro documental solicitado por el propietario; los agentes locales deben validar hooks antes de editar. Caduca con cierre de 0096 y no aplica a otra spec/rama. El procedimiento ordinario permanece intacto.

## Excepción temporal aprobada: implementación 0106 (2026-12-17)

Solo para la spec `0106-amplify-multiusuario` en la rama `feature/0106-amplify-multiusuario`, el propietario autoriza que **tanto Codex como Claude Code puedan implementar, verificar, documentar y cerrar** las tareas de la spec y el plan ya aprobados. Esta excepción prevalece exclusivamente sobre el reparto ordinario de funciones del principio IX y sus reglas derivadas. Se conserva un solo escritor por cambio y copia de trabajo, transferencia manual registrada por tarea o fase, verificaciones y commits obligatorios, protección de datos, límites económicos, todas las puertas de CI e integración y las autorizaciones separadas. La planificación no convierte a Codex en implementador; solo cuenta como tal cuando contribuye a la implementación del candidato.

El candidato de riesgo crítico tendrá auditoría independiente de un agente que no haya contribuido a su implementación: Claude Code puede auditar en sesión nueva de solo lectura el candidato implementado por Codex, y viceversa. Si ambos han implementado cambios del candidato, no se exige tercer auditor (constitución 13.0.0): bastan la verificación de quien implementa y la revisión del propietario. Identificar a todos los implementadores en el handoff y el informe, registrar el hash auditado y adaptar y probar el validador para esta spec sin debilitar las comprobaciones ordinarias (T006). No se permite autoauditoría ni auditar correcciones propias; máximo dos ciclos de corrección. No se autoriza orquestación automática, push, PR, merge, migraciones reales, despliegue, gasto ni apertura pública. Caduca al cerrar la spec 0106; no se extiende a 0105 ni a otras specs.

## Flujo de trabajo

0. Estado de Git y **rama del cambio** desde `main` (principio VIII, regla `git.md`).
1. `/speckit-specify` crea `specs/NNNN-nombre/spec.md` (4 cifras) en estado `borrador`.
2. `/speckit-clarify` si quedan `[NEEDS CLARIFICATION]`.
3. **Aprobación del usuario** de la spec: pasa a `aprobada`.
4. `/speckit-plan` y `/speckit-tasks`; `/speckit-analyze` antes de implementar. El plan también lo aprueba el usuario.
5. `/speckit-implement`: `en curso`, tarea a tarea, marcando `[X]` solo lo verificado.
6. Fase fija de **Registro y cierre** de `tasks.md` y estado `cerrada`, con commits en la rama.
7. Resumen (ficheros, commits y pruebas), autorización del usuario e integración con `pasar-a-main.md`, con su etiqueta.

Excepciones sin spec (se registran como «sin spec» en `CHANGELOG.md`): erratas de una línea, cambios del plan dictados en el chat (`plan.md`) y apuntes de peso (`peso.md`).

## Gobierno

- Esta constitución manda sobre `AGENTS.md`, `CLAUDE.md` y las reglas. Si una regla, `AGENTS.md` o `CLAUDE.md` cambia algo que toca un principio, se revisa aquí en el mismo cambio.
- Esta constitución se cambia con una spec, como cualquier otro cambio, y se sube la versión: mayor si se quita o cambia un principio, menor si se añade uno, parche si es redacción.
- `/speckit-analyze` trata como crítico cualquier incumplimiento de un principio.
- La política de Git está en la regla `git.md`; si cambia, se revisa el principio VIII en el mismo cambio.
- `comprobar.py specs` comprueba el formato y el cierre de las specs; `comprobar.py reglas` y `docs`, que reglas e ingeniería inversa estén al día.

**Versión**: 13.0.0 | **Aprobada**: 2026-12-15 | **Último cambio**: 2026-12-18
