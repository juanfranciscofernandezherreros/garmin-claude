# Especificación: Backend único con API y base de datos local

**Carpeta**: specs/0091-backend-api-local/

**Creada**: 2026-12-08

**Estado**: cerrada

**Petición**: «Quiero que me pongas todo lo que sea funcionalidad en el backend con una API en ese directorio; organiza todo el directorio. Todo va contra la base de datos en local. Supabase no existe más».

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Usar todas las funciones del dashboard mediante el backend (Prioridad: P1)

La persona abre el dashboard y consulta las pestañas actuales. Las acciones de producto, incluidas las notas y comidas, pasan por un único backend y se reflejan desde la base de datos local. El frontend presenta datos y solicita operaciones; no accede directamente a la base.

**Por qué esta prioridad**: centraliza el comportamiento del producto y evita que haya funciones de datos que sigan por libre, como el servidor independiente de Notas.

**Prueba independiente**: recorrer las pestañas y las operaciones de lectura y escritura con datos sintéticos, usando el frontend conectado a la API y una PostgreSQL local aislada.

**Escenarios de aceptación**:

1. **Dado** el dashboard iniciado, **cuando** la persona consulta cualquier pestaña, **entonces** los datos proceden del backend y se muestran con el contenido y comportamiento actuales.
2. **Dado** que la persona crea, cambia o borra una nota o una comida, **cuando** vuelve a consultar, **entonces** el cambio se conserva en PostgreSQL local y se muestra en el dashboard.
3. **Dado** un error del backend o de la base local, **cuando** se consulta o guarda, **entonces** se informa sin mostrar credenciales ni perder el texto que aún no se haya guardado.

---

### Historia 2 - Mantener todos los datos únicamente en PostgreSQL local (Prioridad: P1)

La persona utiliza una única base PostgreSQL instalada en el ordenador. La aplicación no intenta conectarse a otra base remota ni mantiene un fallback. La integración con Garmin Connect solo consulta e importa datos; el sistema no envía datos personales a servicios externos.

**Por qué esta prioridad**: Supabase ya no existe en el producto y la base local es la única fuente de verdad.

**Prueba independiente**: arrancar con la configuración de PostgreSQL local, comprobar lecturas y escrituras y verificar que una configuración remota se rechaza antes de abrir una conexión.

**Escenarios de aceptación**:

1. **Dado** PostgreSQL local disponible, **cuando** el usuario consulta o modifica información, **entonces** la operación se completa en esa base.
2. **Dado** que falta PostgreSQL local o no responde, **cuando** se ejecuta una operación, **entonces** la aplicación falla con un mensaje claro y no intenta usar otro destino.
3. **Dado** que quedan variables o rutas antiguas de Supabase en el entorno, **cuando** se inicia la aplicación, **entonces** no se usan para conectarse ni como alternativa.

---

### Historia 3 - Mantener sincronización de Garmin y aplicaciones offline (Prioridad: P1)

La persona puede seguir importando sus actividades y datos de Garmin Connect y usando las salidas móviles y del reloj. La sincronización guarda sus resultados en la base local; las aplicaciones offline usan instantáneas generadas desde esa misma fuente.

**Por qué esta prioridad**: las funciones actuales de entrenamiento y las aplicaciones deben seguir disponibles tras reorganizar el proyecto.

**Prueba independiente**: sincronización con Garmin falso y base local temporal; generación y lectura de instantáneas sintéticas en Cordova, Android y Connect IQ.

**Escenarios de aceptación**:

1. **Dado** Garmin Connect disponible, **cuando** se solicita sincronizar, **entonces** los datos importados se guardan en PostgreSQL local y el dashboard los presenta.
2. **Dado** una aplicación offline y una instantánea generada, **cuando** no hay conexión, **entonces** la persona puede consultar los datos disponibles sin que la app acceda a la base.
3. **Dado** una operación que escribiría en Garmin Connect, **cuando** no hay confirmación explícita de ejecución, **entonces** no se realiza.

---

### Historia 4 - Ejecutar y mantener la aplicación con una estructura clara (Prioridad: P2)

La persona mantiene el backend, los comandos de producto, el frontend y las herramientas del repositorio en áreas diferenciadas. Los comandos de uso diario siguen disponibles desde los lanzadores del proyecto y la documentación indica cómo iniciar y mantener la aplicación local.

**Por qué esta prioridad**: reduce el acoplamiento y evita que la lógica de negocio vuelva a dispersarse por la raíz.

**Prueba independiente**: revisar el inventario de Python por responsabilidad, arrancar el producto desde sus lanzadores y ejecutar las comprobaciones del repositorio.

**Escenarios de aceptación**:

1. **Dado** un módulo Python de producto, **cuando** se localiza su responsabilidad, **entonces** su implementación vive en backend y se accede mediante la API o un comando del backend cuando la operación sea local y administrativa.
2. **Dado** una herramienta de calidad, documentación, frontend o script Garmin manual, **cuando** se revisa su ubicación, **entonces** permanece en el área correspondiente y no se incorpora al backend de producto.
3. **Dado** el uso documentado actual, **cuando** la persona ejecuta los lanzadores admitidos, **entonces** se conserva el flujo local sin tener que editar scripts ni conocer rutas internas.

---

### Casos límite

- PostgreSQL local apagado, esquema incompleto o sin usuario activo configurado.
- Configuración antigua con SUPABASE_DB_URL y/o host remoto.
- Sin conexión a Garmin Connect, sesión caducada o respuesta parcial durante la importación.
- Dos operaciones de sincronización simultáneas.
- Pestaña Notas abierta mientras se reinicia el proceso local.
- Frontend abierto sin API, desde un fichero estático o desde una app offline.
- Solicitud inválida, texto vacío, nota inexistente o fecha incorrecta.
- Instantáneas desactualizadas o incompletas para Android, Cordova o Connect IQ.
- Proceso que intenta escribir en Garmin Connect sin confirmación explícita.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La API local DEBE ser la vía de acceso de la interfaz web a las funciones de producto que leen o escriben datos.
- **FR-002**: El backend DEBE cubrir las operaciones que hoy ofrece el dashboard, incluidos datos, vistas, actividades, plan, notas, comidas, peso, báscula y sincronización.
- **FR-003**: El sistema DEBE usar exclusivamente PostgreSQL local como almacenamiento persistente del producto.
- **FR-004**: El sistema NO DEBE conectarse a Supabase, aceptar una base remota ni usar una base alternativa cuando PostgreSQL local falle.
- **FR-005**: Las operaciones de Notas y Comidas DEBEN usar los mismos servicios y repositorios del backend, sin SQL independiente en el servidor que sirve la web.
- **FR-006**: La interfaz web DEBE limitarse a presentación e interacción con la API; las reglas de negocio y cálculos de producto DEBEN residir en el backend.
- **FR-007**: El código Python de producto DEBE organizarse bajo backend, distinguiendo aplicación, API, dominio, servicios, repositorios, integraciones, comandos y pruebas.
- **FR-008**: Las herramientas de calidad, documentación, frontend, specs y operaciones manuales de Garmin DEBEN permanecer fuera del backend de producto, en sus áreas correspondientes.
- **FR-009**: El esquema y las migraciones de PostgreSQL DEBEN tener una ubicación única y documentada dentro de backend.
- **FR-010**: La sincronización DEBE importar datos desde Garmin Connect y guardarlos únicamente en PostgreSQL local.
- **FR-011**: Las aplicaciones offline DEBEN consumir instantáneas derivadas de la base local y no conectarse directamente a la base.
- **FR-012**: El backend DEBE escuchar solo en loopback y conservar las defensas locales de host, origen y cabecera que impiden que otros sitios web invoquen la API.
- **FR-013**: Las credenciales y los textos de notas o comidas NO DEBEN aparecer en logs, respuestas de error, documentación ni archivos versionados.
- **FR-014**: La API NO DEBE escribir en Garmin Connect sin la confirmación explícita requerida por la política del proyecto.
- **FR-015**: Las instrucciones, lanzadores, comprobaciones y documentación vigente DEBEN describir solo PostgreSQL local y la nueva organización; las specs históricas cerradas se conservan como historial, sin constituir soporte activo.

### Datos implicados

- **Datos Garmin**: actividades, detalle de actividad, métricas y recuperación importadas desde Garmin Connect y guardadas en las tablas locales del esquema garmin.
- **Plan**: plan de entrenamiento, almacenado y modificado únicamente en PostgreSQL local.
- **Notas**: fecha y texto de cada apunte de la pestaña Notas.
- **Comidas**: fecha, momento del día y texto de cada apunte de Nutrición.
- **Peso y báscula**: pesajes manuales y mediciones de composición corporal.
- **Instantáneas**: datos derivados para aplicaciones offline; no son una fuente de verdad ni reemplazan la base.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Las operaciones de todas las funciones de producto incluidas en FR-002 pueden completarse desde la interfaz conectada mediante la API local.
- **SC-002**: La configuración y el código activos no admiten conexión, fallback ni escritura a Supabase o a una base remota.
- **SC-003**: Notas y Comidas tienen un solo flujo de validación y persistencia en backend, y sus operaciones CRUD funcionan con PostgreSQL local.
- **SC-004**: Ningún módulo de presentación realiza consultas SQL ni conecta con Garmin Connect.
- **SC-005**: Las salidas Cordova, Android y Connect IQ pueden generarse desde datos de la base local y mantienen la paridad de contenido existente.
- **SC-006**: Los lanzadores de uso habitual siguen funcionando y todas las comprobaciones aplicables del proyecto terminan en OK.
- **SC-007**: La aplicación rechaza una configuración remota y, cuando PostgreSQL local falla, no cambia de destino ni expone secretos.

## Supuestos

- PostgreSQL local de loopback es la única base de datos que se instala y utiliza.
- La variable activa de conexión tendrá un único nombre y contendrá una URL cuyo host se valida como loopback.
- La base local es la única fuente de verdad; este cambio no incluye importar datos desde un servicio remoto inexistente.
- La sincronización con Garmin Connect se conserva como entrada de datos externa; las escrituras hacia Garmin siguen sujetas a confirmación explícita.
- Las specs y changelogs cerrados que mencionan servicios históricos se conservan sin reescritura.
- La interfaz y las funciones de entrenamiento actuales se conservan, salvo cambios de organización y conexión descritos aquí.

## Datos sensibles *(obligatorio)*

- El proyecto maneja datos personales y de salud. La base local, notas, comidas, pesajes y métricas permanecen en el ordenador.
- Las credenciales de Garmin y la URL local de base no se versionan ni se muestran.
- Las notas, comidas y datos personales no se registran en logs ni se envían a servicios externos.
- No se lee ni modifica la base real durante el análisis o las comprobaciones automatizadas.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Añadir autenticación web multiusuario | El producto sigue siendo local y de un usuario configurado | baja | pendiente |
| P2 | Sincronizar cambios hacia Garmin Connect desde la API | Requiere flujo explícito de confirmación, fuera de esta reorganización | baja | pendiente |
| P3 | Probar con la base y los datos reales: `.env` con `GARMIN_DB_URL`, los `.bat`, las diez pestañas y una sincronización | SC-006; no se lee la base ni `.env` durante la implementación | alta | pendiente |
| P4 | Compilar e instalar la APK, la app nativa y la del reloj con datos reales | SC-005; solo se piden aparte | media | pendiente |

## Registro de cambios de la spec

- 2026-12-08 — creada.
- 2026-12-08 — el propietario aprueba la spec al autorizar completar el proceso solicitado.

- 2026-12-08 — plan, modelo, contrato, guía y tareas preparados; el propietario autoriza continuar sin preguntas y se registra la aprobación del plan.
- 2026-12-08 — implementación iniciada por Claude Code en `refactor/0091-backend-api-local-cont`, a petición del propietario («Sí, impleméntala») tras avisarle de que la base local pasa a ser la única.
- 2026-12-08 — cerrada por Claude Code: tareas verificadas con datos inventados y base desechable; SC-006 queda como no cumplido hasta probar la instalación real (P3).
