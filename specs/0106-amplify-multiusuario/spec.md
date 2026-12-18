# Especificación: Acceso público multiusuario en Amplify sin costes fijos

**Carpeta**: `specs/0106-amplify-multiusuario/`

**Creada**: 2026-12-17

**Estado**: cerrada

**Petición**: permitir que cualquier persona pueda registrarse e iniciar sesión en la aplicación de Amplify, que cada cuenta nueva empiece sin actividades, conservar el panel actual y priorizar el coste de 0 €/mes. El propietario ha aprobado expresamente adaptar la constitución a este modelo; la spec ha sido aprobada para iniciar planificación; el plan cuenta también con aprobación expresa del propietario.

**Aportación a la media**: indirecta; cada corredor podrá consultar y organizar sus propios rodajes, tiradas, cuestas y recuperación hacia su objetivo. No modifica objetivos, ritmos, peso ni sesiones de ningún usuario.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Alta y gestión de acceso (Prioridad: P1)

Una persona puede crear una cuenta, verificar el correo, entrar, salir y recuperar la contraseña sin necesitar ayuda del propietario. La cuenta y el panel no se confunden con los de nadie más.

**Por qué esta prioridad**: habilita la aplicación pública sin compartir cuentas ni contraseñas.

**Prueba independiente**: registrar dos cuentas sintéticas, verificar sus correos con un doble del proveedor, iniciar y cerrar sesión y recuperar el acceso; conservar la sesión del propietario con un tercer usuario sintético.

**Escenarios de aceptación**:

1. **Dado** un visitante nuevo, **cuando** completa el registro y confirma su correo, **entonces** tiene una cuenta propia y puede acceder al panel.
2. **Dado** un visitante sin correo verificado, **cuando** intenta acceder a datos protegidos, **entonces** no los recibe y puede solicitar una nueva verificación dentro de los límites establecidos.
3. **Dado** un usuario que cierra sesión o recupera su contraseña, **cuando** usa una sesión invalidada, **entonces** no puede leer ni escribir datos.
4. **Dado** un registro ya realizado, **cuando** se repite la petición o se confirma dos veces, **entonces** no se duplica el perfil ni se conceden permisos adicionales.

---

### Historia 2 - Panel personal vacío y aislamiento completo (Prioridad: P1)

El nuevo usuario ve el mismo producto, en español, con estados vacíos útiles y sin datos del propietario. Puede configurar su propio perfil y planificación y usar las funciones autorizadas, aunque no tenga Garmin conectado.

**Por qué esta prioridad**: el registro abierto solo es aceptable si los datos de salud siguen siendo privados.

**Prueba independiente**: crear dos usuarios y un propietario sintéticos con datos deliberadamente distintos, alternar sus sesiones, solicitar los mismos recursos y comprobar el contenido de cada respuesta y almacenamiento.

**Escenarios de aceptación**:

1. **Dado** un alta nueva, **cuando** abre las pestañas del panel, **entonces** tiene cero actividades, ningún plan, ningún pesaje, ninguna nota, ninguna comida, ningún entrenamiento importado ni una conexión a Garmin; se muestra la ausencia de información sin inventar métricas ni utilizar valores del propietario.
2. **Dado** dos usuarios con datos, **cuando** uno solicita, modifica o elimina un identificador ajeno o intenta imponer otra identidad, **entonces** se deniega sin revelar si dicho recurso existe y no se modifica ningún dato ajeno.
3. **Dado** un usuario que cierra sesión y otro que entra en el mismo dispositivo, **cuando** se abre el panel, **entonces** no se reutilizan datos, marcas de caché ni estados privados de la sesión anterior.
4. **Dado** el propietario, **cuando** entra con su cuenta tras una migración ensayada, **entonces** conserva sus datos, su planificación y las funciones previas autorizadas, sin reasignaciones ni duplicaciones.

---

### Historia 3 - Integraciones y funciones privilegiadas (Prioridad: P1)

El propietario conserva su sincronización con Garmin, las escrituras autorizadas, la interpretación de PDF y el conector MCP privado. Los demás usuarios no pueden usar sus credenciales, su cuota de IA ni su token personal.

**Por qué esta prioridad**: evita que un alta pública desencadene acciones sobre cuentas ajenas o genere consumo no autorizado.

**Prueba independiente**: con dobles de Garmin, IA y MCP, recorrer todas las operaciones sensibles con cada rol, verificando los efectos de las autorizadas y que las denegadas no invocan servicios externos.

**Escenarios de aceptación**:

1. **Dado** un usuario ordinario sin integración habilitada, **cuando** intenta sincronizar, publicar un entrenamiento, interpretar un PDF con la clave del propietario o usar el MCP privado, **entonces** la operación no se ejecuta y se explica de forma neutra su indisponibilidad.
2. **Dado** el propietario autenticado, **cuando** realiza una operación previamente autorizada, **entonces** mantiene las confirmaciones, idempotencia y límites de la funcionalidad existente.
3. **Dado** un cliente con token MCP válido del propietario, **cuando** consulta una herramienta de lectura, **entonces** solo obtiene el ámbito del propietario y no puede modificar recursos ni elegir otra identidad.

---

### Historia 4 - Uso gratuito controlado (Prioridad: P1)

El propietario puede ofrecer una primera versión a usuarios públicos sin contratar planes de pago. Si no es posible demostrar un despliegue dentro de las condiciones de coste aceptadas, la apertura pública queda deshabilitada.

**Por qué esta prioridad**: el coste cero es condición expresa del propietario, no un objetivo opcional.

**Prueba independiente**: simular agotamiento de cuotas, indisponibilidad del servicio y ráfagas de peticiones; revisar los costes y límites de todos los servicios utilizados antes de habilitar registros reales.

**Escenarios de aceptación**:

1. **Dado** que queda margen gratuito y la apertura está autorizada, **cuando** se realiza un uso normal, **entonces** no se contratan planes, complementos ni capacidad de pago.
2. **Dado** que se alcanza el umbral preventivo o no se puede conocer el consumo de un servicio facturable, **cuando** se solicita una operación que podría incrementar ese gasto, **entonces** se rechaza o aplaza sin invocarlo y se informa al usuario sin mostrar detalles internos.
3. **Dado** que la capacidad gratuita es insuficiente o no permite un límite de gasto compatible con la decisión del propietario, **cuando** se prepara el despliegue público, **entonces** no se habilita hasta que el propietario apruebe una alternativa explícita.

---

### Historia 5 - Control de los datos propios (Prioridad: P2)

Cada usuario puede acceder a su perfil, exportar su información y solicitar y confirmar la eliminación de su cuenta y sus datos; recibe información comprensible sobre finalidad, conservación, contacto y limitaciones.

**Por qué esta prioridad**: la aplicación pasa de uso personal a tratar datos de terceros.

**Prueba independiente**: exportar y eliminar una cuenta sintética, comprobar que el contenido es exclusivamente suyo y que el propietario y otro usuario conservan sus datos.

**Escenarios de aceptación**:

1. **Dado** un usuario autenticado, **cuando** confirma la exportación, **entonces** obtiene únicamente sus propios datos en un formato legible y reutilizable.
2. **Dado** un usuario que confirma la eliminación tras verificar nuevamente su identidad, **cuando** termina el proceso, **entonces** la cuenta no puede volver a acceder y sus datos se eliminan conforme a la política de conservación aprobada, sin afectar a los demás.
3. **Dado** un usuario que no acepta el tratamiento de los datos de salud, **cuando** rechaza ese tratamiento o retira su consentimiento cuando proceda, **entonces** no se recogen nuevos datos de salud y se ofrecen los mecanismos de gestión de los existentes.

### Casos límite

- Correo duplicado, enlace de verificación caducado, sesión expirada, cambio de contraseña, alta interrumpida, peticiones simultáneas y cuentas no verificadas.
- Identidad ausente, desconocida o falsificada; intento de elegir propietario o administrador en los datos enviados; identificación externa repetida entre usuarios.
- Panel sin plan, actividades, recuperaciones, objetivos, peso ni datos nutricionales; no presentar ceros como mediciones reales ni generar consejos a partir de datos ajenos.
- Solicitudes directas a todas las interfaces de datos, no solo a las pantallas; conexiones o ejecuciones reutilizadas, invalidación de caché y errores entre dos cuentas.
- Servicio de autenticación o datos pausado o indisponible; cuota agotada, tráfico abusivo y recuperación sin escalar automáticamente el plan.
- Eliminación interrumpida o repetida y restauración desde una copia: no recuperar una cuenta borrada sin el procedimiento y autorización definidos.
- Navegador móvil a 375 px, tema claro y oscuro; la aplicación de Capacitor se mantiene como trabajo coordinado de 0105, no se duplica aquí.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La web DEBE ofrecer alta pública mediante correo y contraseña, verificación previa al acceso, inicio y cierre de sesión y recuperación de contraseña cuando se autorice abrir el registro.
- **FR-002**: Cada identidad verificada DEBE asociarse a un único usuario interno, de forma segura e idempotente, sin incorporar datos ni privilegios preexistentes.
- **FR-003**: El sistema DEBE obtener la identidad y los permisos de la sesión validada, nunca de un identificador, rol o correo que el cliente pueda elegir. Ante ausencia o ambigüedad, DEBE denegar el acceso sin recurrir al propietario.
- **FR-004**: Todas las lecturas, escrituras, eliminaciones, exportaciones, consultas indirectas y operaciones sobre recursos DEBEN aplicar el aislamiento del usuario también en la capa de datos; un usuario anónimo NO DEBE acceder a datos protegidos.
- **FR-005**: El sistema DEBE impedir mezclar datos, cachés, marcas de respuesta, conexiones reutilizadas, estados de sesión, ejecuciones concurrentes y claves de idempotencia de distintos usuarios.
- **FR-006**: Un usuario nuevo DEBE empezar sin actividades, plan, mediciones, notas, comidas, seguimiento, entrenamientos ni vínculos con Garmin, y ver estados vacíos accesibles en todas las pestañas.
- **FR-007**: El usuario DEBE poder gestionar su propio perfil, datos y planificación con las funcionalidades compatibles ya existentes y sin heredar objetivos ni planes por defecto del propietario.
- **FR-008**: Las operaciones con las credenciales de Garmin, clave de IA y token MCP del propietario DEBEN mantenerse exclusivamente en su ámbito, con defensa en todas las capas, sin ampliar las autorizaciones anteriores.
- **FR-009**: La conexión individual con Garmin de terceros NO DEBE habilitarse hasta aprobar una integración específica, compatible con sus condiciones, privacidad y coste. No se solicitan ni almacenan contraseñas de Garmin de los nuevos usuarios.
- **FR-010**: La migración DEBE conservar la identidad, datos, historial, relaciones, permisos y comportamiento previo del propietario; requerirá un ensayo sintético, comprobaciones de integridad, plan de reversión y autorización antes de tocar datos reales.
- **FR-011**: El modo local DEBE seguir funcionando con el usuario configurado inequívocamente y sin exponer la API local; el modo público no puede utilizar un usuario ambiental como identidad de una petición.
- **FR-012**: El sistema DEBE contar con defensas de sesión y origen, validación de entradas, caducidad y revocación, protección frente a abuso, respuestas genéricas para datos ajenos y registros sanitizados. No se exponen credenciales, payloads privados ni mensajes internos.
- **FR-013**: El usuario DEBE poder exportar y eliminar su propia cuenta/datos previa confirmación y reautenticación; el proceso DEBE ser comprobable, idempotente y respetar los plazos y las copias de seguridad definidos antes de la apertura.
- **FR-014**: Antes de solicitar datos de salud DEBEN quedar aprobados los avisos de privacidad, la base aplicable del tratamiento, la información de derechos, el procedimiento de conservación y borrado y las decisiones de consentimiento necesarias, sin trasladar la excepción de MCP del propietario a terceros.
- **FR-015**: La plataforma DEBE seguir en Amplify Basic con la base y autenticación incluidas, sin crear recursos de pago, ni activar excedentes, ni cambiar a Pro automáticamente. El coste total de la solución es objetivo de 0 €/mes, incluyendo servicios ya existentes.
- **FR-016**: Antes de abrir el registro DEBEN evaluarse las cuotas y facturación de todas las dependencias, fijarse límites conservadores y disponer de un cierre de altas y operaciones facturables; las alertas de gasto no sustituyen los límites técnicos. Si no se puede cumplir el coste exigido, se mantiene cerrado y se consulta al propietario.
- **FR-017**: La versión pública DEBE superar pruebas de no regresión, aislamiento de datos, intentos de escalada, acceso directo a datos, concurrencia, migración y capacidad con usuarios sintéticos. Se requiere auditoría independiente del commit candidato antes de solicitar el despliegue.
- **FR-018**: La web DEBE mantener una única interfaz conectada y la compatibilidad con el cliente móvil de 0105 cuando sea aprobado, sin duplicar la API, mecanismos de identidad ni datos; la generación y distribución de aplicaciones no se realiza en esta spec.

### Datos implicados *(si el cambio toca datos)*

- Identidad de acceso verificada, perfil interno y relación única entre ambas; permisos de propietario y de usuario ordinario.
- Todos los datos de deporte y salud del panel, incluidas actividades y detalles, recuperación, cargas, métricas, plan e historial, notas, comidas, báscula, peso, seguimiento, importaciones y publicaciones de entrenamientos; sus relaciones y claves deben conservar su ámbito de usuario.
- Sesiones, revocaciones, confirmaciones, límites operativos, solicitudes de exportación/eliminación y registros de control sin incluir datos sensibles innecesarios.
- Credenciales y servicios de integración existentes del propietario: no se copian, no se migran a usuarios nuevos y no se exponen.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Dos altas sintéticas verificadas pueden completar registro, acceso, cierre y recuperación; las no verificadas y las sesiones revocadas no obtienen datos protegidos; el registro repetido genera un solo perfil por identidad.
- **SC-002**: El panel de una cuenta nueva presenta todas sus secciones sin datos heredados, incluyendo cero actividades, ni respuestas de error por la falta de plan.
- **SC-003**: El 100 % de operaciones de usuario inventariadas se somete a la matriz propietario/usuario A/usuario B/anónimo; cero lecturas, modificaciones o revelaciones cruzadas, incluidas las solicitudes directas y las claves de recurso coincidentes.
- **SC-004**: Alternar A/B/propietario en el mismo cliente y en ejecuciones reutilizadas, incluyendo solicitudes concurrentes y marcas de caché previas, produce cero datos cruzados en una batería reproducible.
- **SC-005**: La migración y reversión ensayadas sobre bases sintéticas preservan todos los registros, sus relaciones y la identidad del propietario; no duplican ni reasignan filas.
- **SC-006**: Todos los intentos de usuarios ordinarios de acceder a secretos, operaciones Garmin o de IA reservadas y MCP del propietario son denegados antes de llamar a esas integraciones; las pruebas del propietario conservan los contratos existentes.
- **SC-007**: Las pruebas de presupuesto y carga evidencian que los umbrales preventivos rechazan las operaciones controladas antes de invocar servicios facturables. El registro queda cerrado si no existe un modelo de coste compatible con 0 €/mes; ninguna prueba activa ofertas de pago.
- **SC-008**: La exportación y eliminación de un usuario sintético no incluyen ni modifican datos de otro; no es posible entrar con sus sesiones revocadas tras el borrado.
- **SC-009**: Las pantallas de registro, login, perfil, panel vacío y gestión de cuenta son utilizables en escritorio y a 375 px, en ambos temas, sin desplazamiento horizontal ni errores en consola y con navegación de teclado.
- **SC-010**: La CI obligatoria, pruebas unitarias, de integración, contratos, seguridad y regresión aplicables quedan en OK; la auditoría independiente del candidato no tiene bloqueos y el propietario autoriza de forma separada la apertura pública.

## Supuestos

- Se mantiene el repositorio privado; «pública» significa que cualquier persona puede registrarse en el servicio autorizado, no que el código o los datos sean públicos.
- Se reutiliza el despliegue de Amplify Gen 3, su autenticación y PostgreSQL incluidos en Basic, la interfaz y el backend existentes; no se contrata otra base, otro proveedor de login ni un servidor adicional. Las decisiones técnicas concretas se resolverán en el plan.
- Se comienza con un piloto limitado y apagado por defecto. El número de altas, límites de carga, espacio, caducidades y dimensionamiento se fijarán con datos sintéticos y cuotas vigentes en el plan. Ninguna alerta por sí sola demuestra gasto cero.
- Se preserva la integración personal actual del propietario; para terceros, ausencia de datos Garmin y funciones dependientes mientras no exista una integración aprobada. La planificación propia y funciones no privilegiadas serán utilizables sin reloj.
- El despliegue móvil, firma, pruebas en dispositivo y eventual publicación en tiendas corresponden a 0105 y sus propias aprobaciones; 0106 define la compatibilidad de identidad con el servicio web.
- La revisión de privacidad y los textos para el público no constituyen una declaración de cumplimiento legal ya acreditado; deberán aprobarse antes de poner a disposición de terceros el servicio.

## Datos sensibles *(obligatorio)*

- Se tratarán datos de salud y de entrenamiento, identidad y sesiones de terceros. No van a git, a documentación, a registros, a pruebas con datos reales ni a servicios externos no autorizados.
- La política se mantiene cerrada por defecto, con mínimo privilegio y aislamiento por usuario, sin ampliar la excepción personal de MCP ni de IA a terceros. Los secretos del propietario siguen siendo exclusivos de sus operaciones autorizadas.
- No se abre acceso al esquema privado ni se da al cliente acceso directo a datos de otros usuarios; las rutas públicas de autenticación no habilitan lecturas de salud.
- No se conecta a Garmin, a PostgreSQL de producción, a la consola de facturación ni se despliega infraestructura durante la preparación del borrador.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Integración Garmin individual de terceros, sin contraseñas compartidas; validar condiciones, autorización y costes | FR-009 | alta | pendiente |
| P2 | Distribución Android/iOS, firma, tiendas, aceptación en dispositivo y compatibilidad móvil definitiva | 0105; FR-018 | alta | pendiente |
| P3 | MCP personal por corredor e IA con autorización y coste individuales | FR-008 | media | pendiente |
| P4 | Publicación sin límite de capacidad o continuidad garantizada en un plan de pago | FR-015/016 | baja | pendiente |
| P5 | `POST /api/v1/recalculo` en la nube: decidir si pasa a «solo desde el PC» (hoy permitido a la propietaria, denegado al resto) | T038 | media | pendiente |
| P6 | Vistas parciales con actividades y sin plan (hoy, panel vacío con el estado) y Peso/Seguimiento usables por una cuenta nueva sin plan | T027, T033 | media | hecho (commit 5c8b7d0, a petición del propietario) |
| P10 | Volver a cerrar las altas antes de integrar: `disableSignUp: true` en `amplify.jsonc` y una migración que cierre `admision_cuenta` (la `20261217220000_altas_preview.sql` solo abre en una base sin propietario, el preview; en producción no cambia nada) | prueba del registro | alta | descartado: el propietario decide el 18/12 dejar el registro abierto por defecto (`20261218080000_altas_abiertas.sql`) |
| P11 | Volver a exigir 12 caracteres de contraseña (research D01) al terminar las pruebas del registro | pruebas del 18/12 | alta | descartado: el propietario decide el 18/12 dejar 6 caracteres como mínimo definitivo |
| P9 | Comprobar en Amplify que `amplify_admin` no tiene BYPASSRLS (`SELECT garmin.aislamiento_base()` debe dar `true`); si lo tiene, la RLS forzada no protege | despliegue preview | alta | hecho (spec 0106, T057: el propietario obtiene `t` en preview, 18/12) |
| P7 | Editor guiado del borrador del plan (hoy, entradas en JSON) | T033 | baja | pendiente |
| P8 | Ligar el cursor de exportación también a la sesión del proveedor | T050 | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-17 — El propietario solicita aplicar el desarrollo público multiusuario en Amplify, con coste de 0 €/mes.
- 2026-12-17 — El propietario responde «Apruebo» a la petición expresa de adaptar la constitución al modelo multiusuario. Se registra la enmienda 11.0.0; la spec permanece en borrador hasta su aprobación específica. No se aprueban plan, implementación, publicación, despliegue ni gasto.
- 2026-12-17 — Borrador creado desde el estado de `main` (`583e472`) y auditoría inicial de riesgos en [auditoria-inicial.md](auditoria-inicial.md). Se reserva 0106 porque 0105 corresponde al prototipo móvil en una rama independiente.
- 2026-12-17 — El propietario responde «Vamos a ejecutar el plan» a la petición de aprobar la spec 0106 para ejecutar `$speckit-plan`. Se registra la aprobación de la spec y se autoriza preparar el plan, no la implementación ni el despliegue.
- 2026-12-17 — Fases 0 y 1 de `$speckit-plan` completadas en documentos de diseño; matriz exhaustiva de 35 operaciones, modelo, costes, contratos y guía de validación. El plan está en borrador, pendiente de aprobación específica antes de tareas e implementación.
- 2026-12-17 — El propietario confirma expresamente «El plan está aprobado también», tras solicitar «Vale haz las task». La spec y el plan quedan aprobados; se preparan tareas, sin autorizar publicación, migración real, apertura pública, despliegue ni gasto.

- 2026-12-17 — Registro normalizado a efectos del validador de transferencia: el propietario aprueba la spec (respuesta registrada el 2026-12-17: «Vamos a ejecutar el plan») y aprueba el plan (confirmación expresa «El plan está aprobado también»). No cambia el alcance de las autorizaciones anteriores.

- 2026-12-17 — El propietario autoriza expresamente la implementación por Codex o Claude Code: «Pueden implementar tanto codex como Claude», y limita el cambio a esta spec: «Si solo para esto». Se aprueba la excepción temporal del principio IX (constitución 12.0.0), sin modificar requisitos funcionales, plan técnico ni condiciones económicas/seguridad. Se exige un solo escritor y auditor independiente del candidato, con adaptación y comprobación del validador exclusivamente para 0106. Las aprobaciones de spec y plan se conservan; no se autoriza publicar, desplegar, gastar ni abrir el registro.
- 2026-12-17 — Codex inicia T001 tras validación de transferencia en la rama aprobada. Claude Code queda como posible auditor independiente mientras no implemente.
- 2026-12-17 — Claude Code toma el relevo de Codex como escritor (autorización del propietario; implementadores Codex y Claude Code: la auditoría requiere un tercero autorizado). Implementadas y verificadas T007–T055, T059, T060 y T062 con pruebas sintéticas; T056 (CI en Windows y remota), T057 (entorno gestionado), T058 (coste y privacidad), T061 (criterios al cierre) y T063–T065 (auditoría y cierre) quedan pendientes de permisos o del propietario. Nada migrado, desplegado ni abierto.
- 2026-12-17 — El despliegue `preview` de Amplify fallaba en `CREATE ROLE` de la migración: `amplify_admin` no puede crear roles ni hacer `SET ROLE`. A petición del propietario («haz que funcione el despliegue y la migración»; «ves aplicándolo»), Claude Code cambia la decisión D03 solo para Amplify: sin roles propios, las conexiones no cambian de rol y una migración nueva (`20261217170000_rls_forzada.sql`) fuerza RLS al dueño por `garmin.usuario`. Se hace también P6. Despliegues `preview` en verde; producción, `main` y el registro, sin tocar. Queda P9.
- 2026-12-18 — El propietario decide: «Necesito que por defecto se permita el registro de usuario». Se deja `disableSignUp: false` y la migración `20261218080000_altas_abiertas.sql` abre `admision_cuenta` en todos los entornos de Amplify (en producción, al integrar), con el tope de cuentas de cada base. Las operaciones del panel para cuentas nuevas y la función pública siguen cerradas. P10 descartado.
- 2026-12-18 — El propietario pide quitar el mínimo de la contraseña durante las pruebas: pasa de 12 (research D01) a 6, el mínimo que admite Amplify, en `amplify.jsonc`, el BFF y la entrada. Volver a 12 al terminar las pruebas (P11).
- 2026-12-18 — El propietario decide dejar 6 caracteres como mínimo definitivo de la contraseña (sustituye la decisión D01 de 12). P11 descartado.
- 2026-12-18 — El propietario: «La T064 no tiene sentido» y, preguntado, aprueba retirarla «para todo la constitución porque Codex y Claude son los únicos que tengo». Constitución 13.0.0: no hay tercer auditor en ninguna spec; con un solo implementador sigue la auditoría cruzada y, si implementan los dos, la sustituyen la verificación de quien implementa y la revisión del propietario. T064 retirada; sincronizados AGENTS.md, CLAUDE.md y la regla SDD.
- 2026-12-18 — Revisión del propietario, que sustituye a la auditoría (constitución 13.0.0): da por buena la versión probada en el preview; T056 hecha con Linux («Basta con Linux»); T057 con `garmin.aislamiento_base()` = `t` en preview (P9 hecho) y su prueba real de alta, verificación y entrada; T058: Amplify Basic y 0 € confirmados, y aprueba el texto de privacidad del registro (`v1`).
- 2026-12-18 — Cierre: todas las tareas en [X] (T064 retirada). Quedan como pendientes fuera de alcance P1–P5, P7 y P8. El registro se abre en producción al integrar, con el panel de cuentas nuevas cerrado; integrar sigue pidiendo el «pásalo».
- 2026-12-18 — Tras el cierre, con autorización del propietario: PR #109 integrada en `main`; su despliegue de producción falló por la suma de `20261215170000_garmin.sql` (aplicada con CRLF desde Windows) y se corrigió con la PR #110; producción desplegada y con las migraciones de 0106 aplicadas. PR #111: botón «Cerrar sesión». El propietario da todo por bueno.
