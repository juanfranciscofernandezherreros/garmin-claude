# Especificación: Separación de backend y frontend

**Carpeta**: `specs/0089-separacion-backend-frontend/`

**Creada**: 2026-12-08

**Estado**: cerrada

**Petición**: refactorizar integralmente garmin-claude para disponer de un backend y un frontend independientes, bien organizados y mantenidos dentro del mismo repositorio (monorepo), conservando la interfaz, las funciones actuales, la privacidad, la compatibilidad operativa y la paridad entre salidas.

## Clarificaciones

### Session 2026-12-08

- Q: ¿Qué alcance debe tener el modo offline? → A: La web funcionará conectada mediante la API; Cordova, Android y Connect IQ funcionarán offline mediante snapshots.
- Q: ¿Qué modelo de acceso debe usar la API local? → A: Solo loopback, validación de host/origen y cabecera local, con el usuario configurado en el entorno y sin login web.
- Q: ¿Debe el backend ser la única autoridad de todos los cálculos deportivos? → A: Sí. El backend calculará; frontend, Android y Connect IQ solo presentarán datos o snapshots calculados.
- Q: La página actual calcula en el navegador y la API del dashboard no entrega esos resultados. ¿Cómo se pasa al frontend nuevo? → A: Por fases. Primero se traslada la página reutilizando los cálculos actuales de `ui/*.js`; después el backend entrega esos resultados y el frontend deja de calcular.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Consultar el dashboard mediante el backend (Prioridad: P1)

La persona abre el dashboard y ve las mismas pestañas, textos, cálculos, notas, comidas, peso, plan, actividades y estado de sincronización que antes de la refactorización. El navegador obtiene los datos por la API versionada y no conoce la base de datos ni las credenciales de Garmin.

**Por qué esta prioridad**: es el camino principal y debe demostrar que la separación no cambia el producto ni los datos.

**Prueba independiente**: levantar el backend y el frontend con datos ficticios o aislados, recorrer las diez pestañas en escritorio y a 375 px y ejecutar las comprobaciones de dashboard, coherencia y navegador.

**Escenarios de aceptación**:

1. **Dado** un backend disponible y datos existentes, **cuando** se abre el frontend, **entonces** se muestran las diez pestañas actuales sin acceso directo a PostgreSQL, Supabase o Garmin Connect.
2. **Dado** un error temporal del backend, **cuando** se recarga el frontend, **entonces** se muestra un error comprensible y no se exponen credenciales, cadenas de conexión ni datos ajenos.
3. **Dado** el mismo conjunto de datos, **cuando** se compara la salida anterior con la nueva, **entonces** los valores y textos de negocio coinciden salvo cambios documentados de presentación.

---

### Historia 2 - Mantener la sincronización y el plan sin alterar su significado (Prioridad: P1)

La persona puede seguir sincronizando Garmin, leyendo y modificando el plan mediante los comandos y scripts actuales, mientras el backend concentra la integración, el acceso a datos y los cálculos compartidos.

**Por qué esta prioridad**: la sincronización y el plan son la fuente de los datos del dashboard y afectan directamente a la preparación deportiva.

**Prueba independiente**: pruebas de integración con Garmin falso, base PostgreSQL local aislada y comprobación de equivalencia de lecturas y escrituras; nunca con datos reales durante CI.

**Escenarios de aceptación**:

1. **Dado** un entorno PostgreSQL local o Supabase configurado, **cuando** se ejecuta una sincronización, **entonces** se conservan las reglas de idempotencia, pausas, filtrado por usuario, errores parciales y protección de borrados.
2. **Dado** un plan válido, **cuando** se consulta o actualiza por la API o por los comandos compatibles, **entonces** se conserva su estructura, historial, validación y única fuente de verdad.
3. **Dado** un fallo de conexión, **cuando** termina la operación, **entonces** se informa sin mostrar la cadena de conexión y no se sustituye información válida por datos incompletos.

---

### Historia 3 - Usar la aplicación móvil y el reloj con el modelo desconectado actual (Prioridad: P1)

La persona puede seguir usando la APK de Cordova, la app nativa de Android y Connect IQ con la misma interfaz y los mismos datos exportados, incluidos los modos sin conexión. Connect IQ continúa sin red ni acceso a Garmin Connect.

**Por qué esta prioridad**: las aplicaciones existentes son salidas de producto y no pueden romperse por separar la aplicación web.

**Prueba independiente**: generar una instantánea con datos de prueba, comprobar la paridad web/Cordova/Android, abrir las apps sin red y ejecutar las comprobaciones de APK, Android y Connect IQ.

**Escenarios de aceptación**:

1. **Dado** un paquete de datos exportado antes de perder la conexión, **cuando** se abre Cordova o Android sin red, **entonces** se puede consultar el contenido disponible y se informa de lo que requiera conexión.
2. **Dado** un paquete de datos para el reloj, **cuando** se usa Connect IQ, **entonces** no se solicitan permisos de red ni se realizan cálculos deportivos distintos.
3. **Dado** una tarjeta presente en la web, **cuando** se compara con Cordova y Android, **entonces** aparece en las salidas equivalentes; la única diferencia admitida es la posición del menú nativo.

---

### Historia 4 - Evolucionar la API sin acoplar la presentación (Prioridad: P2)

Las personas mantenedoras pueden añadir una ruta o integración sin modificar el servidor HTTP manual, mezclar SQL con la presentación ni duplicar reglas de negocio. La API ofrece documentación y contratos comprobables.

**Por qué esta prioridad**: reduce el riesgo de futuras funcionalidades y prepara integraciones MCP sin convertirlas en un requisito de esta spec.

**Prueba independiente**: validar el contrato OpenAPI generado, probar rutas con cliente HTTP y verificar que las dependencias fluyen hacia dentro desde routers a servicios, dominio, repositorios e integraciones.

**Escenarios de aceptación**:

1. **Dado** un cambio en la presentación, **cuando** se ejecutan las pruebas del backend, **entonces** no se requiere importar módulos del frontend.
2. **Dado** un cliente que conoce `/api/v1/`, **cuando** consulta una ruta documentada, **entonces** recibe esquemas, códigos de error y validaciones consistentes.
3. **Dado** que se prepara una futura integración MCP, **cuando** se inspeccionan los límites del sistema, **entonces** existe un punto de integración que no accede directamente a la base ni a la capa de presentación.

### Casos límite

- Backend sin conexión a la base elegida, base vacía, plan incompleto o datos diarios con huecos.
- Garmin no disponible, tokens ausentes, respuesta parcial, actividad cambiada o desaparecida y sincronización concurrente.
- Petición sin autenticación/autorización válida, origen o host no permitido, payload inválido, recurso inexistente y texto por encima del límite.
- Frontend cargado como fichero suelto, API no disponible, caché obsoleta, modo offline, navegador a 375 px y tema oscuro.
- PostgreSQL local y Supabase con las mismas operaciones, sin TLS solo en loopback y con RLS intacto.
- Generación de APK, exportación de Android y datos del reloj con campos nulos, tamaños máximos o versión incompatible.

## Auditoría previa del repositorio

### Inventario y responsabilidades observadas

La auditoría se realizó sobre los 29 ficheros Python, 20 JavaScript, 2 HTML, 2 CSS, 5 SQL, los módulos Kotlin/Compose, Cordova, Connect IQ, lanzadores, documentación, comprobaciones y CI versionados. Se excluyeron `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, artefactos generados y logs por privacidad.

| Área | Situación actual | Decisión prevista |
|---|---|---|
| Servidor | `notas_local.py` usa `http.server`, cachea datos, valida host/origen/cabecera, sirve dashboard/Swagger, opera notas y comidas y lanza sincronización | Trasladar el comportamiento a adaptadores HTTP del backend; mantener un lanzador compatible durante la migración y retirar el servidor manual solo al final |
| Datos Garmin | `datos_bd.py` contiene conexión `pg8000`, selección de usuario, SQL, upserts, lectura agregada, báscula y CLI | Conservar reglas y consultas; separar repositorios, unidad de conexión, transacciones y esquemas; mantener `datos_bd.py` como fachada compatible |
| Plan | `plan_bd.py` contiene conexión, usuario, TLS, montaje, resolución de huecos, validación y CLI | Conservar la única fuente `garmin.plan`; separar repositorio, dominio de resolución y fachada compatible |
| Dashboard | `datos_dashboard.py`, `coach.py` y `build_dashboard.py` combinan lectura, cálculo, plantilla HTML, exportación móvil y reloj | Llevar cálculos y modelos al dominio/servicios del backend; dejar al frontend componentes, páginas, estilos, cliente HTTP y render; mantener generadores como adaptadores de salida |
| Frontend web | `ui/*.js`, CSS y HTML incrustado en `build_dashboard.py`; varias funciones de negocio se ejecutan también en Node/Kotlin | Trasladar a `frontend/`; reducir el cliente a presentación y caché/snapshot offline; eliminar duplicidades progresivamente |
| API documentada | `docs/openapi.json` se mantiene a mano y `notas_local.py` debe coincidir con `RUTAS` | Sustituir por OpenAPI generado desde los contratos; conservar compatibilidad temporal y una comprobación de equivalencia |
| Garmin | `garmin_sync.py`, `garmin_details.py`, `garmin_login.py` y `scripts/entrenamientos/garmin_comun.py` importan `garminconnect`; usan `.garmin_tokens` | Centralizar la integración en backend; conservar scripts de uso local como fachadas, sin mover credenciales ni permitir escrituras sin confirmación |
| Móvil | Cordova usa el HTML generado; Android lee `assets/datos.json` y replica tarjetas; `android/paridad.json` gobierna la cobertura | Mantener ambos productos y generar snapshots versionados desde el mismo contrato; no forzar acceso online en Android/Cordova |
| Reloj | Connect IQ lee JSON generado, no calcula el plan, no usa red y tiene permisos vacíos | Mantener independiente, sin HTTP ni red; consumir únicamente el snapshot reducido |
| Comprobaciones | `comprobar.py` cubre plan, coherencia, navegador, docs, servidor, APK, Android, Connect IQ, specs, Git y la matriz CI | Adaptar las comprobaciones a la nueva topología y conservar las anteriores como puertas de regresión |
| Automatización | `.github/workflows/ci.yml` ejecuta Python 3.14, Node 22, dependencias fijadas y `comprobar.py ci`; los `.bat` y scripts coordinan sincronización/generación | Mantener comandos y códigos de salida; añadir pruebas de backend, contrato y frontend sin introducir Docker obligatorio |

### Dependencias, acoplamientos y puntos de riesgo

- `notas_local.py` importa directamente `build_dashboard`, `datos_dashboard` y `plan_bd`, y ejecuta procesos externos; es el mayor acoplamiento entre HTTP, negocio, persistencia y operaciones.
- `build_dashboard.py` incrusta HTML, CSS y JavaScript, genera `apk/www/index.html`, exporta `android/.../datos.json` y escribe los JSON de Connect IQ; cambiarlo sin una capa de compatibilidad rompe varias salidas.
- `datos_dashboard.py` lee `datos_bd.leer_todo()` y `plan_bd.leer()`, mientras `coach.py` recibe estructuras ya agregadas; sus contratos deben convertirse en modelos explícitos.
- La lógica deportiva está repartida entre `coach.py`, `ui/plan.js`, `ui/agenda.js`, `ui/forma.js`, `ui/salud.js`, `ui/actividad.js`, `ui/nutricion.js`, `ui/peso.js` y equivalentes Kotlin. La migración debe decidir una fuente por cálculo y probar equivalencia antes de borrar copias.
- `garmin_sync.py` combina planificación incremental, llamadas Garmin, pausas, tolerancia a fallos, borrados opcionales y persistencia. La API no debe permitir que un payload HTTP modifique los argumentos protegidos de sincronización.
- PostgreSQL local y Supabase comparten el esquema `garmin`; la conexión, TLS, usuario actual, RLS, upserts e historial son límites de seguridad, no detalles intercambiables.
- El OpenAPI actual describe `/api/datos`, notas, comidas, sincronización y Swagger sin prefijo de versión; la compatibilidad deberá cubrir las rutas actuales y publicar las nuevas bajo `/api/v1/`.
- No se detectó una carpeta `backend/` ni `frontend/`; tampoco se detectó una prueba formal de contrato HTTP separada de `comprobar.py` y de las comprobaciones del navegador.

### Mapa de conservación, traslado, división, sustitución y retirada

| Elementos | Acción | Motivo y condición |
|---|---|---|
| `datos_bd.py`, `plan_bd.py` | Trasladar su lógica y conservar fachadas CLI | Reutilizar consultas y compatibilidad; las fachadas se retiran solo cuando los comandos equivalentes estén verificados |
| `garmin_sync.py`, `garmin_details.py` | Dividir en casos de uso, servicios e integración Garmin; conservar entradas CLI | Aislar Garmin, transacciones, reintentos y política de borrado |
| `garmin_login.py` | Mantener como comando/adaptador de credenciales | No convertir el login interactivo en endpoint ni almacenar contraseñas |
| `datos_dashboard.py`, `coach.py` | Trasladar a dominio y servicios de consulta | Una fuente para agregados y cálculos; conservar nombres públicos mientras existan consumidores |
| `notas_local.py` | Dividir en servidor, routers, errores, seguridad y servicios; dejar lanzador compatible | El servidor manual actual no debe seguir siendo el centro de negocio |
| `docs/openapi.json`, `RUTAS` | Sustituir por contrato generado y comprobación de compatibilidad | Evitar divergencia entre documentación y rutas reales |
| `build_dashboard.py` | Dividir generador, plantillas, exportadores y adaptador de compatibilidad | Mantener generación offline y las salidas móviles durante la transición |
| `ui/*.js`, `ui/mobile.*` | Trasladar a `frontend/` por componentes/páginas/estilos/utilidades/cliente HTTP | Mantener comportamiento visual y eliminar acceso a datos internos |
| Kotlin y `android/paridad.json` | Conservar como cliente offline y adaptar el contrato de snapshot | No crear una segunda fuente de cálculos ni añadir red |
| `apk/` | Conservar y hacer que empaquete la distribución del frontend | Cordova debe seguir siendo el mismo frontend offline |
| `connectiq/` | Conservar sin red ni acceso al backend | El reloj solo recibe snapshots reducidos |
| `serve.py`, scripts `.bat`, `dashboard_al_dia.py` | Conservar/adaptar como compatibilidad operativa | Los comandos actuales siguen funcionando durante cada fase |
| Código duplicado, rutas antiguas y servidor manual | Eliminar solo tras equivalencia, migración y rollback verificados | La eliminación prematura haría irreversible la migración |

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE organizarse como un monorepo con directorios independientes `backend/` y `frontend/`, además de conservar separados `apk/`, `android/` y `connectiq/`.
- **FR-002**: El backend DEBE exponer una API REST versionada bajo `/api/v1/` para datos del dashboard, notas, comidas, plan, sincronización y los recursos que sustituyan las rutas actuales.
- **FR-003**: El backend DEBE validar entradas y salidas con esquemas explícitos, producir documentación OpenAPI/Swagger coherente con las rutas reales y devolver errores centralizados sin secretos. Su acceso web será local, sin login web, limitado a loopback, host/origen permitido y cabecera local.
- **FR-004**: El backend DEBE separar routers, servicios de aplicación, dominio, repositorios, esquemas, configuración, errores e integraciones, sin dependencias de componentes de presentación.
- **FR-005**: El backend DEBE reutilizar `garminconnect` y `pg8000`, admitir PostgreSQL local y Supabase mediante la configuración existente y conservar TLS, loopback, selección de usuario, RLS, upserts e historial.
- **FR-006**: La sincronización DEBE estar centralizada, ser idempotente, mantener pausas, tolerar errores parciales según las reglas actuales y no permitir escrituras en Garmin sin confirmación explícita.
- **FR-007**: El backend DEBE ser la única autoridad de cada cálculo deportivo y agregado, incluyendo plan, agenda, forma, recuperación, nutrición, peso, actividad y resumen. El frontend, Android y Connect IQ solo DEBEN presentar esos resultados o snapshots derivados, sin recalcularlos. De forma transitoria, el frontend web PUEDE usar los cálculos existentes de `ui/*.js`, sin copiarlos ni añadir otros, hasta que la API entregue sus resultados; la spec NO se cierra mientras quede alguno, salvo la comparación de dos actividades en la página sin conexión y la APK.
- **FR-008**: El frontend DEBE vivir en `frontend/` y separar componentes, páginas, estilos, utilidades, modelos de vista y cliente HTTP; no DEBE importar módulos de base de datos ni de Garmin.
- **FR-009**: En modo conectado, el frontend DEBE consumir datos exclusivamente por la API; no DEBE abrir conexiones PostgreSQL/Supabase ni conocer credenciales o tokens.
- **FR-010**: El frontend DEBE conservar las diez pestañas actuales, el tema claro/oscuro, el uso en escritorio y a 375 px, los límites de idioma/formato y las interacciones actuales, salvo cambios aprobados expresamente.
- **FR-011**: La web DEBE funcionar en modo conectado consumiendo la API; Cordova y Android DEBEN conservar paridad funcional y visual y funcionar offline mediante una instantánea previamente generada; Connect IQ DEBE usar su snapshot reducido. Ninguna salida offline tendrá acceso directo a la base.
- **FR-012**: Connect IQ DEBE seguir independiente, sin red, permisos de red ni acceso a la API; solo podrá consumir los JSON reducidos generados por el mismo contrato de datos.
- **FR-013**: Los comandos, lanzadores y scripts actuales DEBEN seguir siendo utilizables durante y al finalizar la migración, con mensajes y códigos de salida compatibles o documentadamente equivalentes.
- **FR-014**: La migración DEBE ofrecer una ruta progresiva y reversible: caracterización, backend paralelo, adaptación del frontend, adaptación móvil, cambio de lanzadores y retirada posterior de duplicidades.
- **FR-015**: DEBE haber pruebas unitarias de dominio, integración de repositorios e integraciones, contratos HTTP, regresión visual/funcional y comprobaciones de privacidad, Git y CI.
- **FR-016**: La CI DEBE ejecutar las comprobaciones existentes y las nuevas sin pedir credenciales, datos reales, sincronización ni Docker obligatorio.
- **FR-017**: La refactorización NO DEBE cambiar el plan deportivo, los objetivos, las fechas, los ritmos, los datos existentes ni la política de privacidad; cualquier diferencia detectada debe bloquear la retirada del camino anterior.
- **FR-018**: El diseño DEBE dejar un límite estable para futuras integraciones MCP sin implementarlas ni acoplarlas al frontend o a los repositorios.

### Requisitos no funcionales

- **NFR-001**: El backend DEBE ejecutarse con Python 3.14 y FastAPI, con configuración centralizada y gestión de errores consistente.
- **NFR-002**: La API DEBE ser compatible con PostgreSQL 19 local en loopback y Supabase, sin mostrar cadenas de conexión ni identificadores personales en respuestas, logs, specs o CI.
- **NFR-003**: La separación DEBE evitar dependencias circulares y permitir probar dominio y servicios sin servidor, navegador, Garmin o base reales.
- **NFR-004**: Las respuestas conectadas DEBEN mantener el contrato de datos necesario para las diez pestañas y las exportaciones offline, con versionado de esquema cuando cambie.
- **NFR-005**: La migración DEBE poder deshacerse por fases dejando operativos los comandos y el servidor anterior hasta que exista una equivalencia comprobada.

### Datos implicados

- Datos diarios, actividades y detalles, métricas, recuperación, peso, báscula, cargas de sincronización, notas, comidas, usuarios/roles y plan/historial del esquema `garmin`.
- Datos de vista agregados para Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso.
- Snapshots para Cordova, Android y Connect IQ; no son una nueva fuente de verdad y no contienen credenciales ni más datos de los estrictamente necesarios.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Las diez pestañas actuales completan una navegación de regresión en escritorio y a 375 px, en claro y oscuro, sin errores de consola ni scroll horizontal.
- **SC-002**: El 100 % de las rutas públicas del contrato versionado coincide con la documentación generada y tiene pruebas de éxito, validación y error.
- **SC-003**: Las operaciones equivalentes sobre PostgreSQL local y Supabase producen los mismos agregados y no cambian el plan ni los datos existentes.
- **SC-004**: La comparación de una instantánea anterior y una nueva no encuentra diferencias no justificadas en cálculos, textos de negocio, orden de tarjetas o paridad de salidas.
- **SC-005**: La sincronización conserva idempotencia, reintentos y protección de borrado en pruebas repetidas, sin duplicados ni escrituras no autorizadas en Garmin.
- **SC-006**: Las pruebas unitarias, integración, contratos, regresión, privacidad, Git y CI quedan en estado OK u OMITIDA con motivo explícito; ninguna prueba no ejecutada se presenta como superada.
- **SC-007**: Los comandos de arranque, regeneración, sincronización, comprobación, empaquetado Cordova, compilación Android y generación de Connect IQ siguen siendo utilizables con la documentación actualizada.
- **SC-008**: Una caída del backend o de la conexión muestra un estado comprensible y conserva el último snapshot offline disponible sin revelar secretos.
- **SC-009**: La migración puede detenerse después de cada fase y volver al camino anterior sin modificar el plan ni los datos existentes.
- **SC-010**: La estructura resultante permite añadir una ruta o integración sin editar componentes de presentación ni duplicar un cálculo existente.
- **SC-011**: En el entorno local de referencia, `GET /api/v1/health` responde por debajo de 100 ms y `GET /api/v1/dashboard` por debajo de 2 segundos con fixtures; una regresión superior al 20 % bloquea la retirada de la arquitectura anterior.

## Aportación indirecta a la media maratón

La refactorización no cambia la planificación deportiva, el objetivo, los ritmos, las sesiones ni los datos. Su aportación indirecta es operativa: reduce el riesgo de que una actualización del dashboard, una app móvil o una integración rompa la lectura del plan; hace más verificables los cálculos de carga, recuperación, volumen y cumplimiento; y permite detectar antes contradicciones entre pestañas y salidas. Eso mejora la fiabilidad con la que se consulta y revisa la preparación de la media maratón, sin convertir la arquitectura en una decisión de entrenamiento.

## Supuestos

- La primera fase mantiene el servidor y los comandos actuales como compatibilidad; no se exige un corte único.
- La API no tendrá login web en esta refactorización: reutilizará loopback, host/origen, cabecera local y usuario configurado en el entorno; no se publicará la base directamente.
- La web usa la API en modo conectado; Cordova, Android y Connect IQ usan snapshots generados en modo offline y no representan sincronización en tiempo real.
- FastAPI, Pydantic y Swagger son restricciones solicitadas y se concretarán en el plan técnico, no en esta spec como diseño exhaustivo de módulos.
- No se introduce Docker, microservicios, un proveedor de identidad externo ni una modificación del esquema de datos salvo que una spec posterior lo apruebe.

## Datos sensibles *(obligatorio)*

- Se manejan datos de salud, peso, entrenamiento, notas y comidas, además de credenciales de sesión de Garmin y cadenas de conexión. No se copiarán valores concretos a specs, logs, commits, snapshots versionados ni servicios externos.
- `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs y artefactos generados con datos permanecen fuera de Git. La API nunca devuelve credenciales y toda lectura/escritura nueva filtra por el usuario actual.
- La sincronización mantiene la prohibición de escribir en Garmin salvo confirmación explícita; las pruebas usan datos ficticios, dobles o bases aisladas.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Autenticación multiusuario de internet y despliegue público | No solicitado; el uso actual es local | baja | pendiente |
| P2 | Implementación concreta de servidores MCP y herramientas MCP | Preparación solicitada, implementación no solicitada | media | pendiente |
| P3 | Docker, Kubernetes o microservicios | Expresamente fuera de requisitos obligatorios | baja | descartado (no es requisito de esta refactorización) |
| P4 | Rediseño visual o cambio del plan deportivo | Fuera del objetivo de separación | baja | descartado (se conserva la interfaz y el plan) |
| P5 | Nuevas pantallas o funciones de Connect IQ | Fuera del alcance; debe seguir independiente | baja | pendiente |
| P6 | En la predicción de carrera, si falta el tiempo actual de una distancia, la diferencia se calcula como si fuera 0 (`predDatos` de `ui/forma.js` y su traslado) | Visto en T015; se conserva igual porque el traslado no cambia la lógica | media | pendiente |
| P7 | La pestaña Plan no se pinta si el plan no tiene una carrera cuyo nombre empiece por «Media» (`renderPl`) | Visto en T020 con un plan inventado; ya pasaba antes del traslado | baja | pendiente |
| P8 | Comparar los agregados de PostgreSQL local y Supabase (SC-003) | Cierre: no se usan bases ni datos reales en la implementación | media | pendiente |
| P9 | Ejecutar CI en GitHub (SC-006). El fallo local de `core.hooksPath` en la copia de trabajo quedó resuelto el 2026-12-08 | Cierre | media | pendiente |
| P10 | Medir con datos reales el tiempo y el tamaño de la página, que ahora lleva las vistas dentro | T058 y T054 solo miden con datos inventados | media | pendiente |
| P11 | Compilar la APK de Cordova y la app del reloj y completar SC-007 (era T040) | El propietario la saca de la spec; no hay SDK de Connect IQ en este equipo | media | pendiente |
| P12 | Retirar `docs/openapi.json`, las rutas manuales de `notas_local.py` y la duplicidad de cálculos de `ui/*.js` (era T043; SC-010) | El propietario la saca de la spec; antes hay que usar el camino nuevo con datos reales | media | pendiente |
| P13 | Regenerar con los datos reales, `comprobar.py plan` y `coherencia`, y revisar las diez pestañas (resto de T052) | Solo puede hacerse en la carpeta principal tras el «pásalo» | alta | pendiente |

## Registro de cambios de la spec

- 2026-12-08 — creada en estado `borrador` tras auditoría del repositorio; rama `refactor/0089-separacion-backend-frontend`.
- 2026-12-08 — el propietario aprueba la spec al solicitar la ejecución de `$speckit-plan`.
- 2026-12-08 — el propietario aprueba el plan al solicitar la ejecución de `$speckit-tasks`.
- 2026-12-08 — implementación en curso con Claude Code; T001–T015 verificadas. Nuevo pendiente P6.
- 2026-12-08 — el propietario elige trasladar el frontend por fases (Clarificaciones y FR-007; tareas T019–T021 y T056–T058). Cambio de spec y plan pendiente de su aprobación; T019–T021 no empiezan antes.
- 2026-12-08 — el propietario aprueba el cambio de spec y plan del traslado por fases.
- 2026-12-08 — preparada la propuesta de T056 (vistas calculadas y tres decisiones) en `contracts/api-v1.md` e `implementation-decisions.md` §5; pendiente de aprobación del propietario. T057 no empieza antes.
- 2026-12-08 — el propietario aprueba la propuesta de T056 con las tres opciones recomendadas (FR-007 con la excepción de comparar sin conexión; `implementation-decisions.md` §5, §6 y §9).
- 2026-12-08 — pendiente de confirmar por el propietario: `avisoComparar` (aviso de la lista al elegir qué comparar) se queda en el frontend como parte de la selección, en vez de venir en `/api/v1/comparacion`.
- 2026-12-08 — el propietario confirma que `avisoComparar` se queda en el frontend; T058 implementada y verificada con datos inventados.
- 2026-12-08 — documentación, registro, vuelta atrás y rendimiento (T048–T050, T053, T054); quedan T040, T043, T051, T052 y T055. La spec sigue en curso.
- 2026-12-08 — el propietario saca T040 y T043 a pendientes (P11 y P12) y deja la revisión con datos reales para después del paso a `main` (P13). Verificado solo con datos inventados; sin auditoría independiente todavía.
- 2026-12-08 — cerrada.
- 2026-12-08 — el propietario pide la auditoría independiente: la spec vuelve a «en curso» hasta que se apruebe (T055).
- 2026-12-08 — auditoría independiente de Codex sobre 743d6b1: «APROBADA CON OBSERVACIONES» (A-001 y A-002, `audit.md`). Repetidas las comprobaciones que no completó: `comprobar.py ci` 18/18 obligatorias en OK y regresión sin conexión en OK.
- 2026-12-08 — cerrada (T055). Falta la verificación corta del commit de cierre.
- 2026-12-09 — la spec 0095 sustituye parcialmente su decisión de distribuir una página sin conexión (snapshot incrustado, `montaje.py pagina`, `frontend/data/snapshot`) y de mantener `ui/*.js` para la app nativa; el resto, sin cambios.
