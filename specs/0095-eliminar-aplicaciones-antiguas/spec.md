# Especificación: Retirada definitiva de aplicaciones antiguas y distribución offline

**Carpeta**: `specs/0095-eliminar-aplicaciones-antiguas/`

**Creada**: 2026-12-09

**Estado**: cerrada

**Petición**: eliminar Cordova, la aplicación Android Kotlin/Compose, Garmin Connect IQ y la distribución offline, manteniendo Garmin Connect, FastAPI/PostgreSQL y el frontend React conectado.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Usar únicamente React conectado (Prioridad: P1)

El propietario abre Garmin-Claude como una aplicación React conectada a FastAPI y PostgreSQL. Las diez secciones, operaciones existentes, temas, accesibilidad y diseño premium siguen disponibles.

**Por qué esta prioridad**: es el único flujo de producto que permanecerá y debe seguir cubriendo el uso diario completo.

**Prueba independiente**: ejecutar backend y frontend con fixtures sintéticos; comprobar health, Swagger, contrato OpenAPI, navegación e interacciones de las diez secciones, caché/ETag, y ausencia de recursos offline.

**Escenarios de aceptación**:

1. **Dado** FastAPI y PostgreSQL local operativos, **cuando** el propietario abre React, **entonces** las diez secciones cargan y leen o escriben por la API existente.
2. **Dado** el backend apagado, **cuando** se abre React, **entonces** se muestra el error conectado previsto y no se selecciona una fuente offline ni datos incrustados.

---

### Historia 2 - Sincronizar Garmin Connect sin generar distribuciones (Prioridad: P1)

El propietario puede seguir sincronizando Garmin Connect hacia PostgreSQL; el flujo no compila HTML, snapshots de distribución, APK, aplicaciones Android ni archivos de reloj.

**Por qué esta prioridad**: retirar clientes no debe interrumpir la fuente de datos ni los cálculos deportivos del backend.

**Prueba independiente**: sincronización simulada con fixtures, pruebas de servicios/repositorios y comprobación del flujo diario para demostrar que solo actualiza los datos conectados.

**Escenarios de aceptación**:

1. **Dado** una respuesta sintética de Garmin Connect, **cuando** se ejecuta la sincronización, **entonces** se conservan autenticación, descarga, persistencia y métricas admitidas sin generar artefactos de distribución.
2. **Dado** una ejecución normal del lanzador diario, **cuando** termina la sincronización, **entonces** no se invoca ningún compilador o empaquetador de las aplicaciones retiradas.

---

### Historia 3 - Mantener herramientas, cálculo y documentación vigentes (Prioridad: P2)

El propietario y los agentes encuentran solo procesos, verificaciones y documentación operativos para la arquitectura vigente; las especificaciones antiguas permanecen como historial trazable, identificadas como retiradas o sustituidas.

**Por qué esta prioridad**: evitar referencias rotas y impedir que vuelvan a incorporarse dependencias retiradas, manteniendo evidencia histórica y consumidores reales.

**Prueba independiente**: búsqueda automatizada de dependencias/rutas retiradas, matriz de consumidores de `ui/`, verificaciones de arquitectura y revisión de documentación vigente.

**Escenarios de aceptación**:

1. **Dado** el árbol limpio, **cuando** se ejecutan las comprobaciones del repositorio, **entonces** no se requiere Cordova, Kotlin/Compose independiente, Monkey C ni distribución offline.
2. **Dado** que Swagger, cálculos, oráculos de pruebas y módulos JavaScript mantienen consumidores vigentes, **cuando** se revisa el árbol objetivo, **entonces** dichos recursos permanecen o se reubican con pruebas de equivalencia.

### Casos límite

- FastAPI no disponible o PostgreSQL desconectado: React mantiene el estado de error existente sin fallback offline.
- Datos Garmin parciales, vacíos o con errores: se conservan los estados conectados actuales y no se fabrican métricas.
- `snapshot_service.offline` también alimenta `/api/v1/vistas`; debe extraerse o renombrarse como proyección conectada sin cambiar la respuesta contractual que usa React.
- Los fixtures sintéticos de snapshot pueden seguir siendo útiles como datos de prueba; solo se eliminan si la matriz demuestra que no protegen una funcionalidad que permanece.
- Los recursos vendorizados de Swagger UI tienen consumidor real en FastAPI y deben seguir sirviéndose localmente.
- Los módulos de `ui/` tienen consumidores mixtos en dominio Python y pruebas; no se elimina un módulo por el solo hecho de que su consumidor principal retirado desaparezca.
- Mantener intactos archivos externos, `.env`, `.garmin_tokens`, bases de datos reales, datos deportivos, keystores y configuración de Tailscale.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE retirar del árbol operativo la APK Cordova, la aplicación Android Kotlin/Jetpack Compose independiente y la aplicación Garmin Connect IQ/Monkey C, incluyendo compilación, instalación, configuración, dependencias, recursos y pruebas exclusivas.
- **FR-002**: El sistema DEBE retirar la generación y distribución del dashboard HTML autocontenido, los snapshots para web y clientes retirados, el modo offline de React y sus empaquetadores, proveedores, controles, dependencias, scripts y pruebas exclusivas.
- **FR-003**: El sistema DEBE mantener Garmin Connect como integración Python y conservar autenticación existente, descarga y sincronización de actividades y métricas admitidas, sin escribir en Garmin Connect.
- **FR-004**: El frontend React DEBE funcionar conectado exclusivamente a la API FastAPI existente; no debe incrustar datos deportivos ni cambiar automáticamente a proveedores offline.
- **FR-005**: El sistema DEBE conservar las diez secciones, fichas e interacciones existentes, cálculos deportivos del backend, PostgreSQL, TanStack Query, caché temporal, ETag e invalidaciones, salvo incompatibilidad demostrada y decisión aprobada en esta spec.
- **FR-006**: El sistema DEBE conservar las rutas, respuestas y contratos conectados consumidos por React, incluido `/api/v1/vistas`; la proyección usada por esa API no se eliminará junto con los exportadores.
- **FR-007**: El sistema DEBE conservar FastAPI, health, OpenAPI y Swagger UI servido con recursos locales; también el diseño premium, temas, respuesta responsive y accesibilidad de React.
- **FR-008**: El sistema DEBE separar la sincronización Garmin, el arranque backend, compilación/arranque frontend y pruebas; la sincronización diaria no generará ni instalará artefactos de aplicaciones.
- **FR-009**: El sistema DEBE auditar individualmente todos los archivos de `ui/`, localizar sus consumidores y clasificar cada uno como necesario, obsoleto, duplicado, reubicable o eliminable. Los módulos necesarios para cálculos backend, pruebas vigentes o Swagger se conservan o migran con validación equivalente.
- **FR-010**: El sistema DEBE eliminar referencias operativas, imports, comandos, configuraciones, dependencias y documentación vigente que describan aplicaciones o distribución retiradas. Las especificaciones históricas no se borrarán ni reescribirán; las afectadas se marcarán como retiradas/sustituidas conforme a SDD.
- **FR-011**: El sistema DEBE incorporar comprobaciones automáticas que impidan reintroducir dependencias y mecanismos operativos retirados, con reglas específicas que no prohíban Java, Kotlin o Gradle que pudiera requerir una futura especificación de Capacitor.
- **FR-012**: El sistema DEBE mantener datos sintéticos deterministas para pruebas, sin incorporar datos personales o de salud a Git, documentación, capturas ni servicios externos.
- **FR-013**: El cambio DEBE actualizar la constitución: eliminar del principio VI las obligaciones de mantener HTML offline, paridad Cordova/Android y Connect IQ; revisar el principio VII y las reglas derivadas para que describan verificaciones del frontend conectado. La propuesta requiere cambio mayor de versión constitucional de 4.0.1 a 5.0.0, sujeto a aprobación de esta spec y su plan.
- **FR-014**: El cambio DEBE documentar inventario, decisiones de conservación/eliminación, riesgos, rollback mediante Git, criterios, pruebas y referencias históricas afectadas antes de iniciar la implementación.
- **FR-015**: El cambio NO DEBE introducir Capacitor, otro frontend/backend, cambios de esquema PostgreSQL, cambios de algoritmos deportivos, acceso remoto, escrituras Garmin ni cambios en Tailscale.

### Datos implicados *(si el cambio toca datos)*

- Los registros de PostgreSQL y la integración Garmin Connect permanecen sin cambios de esquema; las pruebas usarán exclusivamente fixtures sintéticos.
- Las respuestas de `/api/v1/dashboard` y `/api/v1/vistas` continúan siendo datos conectados derivados del backend; `version`, `generated_at` y demás campos se conservan si forman parte del contrato vigente.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: No existen directorios, dependencias, comandos ni artefactos operativos de Cordova, la aplicación Kotlin independiente o Connect IQ/Monkey C; las referencias históricas SDD están claramente identificadas como historial.
- **SC-002**: React solo consume FastAPI y las diez secciones siguen funcionando con fixtures sintéticos; build, TypeScript strict, lint, formato, Vitest, Playwright y accesibilidad quedan en OK.
- **SC-003**: FastAPI inicia, `/health` responde, Swagger UI local abre y el contrato OpenAPI validado conserva las rutas/respuestas conectadas necesarias.
- **SC-004**: Las pruebas de sincronización simulada, caché, ETag, invalidación y cálculos deportivos protegidos pasan sin leer ni modificar la base real ni escribir en Garmin.
- **SC-005**: El flujo diario no produce HTML, snapshots de distribución, APK ni archivos para reloj; los procesos de build, start, sync y test quedan separados y documentados.
- **SC-006**: Cada archivo de `ui/` consta en la matriz de consumidores con disposición final y comprobación, y permanecen Swagger y todos los recursos con consumidores vigentes.
- **SC-007**: Las verificaciones de arquitectura y CI pasan, incluidas comprobaciones que previenen la reintroducción de las tecnologías retiradas sin prohibir herramientas Android potencialmente futuras.
- **SC-008**: La constitución, documentación y specs históricas afectadas quedan coherentes y trazables; no se modifica Git history.

## Supuestos

- `main` auditado es `4fda04cb62cd4686f35e53d92ce94a3da9f7982f`; no se incluyen los cambios locales del checkout principal.
- La interfaz conectada de la spec 0094 está integrada en este commit de `main`; esta spec conserva su diseño y comportamiento.
- Se autoriza preparar el cambio constitucional necesario, pero su adopción efectiva sigue la aprobación explícita de la spec y el plan.
- Las especificaciones 0032, 0033, 0034, 0035 y 0059 se preservan como historia, sin borrar carpetas ni modificar el historial Git.

## Datos sensibles *(obligatorio)*

- No se leerán ni modificarán `.env`, `.garmin_tokens`, bases de datos reales, `data/`, datos deportivos, credenciales, keystores personales ni Tailscale. Las pruebas usan fixtures sintéticos. Garmin Connect no recibirá escrituras.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Incorporar Capacitor para una posible aplicación móvil futura | Petición del propietario | baja | pendiente |
| P2 | Configurar acceso remoto seguro mediante Tailscale | Petición del propietario | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-09 — creada como borrador a partir de la auditoría de `main` 4fda04c; no se ha modificado código de producto.
- 2026-12-09 — el propietario aprueba la especificación 0095; se autoriza preparar el plan, las tareas y el análisis, sin autorización de implementación.
- 2026-12-09 — el propietario aprueba el plan 0095; se autoriza a Claude Code a iniciar T001 en la rama aprobada. Sin autorización de push, PR, merge ni publicación.
- 2026-12-09 — Claude Code actualiza la constitución a 5.0.0 (T003), amparado en la aprobación de la spec (FR-013) y del plan: el principio VI pasa a «Una interfaz conectada» y el VII a verificación de API, React y CI, porque los dos obligaban a mantener las salidas que esta spec retira.
- 2026-12-09 — cerrada por Claude Code tras la auditoría APROBADA de Codex (`audit.md`, commit auditado 35d7d3c, dos ciclos de corrección: A-01, A-02 y A-03) y por el «pásalo» del propietario. T035 hecha: criterios SC-001 a SC-008 en `docs/criterios.md` e historial actualizado.
