# Especificación: Modernización integral del frontend

**Carpeta**: `specs/0093-modernizacion-frontend/`

**Creada**: 2026-12-08

**Estado**: cerrada

**Petición**: migrar el frontend web Vanilla a React y TypeScript, conservando todas las funciones del producto y sus salidas conectadas y offline, con FastAPI como único backend.

<!--
  Plantilla del proyecto garmin-claude (spec 0076). Todo en español.
  Sin aprobación del usuario de la spec y del plan no se implementa.
  Los cálculos de negocio y deportivos pertenecen al backend.
-->

## Clarificaciones

### Session 2026-12-08

- Q: ¿Qué margen máximo de regresión de rendimiento aceptas frente a la referencia sintética inicial? → A: Hasta +10 % en la mediana de cinco ejecuciones comparables por flujo principal.
- Q: ¿Qué debe ocurrir con la comparación de actividades en el dashboard abierto desde un snapshot sin conexión? → A: La comparación requiere conexión; en modo snapshot se deshabilita y se muestra «Requiere conexión», sin llamar a la API ni calcularla en el frontend. El resto de datos del snapshot sigue disponible.
- Q: ¿Qué debe ocurrir si FastAPI está disponible, pero PostgreSQL no responde? → A: Mostrar un error claro de base de datos no disponible. Es distinto del modo snapshot local, que muestra los últimos datos generados.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Consultar el entrenamiento en una interfaz web moderna (Prioridad: P1)

La persona abre el dashboard web y consulta Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso. Conserva la información, navegación, filtros, formularios, comparaciones y estados que ya ofrece el producto, en una interfaz adaptable y accesible.

**Por qué esta prioridad**: es la experiencia diaria principal y la que se moderniza. La agenda, el volumen, el estado de recuperación, la carga, el cumplimiento y las recomendaciones ayudan indirectamente a preparar la media maratón; el objetivo, los ritmos y las decisiones de entrenamiento siguen siendo los del plan y del backend.

**Prueba independiente**: recorrer las diez pestañas y las vistas secundarias con fixtures sintéticos, comparar los datos presentados con respuestas de referencia del backend y revisar escritorio, tableta y móvil.

**Escenarios de aceptación**:

1. **Dado** un conjunto sintético completo, **cuando** se recorre cada pestaña, **entonces** aparecen las mismas capacidades y datos disponibles antes de la migración, con navegación y estados de carga, vacío y error comprensibles.
2. **Dado** un ancho de 375 px, tableta o escritorio, **cuando** se consulta cualquier pestaña, **entonces** el contenido se adapta sin scroll horizontal involuntario y conserva las acciones disponibles.
3. **Dado** una preferencia de tema claro u oscuro, **cuando** se cambia el tema, **entonces** colores, contraste, estados y gráficas mantienen una presentación coherente.
4. **Dado** que se cambia de pestaña, **cuando** los datos del backend no han cambiado, **entonces** no se dispara una sincronización de Garmin ni un recálculo de todo el dashboard.

---

### Historia 2 - Consultar métricas, actividades y gráficas sin duplicar reglas deportivas (Prioridad: P1)

La persona explora actividades, detalles, vueltas, series, zonas cardíacas, clima, métricas deportivas, evolución y comparaciones. Las gráficas permiten interpretar datos y reflejan los resultados preparados por el backend.

**Por qué esta prioridad**: la lectura correcta de la carga, la recuperación, el volumen y la evolución ayuda a ajustar la preparación de la media maratón sin introducir cálculos divergentes en la interfaz.

**Prueba independiente**: utilizar fixtures de actividades y respuestas de API; contrastar tablas, valores y series visibles con los contratos y resultados de referencia del backend.

**Escenarios de aceptación**:

1. **Dado** actividades con datos parciales y conexión con FastAPI, **cuando** se buscan, filtran, ordenan o comparan, **entonces** la lista, el detalle y la comparación conservan las opciones disponibles y representan los valores ausentes sin inventar resultados; el resultado de comparar procede de la API.
2. **Dado** una actividad seleccionada, **cuando** se abre su detalle, **entonces** se pueden consultar sus métricas, vueltas, series, zonas y clima que estén disponibles.
3. **Dado** series temporales y categorías devueltas por la API, **cuando** se muestran, **entonces** las gráficas ofrecen unidades, leyendas y alternativas textuales accesibles y no recalculan métricas de negocio.

---

### Historia 3 - Gestionar datos personales a través de la API local (Prioridad: P1)

La persona consulta, crea, modifica o elimina notas, anotaciones de comidas, peso, mediciones de báscula y las operaciones del plan que ya estén disponibles en la interfaz. Recibe confirmación, validación y errores entendibles.

**Por qué esta prioridad**: estas operaciones actualizan información persistente que no puede perderse durante la migración; siguen bajo las defensas locales existentes.

**Prueba independiente**: probar formularios y mutaciones con API simulada y pruebas de contrato, incluidos errores de validación, conflicto de versión, conexión ausente y confirmación de borrado.

**Escenarios de aceptación**:

1. **Dado** una nota o comida existente, **cuando** se crea, edita, consulta por fecha o elimina, **entonces** la operación usa exclusivamente la API local y comunica su resultado sin registrar ni exponer el texto.
2. **Dado** una modificación del plan o un conflicto de versión, **cuando** el backend rechaza o acepta el cambio, **entonces** la interfaz informa el estado y no sobrescribe silenciosamente una versión concurrente.
3. **Dado** una operación destructiva, **cuando** se solicita, **entonces** se pide confirmación antes de enviarla.

---

### Historia 4 - Usar el dashboard y las aplicaciones con snapshots offline (Prioridad: P1)

La persona puede abrir `dashboard.html` directamente como fichero, consultar el snapshot más reciente sin servidor ni internet y utilizar la misma presentación web que en modo conectado. Cordova reutiliza la compilación local; Android nativo y Connect IQ conservan sus salidas y funcionamiento actuales.

**Por qué esta prioridad**: la distribución sin servidor y las aplicaciones móviles son formas vigentes de uso del producto, no modos opcionales que puedan perderse durante la migración.

**Prueba independiente**: abrir una compilación offline con fixture sintético en un navegador sin red ni backend y comprobar navegación, gráficas, antigüedad del snapshot y operaciones deshabilitadas; comprobar además la inclusión de recursos React en Cordova y la validez de los artefactos nativos existentes.

**Escenarios de aceptación**:

1. **Dado** el HTML generado y sus datos sintéticos, **cuando** se abre directamente con `file://` sin backend ni internet, **entonces** se ven la última fecha de snapshot y los datos disponibles, y la navegación y gráficas no realizan peticiones externas.
2. **Dado** el modo snapshot sin conexión, **cuando** se ofrece comparar actividades, **entonces** la acción se deshabilita con el mensaje «Requiere conexión» y no realiza ninguna petición ni cálculo de comparación.
3. **Dado** que el snapshot no permite escrituras, **cuando** se muestran notas, comidas, sincronización u otra operación que requiere conexión, **entonces** se explica y deshabilita claramente esa operación.
4. **Dado** la aplicación Cordova, **cuando** se empaqueta la nueva interfaz, **entonces** usa los mismos recursos locales y no necesita CDN, localhost del ordenador ni un servidor Node en producción.
5. **Dado** Android nativo o Connect IQ, **cuando** se genera el snapshot, **entonces** se mantienen formato, contenido, funcionamiento offline y reglas de privacidad vigentes.

---

### Historia 5 - Mantener y distribuir una única aplicación web (Prioridad: P2)

La persona mantenedora instala dependencias de forma reproducible, genera contratos desde OpenAPI, ejecuta validaciones y arranca el dashboard con los lanzadores existentes. Tras demostrar paridad, se retiran los módulos web legacy sustituidos.

**Por qué esta prioridad**: reduce los costes de mantenimiento sin abrir una segunda aplicación permanente ni alterar el único backend FastAPI.

**Prueba independiente**: instalar con `npm ci`, regenerar y comparar tipos OpenAPI, ejecutar los controles de calidad y empaquetado offline, e inspeccionar consumidores antes de eliminar cada módulo antiguo.

**Escenarios de aceptación**:

1. **Dado** el contrato OpenAPI generado por FastAPI, **cuando** se regeneran los tipos TypeScript, **entonces** coinciden con el contrato y CI detecta diferencias sin actualizar.
2. **Dado** la SPA compilada, **cuando** se abre mediante el lanzador habitual, **entonces** los archivos estáticos son servidos por el proceso local existente y Node no es requisito de producción.
3. **Dado** cada módulo, estilo, generador o prueba legacy, **cuando** se considera retirarlo, **entonces** se verifica que no lo consumen Android, Cordova, Connect IQ, generadores ni comprobaciones antes de borrarlo.

### Casos límite

- Backend apagado, PostgreSQL local no disponible, API accesible sin datos sincronizados, sincronización en curso, timeout, error de red y respuesta parcial.
- PostgreSQL no disponible mediante la API produce un error claro; el modo snapshot local muestra los últimos datos generados y deshabilita acciones que requieren conexión.
- Respuesta HTTP 304 con caché vacía, caché válida, caché obsoleta o cambio concurrente; error 409 de versión y validaciones 4xx.
- Actividad, métrica, vuelta, serie, día del plan, nota, comida o medición ausente, nula, extensa o con contenido malformado.
- Snapshot antiguo, incompleto o incompatible; apertura como `file://`; navegador sin red; comparación deshabilitada con «Requiere conexión»; Cordova sin acceso a los puertos del ordenador.
- Cambio rápido entre pestañas, consultas obsoletas, componente gráfico desmontado durante una petición y redimensionado repetido.
- Tema oscuro, movimiento reducido, teclado/lector de pantalla, zoom y tamaños de pantalla de móvil, tableta y escritorio.
- Contenido de artículos o texto que intenta introducir HTML o scripts.
- Migración interrumpida o vuelta atrás: se conservan los generadores y clientes nativos funcionales hasta completar y verificar la paridad; no se borran datos de la base.

## Auditoría previa del repositorio

Auditoría estática de los ficheros versionados en la rama base, sin abrir `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, snapshots reales ni datos de PostgreSQL. Las capturas, mediciones de rendimiento y pruebas de referencia con fixtures sintéticos quedan como primer trabajo de la implementación, antes de cambiar la interfaz.

### Inventario funcional y correspondencia objetivo

| Área actual | Capacidades observadas | Correspondencia funcional objetivo | Consumidores o límites |
|---|---|---|---|
| Navegación y layout | Diez pestañas, menú desplegable móvil, tema claro/oscuro, vistas por pestaña, estados de conexión y recarga | `app/layout`, navegación de escritorio y móvil, tema y encabezados compartidos | Conservar 375 px sin scroll horizontal; cambiar de pestaña no sincroniza ni relee todo sin necesidad |
| Hoy | Sesión del día/siguiente, recuperación, sueño y métricas diarias, sincronización, recomendación y próxima actividad/competición | `features/hoy` y componentes de sesión, recuperación y sincronización | La recomendación y los valores son del backend |
| Resumen | Veredicto del entrenador, avisos, indicadores, progreso y cumplimiento semanal, evolución, volumen y pasos/calorías | `features/resumen` y componentes de métricas y evolución | Mantener cifras y textos entregados por FastAPI |
| Agenda | Calendario, navegación por fecha/semana, actividad y recuperación, resumen y detalle del día | `features/agenda`, calendario y ficha diaria | Mantener colores y significado de fases/tipos |
| Forma | VO2 máx., VFC, estado y equilibrio de carga, predicciones, umbral de lactato, zapatillas/desgaste, recuperación y peso relacionado | `features/forma` y gráficas deportivas | Sin reglas de negocio duplicadas |
| Actividad | Listado, búsqueda, filtro por periodo/tipo, ordenación, KPIs, detalle, ritmo, FC, vueltas, series, zonas y clima | `features/actividad`, tabla/filtros, detalle y comparador | La comparación usa FastAPI; en snapshot se deshabilita y muestra «Requiere conexión» |
| Plan | Calendario semanal, sesiones, pasos, competiciones, objetivos y cumplimiento | `features/plan` | El plan y sus cálculos provienen del backend; no copiar valores personales al código |
| Nutrición y comidas | Calendario, calorías, carbohidratos, menús y CRUD de agenda de comidas/anotaciones | `features/nutricion` y `features/comidas` dentro del dominio funcional de nutrición | Las escrituras solo por API local; textos privados fuera de logs y fixtures |
| Notas | Consulta por fecha y CRUD de notas con validación | `features/notas` | En offline solo lectura del snapshot; API local en modo conectado |
| Peso | Evolución, composición corporal, diferencias e historial de peso/báscula | `features/peso` y gráficas | Datos de salud no salen del equipo ni aparecen en fixtures |
| Artículos | Índice, lectura estructurada, tablas/fichas y enlaces a sesiones | `features/articulos` | Contenido renderizado de forma segura, sin HTML activo |
| Comparación | Selección de dos actividades, filtros, métricas, diferencias, resumen/copiar y modo local | `features/actividad` y comparador | Se audita separadamente su funcionamiento sin API |
| Cliente HTTP | `/api/v1/`, `X-Notas`, credenciales omitidas, errores, ETag/If-None-Match y lectura 304 | `api/client`, consultas/mutaciones y caché de TanStack Query | Conservar defensas de FastAPI y definir explícitamente qué devuelve la consulta en 304 |
| Gráficas | SVG manual de barras/líneas, tooltips y adaptación al tamaño | Componentes compartidos basados en ECharts, series preparadas por backend y alternativa textual | Eliminar solo después de comprobar todos los usos de `ui/*.js` |
| Ensamblado y snapshots | `frontend/ensamblar.py`, plantilla HTML, servidor estático, snapshot HTML y exportación JSON | Build conectado y salida offline embebida de React; snapshot calculado por backend y representado por frontend | El HTML debe abrirse directamente; sin recursos remotos, CDN ni servicio Node de producción |
| Android/Cordova/Connect IQ | Cordova usa HTML local; Kotlin/Compose y Connect IQ consumen JSON offline | Cordova comparte la interfaz compilada; Android nativo y reloj conservan contratos y funcionamiento | `ui/*.js` tiene consumidores nativos y de pruebas; no retirarlos sin migrar esos consumidores y comprobar paridad |
| Lanzadores y CI | BAT coordinan API/página, regeneración y aplicaciones; `comprobar.py`, pruebas Python/Node y GitHub Actions | Lanzadores de desarrollo/producción y distribución estática, CI npm y pruebas existentes adaptadas | Mantener puertos y comandos cuando sea posible; Node solo en desarrollo, build y CI |

### Componentes, dependencias y cálculos encontrados

- Páginas actuales: `hoy`, `resumen`, `agenda`, `forma`, `actividad`, `comparar`, `plan`, `articulos`, `nutricion`, `nutricion-calendario`, `comidas`, `notas`, `apuntes` y `peso`; la plantilla y `dashboard.js` montan navegación y vistas.
- Componentes actuales: `base`, `detalle`, `graficos`, `mobile`, `navegacion` y `vistas`; estilos separados en `dashboard.css` y `mobile.css`.
- Datos/consultas: `frontend/src/http/client.js` y `api.js`; rutas observadas para health, dashboard, vistas, comparación, sincronización, notas, comidas, plan, peso y báscula.
- Cálculos JavaScript encontrados en `ui/actividad.js`, `agenda.js`, `articulos.js`, `comidas.js`, `comparar.js`, `forma.js`, `nutricion.js`, `peso.js`, `plan.js`, `resumen.js` y `salud.js`. El plan de migración debe distinguir presentación/formato de negocio y conservar los módulos aún consumidos por Kotlin, Connect IQ o pruebas.
- Pruebas existentes visibles: `frontend/tests/test_lanzador.py`, `test_ensamblar.py`, `http-client.test.js`, `dashboard-regression.js`, `offline-regression.js`, `pagina_offline.py`, servidor sintético y pruebas backend unitarias, integración, contrato, snapshots y golden. `comprobar.py` gobierna topología, contrato, regresión, APK, Android, reloj y CI.
- Integraciones de API presentes: `dashboard`, `vistas`, `notas`, `comidas`, `peso`, `bascula`, `plan` y `sync`; schemas y servicios permanecen en FastAPI. `docs/openapi-v1.json` es un contrato generado/comprobado del backend.
- Dependencias cruzadas: `generar_dashboard.py` produce el HTML y snapshots para Cordova, Android y Connect IQ; `android/paridad.json` gobierna tarjetas nativas; las comprobaciones Python/Node importan o validan varios módulos de `ui/`.

### Matriz detallada de interacciones observadas

| Pestaña o flujo | Interacciones y datos que deben conservarse | Visualizaciones actuales que requieren equivalencia |
|---|---|---|
| Navegación global | Abrir/cerrar menú compacto, Escape y foco, cambio de pestaña, volver arriba, alternar tema y conservar preferencia local, recarga fresca, sync manual con estado/progreso/resultado, reintentar API | Estado de carga, error y sincronización; sin nueva llamada completa al cambiar pestaña si ETag indica que no cambió |
| Hoy | Entrenamiento de hoy o siguiente, resumen de recuperación, sueño, VFC, FC en reposo, sincronización y siguientes sesiones | Barras de sueño; serie temporal de VFC y FC en reposo |
| Resumen | Veredicto y avisos, recomendación, cumplimiento y volumen semanal planificado/real, pasos y calorías con alternancia tabla/gráfica, evolución de umbral | Volumen semanal; pasos/calorías; evolución de lactato |
| Agenda | Cambiar semana y avanzar 30 días, elegir un día, abrir ficha de sesión/actividad, leer recuperación, resumen y estado de cumplimiento | Calendario semanal/diario con estados semánticos; resumen de actividad del día |
| Forma | Cambiar periodo de recuperación, abrir actividades relacionadas, consultar métricas de Garmin, material y desgaste | VO2 máx.; predicciones; sueño/recuperación y pasos/calorías; series de ritmo, FC y eficiencia de actividad |
| Actividad | Buscar por nombre/tipo/lugar; seleccionar periodo y tipo; ordenar por fecha, distancia, duración o calorías; elegir unidad de volumen; cargar más; abrir ficha; seleccionar dos actividades conectada y salir del modo comparación | Volumen por periodo; calendario de actividad; ritmo y otras series disponibles en detalle; comparación con valores/diferencias y resumen copiable desde FastAPI |
| Detalle de actividad | Volver/cerrar con botón, fondo o Escape; consultar resumen, distancia, tiempo, ritmo, FC, zonas, vueltas, series, clima y series de ritmo/FC/cadencia/potencia/elevación si existen | Series temporales y tablas de vueltas/series; valores nulos diferenciados de cero |
| Plan | Navegar calendario, semana y competición, abrir día/actividad/sesión, consultar pasos, cumplimiento y objetivos existentes | Calendario y volumen planificado/real; sin recalcular el plan en el cliente |
| Nutrición | Consultar menús, calorías y carbohidratos; cambiar fecha/calendario; crear comida por fecha y momento; guardar borrador durante la edición; validar; guardar, cancelar, editar y borrar | Evolución nutricional que ya se muestra; cualquier objetivo se presenta según el dato del backend |
| Notas | Consultar por fecha, crear, editar, cancelar, borrar con confirmación, validar longitud y reintentar errores conservando el texto pendiente | Listado/agenda por fecha; no añadir datos sensibles a los tooltips o logs |
| Peso | Consultar historial y comparar mediciones respecto a la anterior; alternar series corporales existentes | Evolución de peso y composición, con huecos y objetivos recibidos del backend |
| Artículos | Abrir índice, leer contenido, volver, seguir referencia a sesión/día y visualizar tablas como fichas adaptadas | Tablas de contenido preservadas como lectura accesible, no como métricas recalculadas |

Las gráficas a revisar individualmente incluyen sueño, VFC/FC en reposo, volumen semanal, pasos, calorías, umbral de lactato, VO2 máx., predicciones, ritmo, FC, eficiencia/metros por latido, volumen y calendario de actividades, vueltas/series, comparación y composición corporal. La matriz final añadirá toda serie que se encuentre en los fixtures o en las páginas al capturar la referencia sintética.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La aplicación web DEBE sustituir el conjunto de páginas Vanilla por una SPA React y TypeScript strict compilada con Vite, y ser el único frontend web operativo cuando se cierre la migración.
- **FR-002**: La SPA DEBE conservar las diez pestañas, vistas secundarias, contenido, formularios, filtros, ordenación, navegación por fechas, comparaciones, estados e interacciones inventariadas en esta especificación; no se elimina ninguna capacidad vigente sin aprobación expresa.
- **FR-003**: El frontend DEBE ser una capa de presentación: obtener toda información persistida o de negocio desde FastAPI `/api/v1/`, y no acceder a PostgreSQL, Garmin Connect, credenciales ni calcular reglas deportivas, planes, recomendaciones o métricas de negocio.
- **FR-004**: Los tipos del cliente DEBEN generarse desde el OpenAPI producido por FastAPI y consumirse mediante un cliente REST tipado. CI DEBE detectar tipos desactualizados. El frontend DEBE conservar `/api/v1/`, `X-Notas`, validación Host/Origin, CORS y capacidades vigentes.
- **FR-005**: La caché del cliente DEBE mantener coherencia ante ETag, `If-None-Match` y 304; una respuesta 304 nunca DEBE interpretarse como un cuerpo vacío ni borrar una respuesta válida. Las escrituras y conflictos DEBEN actualizar o invalidar las consultas afectadas.
- **FR-006**: La interfaz DEBE distinguir backend no disponible, base de datos no disponible, datos no sincronizados, validación, error de red, conflicto, dato desactualizado, sincronización y modo offline.
- **FR-007**: La aplicación DEBE proveer presentación responsive de escritorio, tableta y móvil, tema claro/oscuro, español es-ES, unidades del proyecto, teclado, foco visible, semántica, contraste, movimiento reducido y alternativas accesibles para gráficas, con objetivo WCAG 2.2 AA.
- **FR-008**: Las gráficas deportivas existentes y requeridas DEBEN migrarse a componentes ECharts reutilizables para las series proporcionadas por el backend, con unidades y valores nulos correctos, tooltips, leyendas, adaptación al tamaño y liberación de recursos al desmontar.
- **FR-009**: El backend DEBE seguir generando los snapshots. La salida offline HTML DEBE poder abrirse como fichero local sin servidor ni red, mostrar la fecha real del snapshot y deshabilitar con explicación las operaciones que requieren conexión.
- **FR-010**: La salida offline y Cordova DEBEN usar recursos empaquetados localmente sin CDN, telemetría ni recursos de terceros en ejecución; no DEBEN intentar llegar al localhost del ordenador desde el móvil. La estrategia de build DEBE ser compatible con `file://` y Cordova.
- **FR-011**: Android nativo Kotlin/Compose y Connect IQ DEBEN conservar sus funciones, contratos de snapshot, carácter offline y generación. Cordova continuará inicialmente en Cordova; la migración a Capacitor queda fuera de alcance.
- **FR-012**: Los lanzadores existentes DEBEN permitir abrir la aplicación compilada con las operaciones habituales, detección clara de puertos ocupados y cierre de procesos; Vite se reserva para desarrollo. Node no será requisito del servidor de producción.
- **FR-013**: La retirada de HTML, CSS, JS, ensamblado o dependencias legacy DEBE ocurrir solo tras demostrar paridad de la superficie web correspondiente y verificar/migrar sus consumidores en Android, Cordova, Connect IQ, generadores y pruebas. Al cierre habrá un solo frontend web operativo.
- **FR-014**: El contenido de artículos y datos textuales DEBE renderizarse de forma segura; no se incluirán secretos, registros con datos sensibles, analytics, fuentes remotas ni peticiones de información deportiva a servicios externos.
- **FR-015**: La instalación, generación, compilación, ejecución y validación del frontend DEBEN ser reproducibles en Windows y CI mediante `npm ci`, lockfile versionado y controles de TypeScript strict, lint, formato, pruebas, build, accesibilidad, contrato y offline.
- **FR-016**: La migración DEBE mantener el acceso a la API en loopback y las defensas actuales; no expondrá FastAPI a la red, no rediseñará innecesariamente el backend y no cambiará algoritmos ni modelo de datos deportivos.
- **FR-017**: El stack web DEBE usar React, TypeScript strict, Vite, Tailwind CSS, shadcn/ui, Radix UI cuando corresponda y Lucide React; DEBE distribuirse como archivos estáticos sin Next.js, SSR, microfrontends ni backend Node.js.
- **FR-018**: El acceso a datos DEBE usar TanStack Query, tipos generados desde OpenAPI con `openapi-typescript`, cliente `openapi-fetch` y navegación React Router. Las gráficas DEBEN usar Apache ECharts con importación selectiva; TanStack Table, React Hook Form y Zod se incorporarán solo donde lo requiera el inventario.
- **FR-019**: La calidad del frontend DEBE comprobarse con Vitest, React Testing Library, Playwright, pruebas automatizadas de accesibilidad, ESLint, Prettier y TypeScript strict; `package-lock.json` DEBE permitir instalaciones repetibles mediante `npm ci`.
- **FR-020**: El código DEBE organizarse por funcionalidades y mantener separadas presentación, API, proveedores conectado/offline, componentes comunes y utilidades. DEBE evitar `any` indiscriminado, dependencias circulares, estado servidor duplicado, manipulación DOM manual y abstracciones sin necesidad demostrada.

### Datos implicados *(si el cambio toca datos)*

- **Dashboard y vistas**: datos preparados por `dashboard_service.py` y servicios de vistas de FastAPI; no se convierten en reglas del cliente.
- **Actividad y comparación**: respuestas y detalles de actividad expuestos por la API; la comparación se obtiene mediante FastAPI y requiere conexión. El snapshot no incluye resultados de comparación y la interfaz comunica su indisponibilidad offline.
- **Nota, Comida, Peso, Medición de báscula y Plan**: modelos Pydantic/OpenAPI y API v1 existentes; sus persistencias no cambian de propietario ni se escriben directamente desde la SPA.
- **Snapshot offline**: salida JSON/HTML generada por el backend, con marca temporal y datos disponibles; el frontend la representa y no deriva métricas deportivas.
- **Contratos TypeScript**: artefactos generados de OpenAPI, sin definición manual paralela de esquemas del backend.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: La matriz de trazabilidad cubre el 100 % de las funcionalidades actuales detectadas en las diez pestañas, sus vistas, formularios, filtros, gráficas, peticiones, salidas offline y consumidores móviles; cada fila apunta a una capacidad React o a una excepción aprobada.
- **SC-002**: Con fixtures sintéticos, las diez pestañas y sus flujos principales tienen pruebas de paridad; las cifras y recomendaciones coinciden con las respuestas de referencia del backend y no aparecen errores inesperados de consola ni de red.
- **SC-003**: El HTML offline abre mediante `file://` en navegador real sin servidor, backend ni internet; la navegación y las gráficas disponibles funcionan, el snapshot muestra su fecha, las escrituras quedan deshabilitadas y la comparación muestra «Requiere conexión» sin solicitudes. La prueba registra cero solicitudes a dominios externos.
- **SC-004**: Las respuestas 200, 304, errores de red, validación y conflicto conservan los datos válidos y presentan el estado correcto; la prueba cubre caché vacía y poblada.
- **SC-005**: En anchos de 375 px, tableta y escritorio, ninguna pestaña genera desbordamiento horizontal involuntario; tema claro y oscuro tienen pruebas visuales reproducibles con datos sintéticos.
- **SC-006**: La validación automatizada de accesibilidad no reporta infracciones críticas o graves en las páginas principales y existe una revisión manual documentada de teclado, foco, contraste y gráficas para el objetivo WCAG 2.2 AA.
- **SC-007**: Se registra antes de la migración y después de cada fase el mismo conjunto de métricas sintéticas de compilación, arranque, carga inicial, cambio de pestaña, gráficas, filtrado, solicitudes, tamaño de recursos y memoria en móvil. La mediana de cinco ejecuciones comparables de cada flujo principal no debe empeorar más del 10 % frente a la referencia. No se declara una mejora sin medición.
- **SC-008**: `npm ci` seguido de generación OpenAPI, TypeScript strict, ESLint, formato, pruebas, build y controles offline funciona en CI; un cambio deliberadamente desactualizado en tipos generados hace fallar su control.
- **SC-009**: Las comprobaciones de backend, OpenAPI, seguridad local, Cordova, Android nativo, Connect IQ, lanzadores, documentación y CI quedan en OK o como omitidas con motivo; ninguna omitida se presenta como superada.
- **SC-010**: La retirada final deja una sola aplicación web React, sin ruta operativa del frontend Vanilla sustituido y sin romper consumidores nativos o pruebas que deban mantenerse.

## Aportación indirecta a la media maratón

La modernización no modifica el entrenamiento. Facilita consultar con claridad el plan, el volumen, la recuperación, el cumplimiento y la evolución que el backend ya prepara para el objetivo de media maratón. No propone ritmos, fechas ni objetivos nuevos.

## Supuestos

- El backend FastAPI de la spec 0091 es la fuente de verdad y no requiere ampliaciones salvo que el inventario de capacidades demuestre que una función actual no puede servirse con su contrato existente; cualquier extensión mínima se documentará y aprobará en el plan.
- “Un solo frontend web” permite generar desde React un HTML offline autocontenido, con bibliotecas empaquetadas localmente, además de los archivos estáticos conectados; no se mantiene la interfaz Vanilla como aplicación alternativa.
- La colaboración sigue el principio IX de la constitución: Codex analiza y planifica; Claude Code implementa y verifica. La aprobación del usuario no modifica ese reparto.
- La revisión de rendimiento usará fixtures locales sintéticos representativos, el mismo equipo/navegador y repeticiones comparables; los umbrales se definirán con la evidencia de referencia, no con cifras inventadas.
- El propietario acepta un máximo de 10 % de regresión en la mediana de cinco ejecuciones comparables de cada flujo principal frente a la referencia sintética.
- La comparación de actividades es una operación conectada de FastAPI. En un snapshot offline se deshabilita con «Requiere conexión»; esto no impide consultar el resto del snapshot.
- No se añadirá persistencia en IndexedDB ni Service Worker salvo que el diseño demuestre una necesidad compatible con `file://` y Cordova.

## Datos sensibles *(obligatorio)*

- El producto presenta datos personales de entrenamiento y salud. No se leen ni copian datos reales para auditoría, capturas, fixtures, logs, commits o servicios externos. No se abren `.env`, `.garmin_tokens`, `data/`, `dashboard.html` ni snapshots generados reales.
- Las pruebas y capturas usan exclusivamente datos sintéticos. Los textos de notas y comidas no aparecen en registros. La API y PostgreSQL continúan en loopback y no se amplían los orígenes permitidos.
- No se realizan escrituras en Garmin Connect ni sincronizaciones reales durante validación. La sincronización simulada debe ser local y usar stubs.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Migrar Cordova a Capacitor | Petición explícitamente excluida | baja | pendiente |
| P2 | Reescribir Android nativo o Connect IQ | Petición explícitamente excluida | baja | pendiente |
| P3 | Cambiar algoritmos de entrenamiento, nutrición o recuperación | Fuera del alcance de presentación | baja | pendiente |
| P4 | Añadir autenticación multiusuario, exponer la API fuera de loopback o introducir servicios externos | Restricciones expresas | baja | pendiente |
| P5 | `docs/generar.py` solo reconoce «spec NNNN» en los títulos de commit, no `tipo(NNNN):`; por eso la auditoría marca la 0091 sin commit | Corrección de la ingeniería inversa (2026-12-08) | baja | pendiente |
| P6 | En la web conectada actual no se abre la ficha de una carrera con serie de ritmo (`detalle.js` lee `V.sp` y `/api/v1/vistas` lo da en `V.s.sp`). La ficha React de T032 debe usar la forma de la API; arreglar la web antigua es un cambio aparte | Referencia visual (T004, 2026-12-08) | alta | hecho (spec 0093, T060) |
| P7 | Las apps del móvil (nativa y Cordova) son una foto de los datos y no se actualizan solas porque la API solo escucha en loopback; decidir cómo actualizarlas sin abrir la base | Decisión del propietario (2026-12-09) | media | pendiente |
| P8 | Probar con datos reales tras pasar a `main`: `Abrir dashboard.bat`, `Actualizar dashboard.bat`, compilar la app nativa con `datos.json` y compilar el reloj | Verificación que solo se puede hacer en la instalación | media | pendiente |
| P9 | El aviso «sin datos» de la app nativa se ve casi invisible (texto oscuro sobre fondo oscuro) | Visto al instalar la app sin datos | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-08 — creada en estado `borrador` en la rama `refactor/0093-modernizacion-frontend`, tras revisión de constitución, reglas, estado de Git, specs 0089–0092 y auditoría estática inicial del frontend y consumidores. Pendiente de revisión y aprobación del propietario.
- 2026-12-08 — aclaración aceptada: el presupuesto comparativo de rendimiento permite como máximo un 10 % de regresión en la mediana de cinco ejecuciones comparables por flujo principal (SC-007).
- 2026-12-08 — el propietario aprueba la spec 0093; se autoriza iniciar la planificación técnica. El plan requiere aprobación independiente antes de generar tareas o implementar.
- 2026-12-08 — el propietario aprueba `plan.md`; se autoriza generar tareas y realizar el análisis de coherencia. La implementación permanece pendiente de autorización correspondiente.
- 2026-12-08 — tras informar de que la checklist de calidad conserva 15/16 criterios marcados porque el criterio restante excluye detalles técnicos requeridos por la spec, el propietario autoriza continuar con la spec aprobada. Se mantiene la casilla sin marcar y no se cambia el alcance.
- 2026-12-08 — comienza la preparación de tareas aprobadas en la rama del cambio. Codex completa T001 y T002 como auditoría e inventario; Claude Code será responsable de la implementación conforme al principio IX.
- 2026-12-08 — el propietario aclara que la comparación de actividades requiere conexión; el snapshot la deshabilita con «Requiere conexión» y conserva la consulta offline del resto de los datos. Si FastAPI no puede conectar con PostgreSQL, se muestra un error claro de base de datos no disponible.
- 2026-12-08 — el propietario aprueba el plan revisado, con la comparación conectada y el reparto de roles del principio IX. Se autoriza preparar el handoff a Claude Code para continuar desde T003.
- 2026-12-08 — desviación aprobada por el propietario: TypeScript 5.9 en lugar de 7.x, porque `openapi-typescript` 7 (`^5.x`) y `typescript-eslint` 8 (`<6.1.0`) aún no admiten la 7. Strict no se relaja.
- 2026-12-08 — el propietario aprueba ampliar los esquemas de FastAPI para describir los datos que OpenAPI dejaba como objetos sin forma (dashboard, vistas, plan y comparación), sin cambiar las respuestas (FR-004).
- 2026-12-08 — el propietario pide completar las tareas restantes, con las pruebas largas al final.
- 2026-12-09 — excepción aprobada por el propietario a SC-007: acepta el rendimiento medido de la web nueva, peor que la referencia en más del 10 % (cifras en `evidencias/rendimiento-final.md`). El criterio no cambia y se da por no cumplido; no autoriza push, PR ni merge.
- 2026-12-09 — el propietario confirma en el chat que se complete la retirada de la web anterior (T060). Se conservan los `ui/*.js` que usan la app nativa, las pruebas del backend y `comprobar.py`; solo se retiran `ui/notas.js` y `ui/comidas.js`. No autoriza push, PR ni merge.
- 2026-12-09 — el propietario pide pasar la rama a `main` descartando que las apps del móvil se actualicen solas (P7, spec nueva). Quedan como pendientes P7–P9. La matriz deja FR-011 y FR-012 como Parcial (sin compilar con datos reales ni probar los `.bat` sobre la instalación).
- 2026-12-09 — cerrada por Claude Code: tareas verificadas con datos inventados y CI en verde; SC-007 con excepción aprobada; FR-011 y FR-012 parciales por lo anterior.
- 2026-12-09 — la spec 0095 sustituye parcialmente su modo sin conexión (build offline, snapshot, `pack-offline` y `OfflineIndicator`): la web es solo conectada. El resto de la modernización sigue vigente.
