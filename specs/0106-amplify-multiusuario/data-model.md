# Modelo de datos y migración — fase 1 de 0106

Diseño aprobado con el plan el 2026-12-17; nombres de tablas nuevas propuestos, no son migraciones ejecutables. PostgreSQL es una sola base por modo. La nube sigue en la base de Amplify existente; no se copia entre usuarios ni se crea una base alternativa.

## Identidad y ciclo de vida

| Entidad | Campos lógicos | Relaciones e invariantes |
|---|---|---|
| `auth.user` (gestionada) | `id` (ID inmutable), `email` (correo), `emailVerified` (verificación), sesiones gestionadas por proveedor | No se guarda contraseña, token ni correo duplicado en base de producto. Acceso SQL limitado a columnas autorizadas; no se modifica directamente ni se usa correo como vínculo. |
| `garmin.users` (existente) | `id`, `username`, `creado` | Identificador interno histórico conservado; `username` sirve para CLI. No es un valor autorizado desde cliente. |
| `garmin.identidades` (nueva) | `user_id` PK/FK, `auth_subject` UNIQUE NOT NULL, `estado`, `creado`, `actualizado` | Relación 1:1, un proveedor por despliegue. Alta atómica; conflictos se releen, no se reasigna ninguna identidad. Estado `activo`/`suspendido`/`borrando`; usuario sin vínculo no es válido en cloud. No guarda token ni correo. |
| `garmin.roles`/`users_roles` (existentes) | `garmin.roles.id`, `garmin.roles.name`, `garmin.users_roles.user_id`, `garmin.users_roles.role_id` (IDs y asignaciones) | `ROLE_USER` es rol ordinario; `ROLE_OWNER` único en despliegue actual y reservado por migración validada; conservar `ROLE_RUNNER` histórico sin elevar permisos. No hay CRUD de roles público. El propietario no se identifica por ID numérico en cada petición. |
| `garmin.perfil_cuenta` (nueva) | `user_id` PK, `nombre_visible` (nombre visible opcional), `preferencias` (de presentación mínimas), `fechas` | Perfil vacío al alta. Datos personales mínimos; sin fecha de nacimiento/peso obligatorio. El nombre no afecta autorización. |
| `garmin.privacidad_cuenta` (nueva) | `user_id`, `version_aviso` (versión del aviso), `aceptacion_retirada` (aceptación/retirada), `finalidad`, `fecha` | Registro mínimo y revocable; una aceptación no concede permisos ajenos. Separar registro de cuenta y permiso aplicable a recoger datos de salud. Texto y criterios de consentimiento se revisan antes de apertura. |
| `garmin.plan_borradores` (nueva) | `user_id` PK, `contenido` (en progreso), `version`, `timestamps` | Borrador opcional, nunca se crea con plan del propietario. Validar formato parcial y tamaño. Promover a plan existente únicamente tras confirmación y validación completa en una transacción. |
| `garmin.supresiones` (control mínimo) | `id_interno_opaco` (ID interno opaco), `estado_tecnico` (estado técnico) y `fechas` necesarias | Sin email, datos de salud ni token; política de retención aprobada. Evitar recrear o restaurar cuentas suprimidas tras una recuperación. No guardar datos eliminados en historial. |
| `garmin.admision_cuenta` / `garmin.cuotas_uso` (control) | `garmin.admision_cuenta.interruptor`, `garmin.admision_cuenta.version`, `garmin.admision_cuenta.limites` por ventana; `garmin.cuotas_uso.contador`, `garmin.cuotas_uso.clave_opaca`, `garmin.cuotas_uso.unidad`, `garmin.cuotas_uso.periodo_utc`, `garmin.cuotas_uso.reserva_consumo`, `garmin.cuotas_uso.caducidad` | Operaciones atómicas con límite global y por usuario/acción. Identificadores antispam con hash autenticado y sal de despliegue, retención mínima, sin correo o IP en claro. No registrar cuerpo, salud ni credenciales. Configuración de administración no accesible al usuario corriente. |

Los identificadores de campos lógicos anteriores sirven para trazar las tareas, no fijan nombres SQL de nuevas columnas ni cambian los campos, restricciones o decisiones del diseño aprobado. Los campos físicos existentes se verifican en `backend/db/schema.sql`.

### Estados

- Visitante sin sesión: solo páginas de alta/login, recuperación y aviso; no existe perfil de producto.
- Identidad no verificada en proveedor: sin acceso y sin filas deportivas. No se crea usuario interno antes del primer acceso verificado permitido.
- Identidad verificada + admisión habilitada: transacción crea/vincula un usuario ordinario exactamente una vez. Si se alcanza el cupo o alta deshabilitada, no se crea usuario interno ni se concede acceso; el proveedor puede conservar un alta no admitida según sus límites y procedimiento de limpieza aprobado.
- Activo: lee y escribe solo su ámbito y capacidades, sujeto a consentimiento/limitaciones aprobados. Tras retirada de tratamiento de salud, se corta nueva recogida y se ofrecen derechos sobre datos propios.
- Suspendido: deniega operaciones de producto; las funciones válidas de gestión de cuenta se resuelven por política aprobada.
- Borrando: impide acceso, revoca sesiones, elimina datos en orden y concluye identidad; reintentos idempotentes, nunca reabre el ámbito. La eliminación de la cuenta del proveedor no sustituye la eliminación de las tablas de aplicación. Propietario protegido: borrado administrativo explícito no incluido en autoservicio público.

## Inventario de tablas existentes

Todas las tablas deportivas conservan `user_id NOT NULL`. A no puede conocer la existencia de un recurso de B ni alterar `user_id`; políticas de fila controlan inserción/actualización y las consultas siguen usando predicados explícitos. Los identificadores globales generados por BD pueden mantenerse cuando no provienen de Garmin, pero siempre se usan junto con usuario y se comprueban relaciones.

| Entidad `garmin` | Clave existente | Diseño de 0106 |
|---|---|---|
| `actividades` | `id` externa global | PK `(user_id,id)`; `ON CONFLICT` compuesto, detalle/triggers e índices iguales en local/nube; validar coincidencia externa de dos personas |
| `diario` | `(user_id,fecha,tipo)` | Mantener, ámbito obligatorio |
| `pesos` | `(user_id,fecha,origen)` | Mantener Garmin/manual, no sembrar |
| `bascula` | `(user_id,fecha)` | Mantener |
| `metricas` | `(user_id,nombre)` | Mantener |
| `cargas` | `id` generado | Filtro de usuario e índice propio, secuencia sin acceso público |
| `notas`/`comidas` | `id` generado | Filtro de usuario para GET/PATCH/DELETE, destino de FK compuesto si aparece; no filtrar existencia mediante error de clave |
| `seguimiento` | `(user_id,fecha)` | Mantener |
| `importaciones_pdf` | `id` UUID, UNIQUE `(id,user_id)` | Mantener; acceso reservado propietario y exportación/borrado acotados |
| `sesiones_pdf` | `id` UUID, FK compuesta `(importacion_id,user_id)` de importación | Mantener; revisar enlace compuesto para publicaciones; sin consulta externa |
| `publicaciones_pdf` | `(user_id,idempotency_key)` + índice de sesión `(user_id,sesion_id)` | Mantener idempotencia por usuario; validar sesión de mismo usuario; no introducir FK que invalide registros históricos permitidos de importaciones caducadas |
| `plan` | `(user_id,seccion,clave)` | Mantener; ausencia real es diferente de inválido. Publicación de borrador explícita y atómica |
| `plan_historial` | `id` generado | Filtrar y conservar por usuario, trigger sin privilegios globales; eliminación de cuenta no debe volver a generar historial personal |
| `plan_sesiones` | `(user_id,id)`, índice origen/contenido por usuario (`origen_id`, `fecha`, `huella`; clave de publicación `clave`) | Mantener; impedir referencias cruzadas y deduplicación entre usuarios |

Inventariar claves/funciones exactas antes de elaborar SQL; revisar `garmin_data.py`, `training_plan.py`, `plan_garmin.py`, `entrenamientos_pdf.py`, todos los repositorios restantes, `copia.py`, `garmin_sync.py` y `garmin_details.py`, incluidas consultas de comprobaciones y CLI. No usar operaciones sin usuario en rutas públicas. Los comandos de administración que necesitan varias cuentas se conservan explícitamente offline y separados del runtime público, con sus autorizaciones.

## Políticas y roles

| Identidad | Acceso al esquema `garmin` |
|---|---|
| API de datos `anon`/`authenticated` de Amplify | Ningún acceso directo a datos, funciones, vistas, secuencias ni mapeo de identidad. Revocar grants por defecto en esquema privado; test con publishable key. |
| Puente de identidad/admisión | Solo operaciones de vínculo, estado de cuenta, roles consultables de forma acotada, reservas y revocación del ámbito autenticado. No consulta tablas deportivas ni acepta SQL libre. Si el proveedor impone `amplify_admin`, acotar consultas parametrizadas y verificar la capacidad de rol restricto; no dar credenciales al cliente. |
| Runtime API (preferencia `garmin_runtime` NOLOGIN) | No propietario, no `BYPASSRLS`, no permiso de cambiar tablas/políticas o truncar; policies por usuario con `USING` y `WITH CHECK`, lectura/escritura solo columnas requeridas, secuencias necesarias. El rol aplicativo no permite uso de secretos externamente; los permisos de rutas se verifican antes. |
| Migración/administración | Separado de ruta pública y operaciones normales. Permisos mínimos específicos; procedimiento autorizado, sin acceso anónimo ni papel de runtime. |
| CLI local | Modo loopback e identidad de configuración inequívoca; verificar compatibilidad del esquema con la identidad local y preservar operaciones anteriores. Cuando usa Amplify, sigue con identidad explícita del propietario y TLS/SigV4. |

**Patrón de transacción** (descriptivo): adquirir conexión; verificar estado; iniciar transacción con aislamiento requerido; asumir rol limitado; establecer ID del contexto verificado mediante configuración `LOCAL` parametrizada; ejecutar consultas filtradas; verificar `current_user` en las pruebas; confirmar o deshacer; reset del contexto y rol antes de devolución. Si un repositorio hace varias transacciones reaplica el contexto; si hay excepción en cualquier punto no se devuelve una conexión contaminada al pool. En Lambda, la falta del contexto de petición se rechaza antes incluso de adquirir conexión de datos. No confiar solo en una variable de sesión SQL alterable por el cliente: no existe interfaz SQL libre, el BFF y Lambda derivan identidad del servidor y el rol restringido es defensa adicional ante un filtro omitido.

### Condición gestionada

No se da por hecho que el proveedor permita crear o asumir roles propios. El ensayo sintético, previa autorización si es en AWS, debe demostrar `current_user` no propietario/no BYPASSRLS o `FORCE RLS` efectivo sobre el propietario sin BYPASSRLS. Si se utiliza `FORCE RLS`, asegurar que las migraciones pueden operar separadamente y que no existe salida a SQL arbitrario por rutas públicas; las pruebas omiten deliberadamente el filtro explícito para verificar que la base impide acceso ajeno. Si el mecanismo resulta incompatible, no se abre el registro; revisar arquitectura con el propietario.

## Estrategia de migración (plan, no comandos contra producción)

1. **Preflight sintético**: inventario de esquema, restricciones, secuencias, vistas, triggers, grants, rol de conexión, efectos de cada ruta. Ensayo de migraciones local y Amplify con tres usuarios ficticios. Acreditar identidad propietaria única sin leer secretos ni asignar por coincidencia de email. La migración del propietario existente parte de su vínculo vigente `auth:<subject>` y de `id=1` solo como precondición histórica; si falta, hay varios o no se verifica, detener. No recrear ni mover esa fila.
2. **Expansión**: migraciones nuevas y versionadas en `backend/db/migrations/0106_multiusuario.sql` y `migrations/20261217HHMMSS_multiusuario.sql` (sello disponible al implementar); actualizar esquema local de instalaciones nuevas. Añadir entidades, vínculo único, rol, permisos, índices compuestos y checks. `HHMMSS` es nombre propuesto, no un fichero creado. Revisar costes de índices e integridad mediante recuentos y sumas de comprobación agregadas sin datos reales.
3. **Cambio de claves**: en ventana controlada, no permitir sincronizaciones durante transición; migración de PK `actividades` tras identificar referencias y upserts. Probar igualdad propietario, colisiones de ID entre cuentas, actualización de detalle y todas las FK. Nunca aplicar migración a una base real sin copia autorizada, ventana y plan de recuperación; `copia.py` es mecanismo existente, evaluar compatibilidad del proveedor y su coste antes. No introducir segunda base activa.
4. **Capa compatible**: desplegar código con registro apagado, backend acepta sólo contexto autenticado; validar propietario en dispositivo y pruebas de contratos con fixtures. Las rutas antiguas de propietario siguen mismas formas y autorizaciones. No se permite modo mixto de escritores antiguos y nuevos.
5. **Puerta pública**: auditoría y CI, política, coste y autorización del propietario; activar piloto con topes, comprobar un alta sintética en entorno no real previamente y luego solo pruebas reales que el propietario autorice. Kill switch en proveedor y BFF, con protección de cuentas ya existentes.
6. **Reversión**: antes de altas, plan de vuelta a esquema/versión anterior con base preflight y verificación de recuentos; si ya existen altas, nunca eliminar ni revertir la PK compuesta mientras existan colisiones. Cerrar servicio público, congelar escrituras de nueva versión, mantener esquema ampliado y restaurar versión compatible solo tras prueba; restaurar datos reales únicamente con procedimiento decidido por propietario. Revisar marcadores de supresión antes de abrir tras restauración.

## Validación de datos

- Fixtures: propietario, A, B y anónimo; dos cuentas con idénticos IDs Garmin, fechas, notas, huellas/versiones de plan y claves de idempotencia; valores centinela diferentes. Añadir cuenta nueva sin perfil o plan, estado borrando, sesión revocada y un vínculo de identidad conflictivo.
- Pruebas SQL con rol real, políticas sin filtro, FK cruzada, acceso sin contexto, rollback, reutilización de pool, reintentos y borrado en transacción.
- Comprobar que solo el propietario conserva su cuenta/vínculo e historial, que los registros nuevos no heredan nada y que no se genera PDF/IA/Garmin real.
- Exportación: selección por usuario/verificación reciente, snapshot consistente, no exportar credenciales ni datos ajenos. Borrado: eliminar por dependencia, no archivar datos en trigger, revocar sesiones, suprimir identidad del proveedor, verificar ausencia efectiva y protocolo de restauración. Se fijará conservación/backups con revisión de privacidad y aprobación antes de activar.
