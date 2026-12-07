# Especificación: Base de datos local configurable

**Carpeta**: `specs/0087-base-datos-local/`

**Creada**: 2026-12-07

**Estado**: sustituida por 0088

**Petición**: conectar la aplicación a una base de datos local mediante una cadena de conexión configurable y segura.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Conectar el entorno local (Prioridad: P1)

Como persona desarrolladora, quiero indicar la conexión a una base de datos local sin modificar el código para poder ejecutar y probar la aplicación en mi ordenador.

**Por qué esta prioridad**: permite trabajar con datos de prueba locales y reduce la dependencia del servicio remoto durante el desarrollo.

**Aporte a la media maratón**: no cambia el plan ni el entrenamiento; aporta un entorno seguro para mantener y verificar el panel que los presenta.

**Prueba independiente**: iniciar la aplicación con una configuración local de prueba y comprobar que la conexión se establece sin usar credenciales reales.

**Escenarios de aceptación**:

1. **Dado** un entorno con una cadena de conexión local válida, **cuando** se inicia la aplicación, **entonces** la aplicación usa esa conexión y puede leer los datos de prueba esperados.
2. **Dado** un entorno sin configuración de conexión, **cuando** se inicia la aplicación, **entonces** muestra un error claro de configuración y no intenta conectarse a un servicio remoto por defecto.

---

### Historia 2 - Fallar de forma segura (Prioridad: P1)

Como persona usuaria del entorno local, quiero que una conexión inválida no exponga secretos ni deje la aplicación en un estado ambiguo.

**Por qué esta prioridad**: una configuración incorrecta debe ser diagnóstica sin filtrar credenciales ni datos personales.

**Prueba independiente**: usar una cadena inválida y revisar el mensaje, los registros permitidos y el estado de salida.

**Escenarios de aceptación**:

1. **Dado** una cadena inválida o una base de datos local inaccesible, **cuando** se realiza la conexión, **entonces** la aplicación informa del fallo de forma accionable, no imprime la cadena y no usa una conexión alternativa implícita.

### Casos límite

- La cadena de conexión falta, está vacía o contiene un formato inválido.
- La base de datos local no está iniciada, rechaza la conexión o responde con un esquema incompatible.
- La configuración contiene caracteres especiales, pero nunca se incluye en el repositorio ni en mensajes de error.
- El entorno de pruebas no contiene datos: la aplicación debe distinguir «conexión correcta sin datos» de «fallo de conexión».

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE aceptar la configuración de la base de datos local desde una variable o mecanismo de configuración externo al código.
- **FR-002**: El sistema DEBE validar que la configuración existe antes de intentar abrir la conexión.
- **FR-003**: El sistema DEBE usar exclusivamente la conexión local configurada para este entorno y no cambiar silenciosamente a un servicio remoto.
- **FR-004**: El sistema DEBE informar de forma clara si falta la configuración, si su formato es inválido o si la base de datos no está disponible.
- **FR-005**: El sistema NO DEBE mostrar, registrar, versionar ni enviar la cadena completa de conexión ni sus credenciales.
- **FR-006**: El sistema DEBE permitir comprobar la conexión con datos de prueba sin modificar datos reales de Garmin, Supabase ni Garmin Connect.
- **FR-007**: La configuración de ejemplo versionada DEBE contener únicamente marcadores no utilizables y documentación suficiente para crear la configuración local.

### Datos implicados *(si el cambio toca datos)*

- **Cadena de conexión local**: referencia privada al servidor, base, usuario y credencial del entorno de desarrollo; vive solo en la configuración local no versionada.
- **Datos de prueba**: conjunto sintético o anonimizado usado para validar la conexión; no incluye datos personales, de salud ni credenciales.
- **Esquema local**: estructura mínima que la aplicación necesita consultar, documentada sin copiar valores personales.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Un entorno local correctamente configurado establece la conexión y completa una comprobación de lectura de datos de prueba sin modificar servicios remotos.
- **SC-002**: La ausencia, invalidez o inaccesibilidad de la base produce un diagnóstico comprensible y un fallo controlado en el 100 % de los casos cubiertos por las pruebas.
- **SC-003**: Las pruebas y revisiones no encuentran ninguna cadena real, credencial ni dato personal en los ficheros versionados, mensajes de error o registros generados.
- **SC-004**: La configuración local puede cambiarse sin editar código y la aplicación no usa una conexión remota como respaldo implícito.

## Supuestos

- La base de datos local ya existe o se levantará fuera de esta spec; esta spec define la conexión y su validación, no la instalación del motor.
- Se usará una variable de entorno o fichero local ignorado por Git, según las convenciones existentes del proyecto.
- Las pruebas usarán datos sintéticos o anonimizados.
- La aplicación seguirá siendo compatible con el flujo actual de producción, que no se modifica sin una spec aprobada específica.

## Datos sensibles *(obligatorio)*

- La cadena de conexión puede contener credenciales y nunca se incluirán valores reales en la spec, commits, documentación ni pruebas versionadas.
- No se leerán ni modificarán `data/`, Supabase, Garmin Connect ni servicios reales para validar esta spec.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Definir el motor y el procedimiento de provisión de la base de datos local | Esta spec | media | pendiente |
| P2 | Migrar datos reales o sincronizar Garmin con la base local | Esta spec | alta | pendiente |

## Registro de cambios de la spec

- 2026-12-07 — creada.
- 2026-12-07 — el propietario aprueba la spec.
- 2026-12-07 — el propietario aprueba el plan.
- 2026-12-07 — sustituida por la spec 0088-base-datos-local al ampliarse el alcance al dashboard y la sincronización.
