# Plan de implementación: Modernización integral del frontend

**Carpeta**: `specs/0093-modernizacion-frontend/` | **Fecha**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Rama**: `refactor/0093-modernizacion-frontend`

**Estado del plan**: aprobado por el propietario el 2026-12-08, incluida la aclaración de que la comparación requiere conexión y la transferencia de implementación a Claude Code conforme al principio IX. La integración en `main` sigue requiriendo «pásalo».

## Resumen

Migrar la única interfaz web de Garmin-Claude de Vanilla a una SPA React y TypeScript strict, conservando las diez pestañas, las capacidades conectadas y offline, los clientes móviles y las restricciones de la constitución. La SPA consultará exclusivamente FastAPI v1 mediante tipos generados desde OpenAPI, `openapi-fetch` y TanStack Query. La salida autocontenida reutilizará la misma aplicación React y componentes, con un proveedor conectado o un snapshot generado por el backend. La migración se dividirá por bloques trazables y solo se retirará el frontend previo tras demostrar paridad y verificar sus consumidores.

## Contexto técnico

**Lenguaje/versión**: TypeScript strict y React para la presentación; Python del `.venv` para API, snapshots y herramientas existentes; Kotlin/Compose y Monkey C permanecen en sus proyectos. Node.js 24 LTS será herramienta de desarrollo, build y pruebas, nunca requisito del servidor de producción.

**Dependencias principales**: Vite 8.x, React 19.x, TypeScript 7.x, Tailwind CSS 4.x, shadcn/ui, Radix UI según necesidad, Lucide React, TanStack Query 5.x, `openapi-typescript` 7.x, `openapi-fetch` 0.x, React Router 7.x y Apache ECharts 6.x. Vitest 5.x, React Testing Library, Playwright 1.65.x, ESLint, Prettier y `npm` con `package-lock.json`. Los parches exactos se fijarán mediante `package-lock.json` cuando se apruebe la implementación y se comprobará compatibilidad conjunta en CI antes de migrar funcionalidades.

**Almacenamiento**: sin cambios al modelo ni a PostgreSQL. FastAPI local, limitado a loopback, es la única puerta a los datos persistidos. Los snapshots JSON son artefactos generados por el backend; no se añade IndexedDB ni Service Worker.

**Pruebas**: pruebas actuales aplicables; Vitest, React Testing Library, Playwright y axe-core para la nueva SPA; generación de snapshots solo con fixtures sintéticos; pruebas de contrato OpenAPI, proveedor offline, `file://`, Cordova y verificaciones existentes de backend, Android, Connect IQ, documentación y Git.

**Plataforma**: Windows 11 y CI. Desarrollo con Vite; distribución conectada estática servida en `127.0.0.1:5180` y API en `127.0.0.1:5182/api/v1/`; dashboard HTML autocontenido abrible mediante `file://`; paquete Cordova local. Swagger permanece en `127.0.0.1:5182/api/v1/docs`.

**Tipo de proyecto**: SPA estática y dashboard offline de producto personal, con backend FastAPI existente y consumidores móviles nativos.

**Objetivos de rendimiento**: referencia sintética anterior a cambios; cinco ejecuciones comparables por flujo principal, mismo navegador y equipo. La mediana no podrá empeorar más de 10 % frente a la referencia según SC-007. No se proclama mejora sin medidas registradas.

**Restricciones**: constitución 3.0.0, privacidad y loopback; no abrir datos reales; no sincronizar ni escribir en Garmin; no alterar algoritmos ni persistencia deportiva; no recursos de ejecución externos; HTML offline autocontenido; web/Cordova comparten la aplicación y salida HTML conforme a la constitución; Android nativo y Connect IQ conservan funciones; Cordova continúa; no se integra en `main` sin autorización.

**Alcance**: `frontend/`, `frontend/tests/`, `frontend/ensamblar.py`, `frontend/serve.py`, las superficies de presentación de `ui/` según consumidores, CLI y lanzadores que compilan/abren el dashboard, fixtures sintéticos, `comprobar.py`, CI, documentación y controles de paridad de Android/Cordova/Connect IQ. Cambios de contrato FastAPI solo si el inventario prueba una brecha y con aprobación conforme al alcance.

## Comprobación de la constitución antes de investigar

| Principio | Resultado | Aplicación a este cambio |
|---|---|---|
| I. La media maratón manda | Cumple | La modernización permite consultar plan, carga y recuperación; no propone ni calcula entrenamiento. |
| II. Privacidad de los datos de salud | Cumple | Solo fixtures inventados, API en loopback, sin credenciales, datos reales, telemetría ni recursos de terceros. |
| III. Decide el usuario | Cumple | Spec aprobada; plan sujeto a aprobación independiente; sin integración, push ni merge autorizados. |
| IV. En español | Cumple | Interfaz, documentación, tareas y commits en español; nombres técnicos conservan convenciones. |
| V. Un solo sitio para cada dato | Cumple | PostgreSQL/API y servicios de backend siguen siendo la fuente de verdad; cliente solo presenta. |
| VI. Una interfaz, todas las salidas | Cumple con verificación de diseño | El build autocontenido React servirá web y Cordova; mismo código/componentes para proveedor API y snapshot. No se añadirá otra aplicación web. Se probará apertura `file://`. |
| VII. Verificado y documentado | Cumple | Toda eliminación requiere evidencia de paridad y consumidores; verificaciones no ejecutadas quedarán pendientes. |
| VIII. Control de versiones con Git | Cumple | Rama de cambio correcta, hooks activos, commits por fichero, sin comandos destructivos ni integración autorizada. |
| IX. Colaboración entre agentes | Cumple | Codex analiza y planifica; Claude Code implementa y verifica. La transferencia se prepara mediante `handoff.md` versionado y comprobado conforme a `AGENTS.md`. |

## Investigación y decisiones

La investigación de compatibilidad y las alternativas están documentadas en [research.md](research.md). La decisión de arquitectura usa una aplicación React común con adaptadores de datos conectados y de snapshot, compilación web estática autocontenida y distribución offline de un HTML con dependencias embebidas localmente. La implementación deberá probar el bundle real en Edge/Chrome mediante `file://`; no se considerará válido inferir compatibilidad por la configuración de Vite.

### Política de versiones

Las versiones principales indicadas son las líneas estables consultadas en documentación oficial a 2026-12-08. El primer bloque de implementación fijará los parches compatibles exactos mediante `npm install` y lockfile. Antes de iniciar la migración de pantallas se exigirá `npm ci`, build conectado, build offline y pruebas mínimas en CI con Node.js 24 LTS. Si un peer dependency bloquea TypeScript 7 o Vite 8, no se relajará strict ni se usará una beta: se propondrá una línea estable compatible y se documentará la desviación en la spec antes de continuar.

### Contratos y datos

La API actual y `docs/openapi-v1.json` son la referencia. Los tipos generados se compararán en CI contra el OpenAPI producido por FastAPI. No se crea `data-model.md` porque el plan no prevé cambios de persistencia ni entidades de negocio. No se crea una ampliación de `contracts/` en esta fase: la generación TypeScript consumirá el OpenAPI existente; si el inventario identifica una capacidad que no pueda conservarse, se detendrá el bloque afectado, se documentará el cambio mínimo de contrato y se actualizarán spec/plan con aprobación antes de modificar el backend.

La caché ETag se diseñará en el adaptador de API: conservará por URL la respuesta JSON validada y su ETag; añadirá `If-None-Match` en una revalidación; ante 304 reutilizará el JSON en caché como resultado exitoso para TanStack Query, sin intentar parsear un cuerpo vacío ni sustituir datos; un 304 sin entrada válida será un error de protocolo recuperable con reintento sin validador. Las mutaciones invalidarán claves afectadas y los `AbortSignal` de Query se pasarán al cliente HTTP.

### HTML offline y Cordova

En el modo snapshot, comparar actividades no está disponible: se muestra «Requiere conexión» y la aplicación no intenta conectarse a FastAPI. La indisponibilidad de PostgreSQL cuando FastAPI sí responde se representa con un error explícito de base de datos.

El empaquetado mantendrá una sola implementación React: se generará una salida de una sola página con CSS y JavaScript embebidos y un bloque JSON de snapshot seguro; el proveedor offline leerá ese bloque, mostrará su marca temporal y bloqueará escrituras. La salida conectada usará FastAPI; el modo `file://` nunca construirá ni llamará a `localhost`. Cordova recibirá el artefacto autocontenido con el snapshot disponible. Las rutas offline deberán funcionar bajo `file://` (enrutamiento compatible con la ruta del fichero, sin depender de rewrites del servidor). Un script de empaquetado, si resulta necesario, pertenecerá a `frontend/` y no contendrá cálculos de negocio.

El CLI backend conservará la generación de snapshots. El límite exacto entre generación de snapshot y empaquetado HTML se concretará en la primera fase a partir de `backend/app/cli/generar_dashboard.py`, `frontend/ensamblar.py`, Cordova y los consumidores nativos. No se cambiarán formatos existentes de snapshot ni se retirarán `ui/*.js` que Android, reloj o pruebas sigan consumiendo.

## Comprobación de la constitución después del diseño

| Principio | Resultado | Revisión posterior al diseño |
|---|---|---|
| I. La media maratón manda | Cumple | No se cambia objetivo, plan, recomendación ni lógica de entrenamiento. |
| II. Privacidad de los datos de salud | Cumple | Snapshot solo local; los artefactos de prueba usan fixtures sintéticos; no se abre ni comparte la API. |
| III. Decide el usuario | Cumple | Se espera aprobación explícita de este plan antes de generar tareas. Implementación e integración son puertas diferentes. |
| IV. En español | Cumple | Documentación, interfaz y mensajes de commit permanecen en español. |
| V. Un solo sitio para cada dato | Cumple | Ninguna métrica deportiva se deriva en React; el backend conserva propiedad y persistencia. |
| VI. Una interfaz, todas las salidas | Cumple con riesgo verificable | React comparte componentes y salida autocontenida web/Cordova; modo API y modo snapshot son proveedores. `file://` y Cordova son gates previos a retirar salida vigente. |
| VII. Verificado y documentado | Cumple | Cada fase y retirada exige comprobaciones y evidencia registradas; lo no ejecutado queda pendiente. |
| VIII. Control de versiones con Git | Cumple | Se conserva rama `refactor/0093-modernizacion-frontend`, hooks activos y commits por fichero; sin acciones en `main`. |
| IX. Colaboración entre agentes | Cumple | Codex realiza análisis y planificación; Claude Code implementa, prueba, documenta y cierra según el handoff manual. |

La aclaración del propietario cierra la decisión de comparación offline: se deshabilita con un mensaje y no requiere extensión de API/snapshot. La revisión de este plan queda pendiente de aprobación; las versiones exactas de parche y la prueba integrada de construcción se fijarán en el bloque de infraestructura, y cualquier incompatibilidad se documentará antes de migrar funcionalidad.

## Estructura

### Documentación de esta spec

```text
specs/0093-modernizacion-frontend/
├── spec.md
├── plan.md
├── research.md
├── quickstart.md
├── checklists/requirements.md
├── contracts/                 # solo si se demuestra y aprueba una brecha de API
├── data-model.md              # no aplica: no se prevé cambio de persistencia
└── tasks.md                   # se generará después de la aprobación de este plan
```

### Código del proyecto

```text
frontend/
├── package.json / package-lock.json
├── vite.config.ts / tsconfig*.json / eslint.config.js
├── index.html
├── src/
│   ├── app/                    # providers y rutas
│   ├── api/                    # OpenAPI generado, cliente y errores
│   ├── components/             # diseño, layout y ECharts
│   ├── features/               # hoy, resumen, agenda, forma, actividad, plan,
│   │                           # nutrición, peso, artículos y notas
│   ├── offline/                # provider de snapshot y modo de salida
│   ├── hooks/ / utils/ / styles/
│   └── main.tsx
├── scripts/                    # build/autocontenido si la prueba lo requiere
└── tests/                       # unit, integración, e2e, visual y fixtures sintéticos
backend/app/cli/                 # generación de snapshot y lanzamiento si aplica
frontend/ensamblar.py            # retirada/adaptación solo tras paridad probada
ui/                              # conservar consumidores nativos probados
android/                         # paridad de tarjetas y paquete Cordova
comprobar.py / .github/workflows/ # guardas de contrato, legacy y calidad
```

**Decisión de estructura**: SPA única por funcionalidades en el repositorio existente; el cliente HTTP generado queda separado del dominio visual; proveedores conectados/offline implementan contratos comunes de presentación; componentes compartidos no importan lógica de negocio. Se conservarán temporalmente ensamblador y frontend previos durante la migración, sin mantenerlos al cierre como producto alternativo. Sus consumidores se eliminarán o migrarán únicamente con prueba de paridad.

## Fases de implementación previstas

1. **Auditoría y referencia**: validar inventario frente a la implementación actual sin abrir artefactos con datos reales; registrar pruebas y capturas con fixtures sintéticos, comportamiento, peticiones, consumidores, matriz de trazabilidad y mediciones base. Resolver además el pipeline real de snapshot/HTML/Cordova.
2. **Infraestructura**: incorporar React, TypeScript strict, Vite, Tailwind, shadcn/Radix/Lucide y herramientas de calidad con Node 24; fijar lock; configurar desarrollo conectado y artefacto estático, pruebas y control de bundles.
3. **API y datos**: generar tipos desde el contrato local derivado de FastAPI; cliente openapi-fetch; caché TanStack Query, claves, cancelación, respuestas 304, errores discriminados y proveedores API/snapshot.
4. **Diseño y navegación**: tokens, temas, layout responsive, navegación desktop/móvil/tablet, foco/teclado y componentes comunes; verificar 375 px antes de migrar vistas.
5. **Migración por dependencias**: layout y estado común; Hoy/Resumen; Agenda/Forma; Actividad/detalle/comparación conectada; Plan; Nutrición/Peso; Artículos/Notas. Cada bloque tendrá matriz, pruebas sintéticas y revisión visual antes del siguiente; el snapshot informa que la comparación requiere conexión.
6. **Gráficas**: biblioteca ECharts con importación selectiva y API de componentes; migrar toda la lista inventariada, comprobar nulos, unidades, tabla alternativa, tema y liberación de instancias.
7. **Offline y clientes**: build autocontenido, snapshot backend, apertura `file://`, cero red externa, compatibilidad Cordova; conservar y verificar Android nativo y Connect IQ; actualizar lanzadores y cierres.
8. **Validación integral**: paridad de cada fila, contratos, ETag/304, navegadores, pruebas visuales, accesibilidad automatizada y manual, rendimiento frente a baseline, seguridad, instalación limpia, CI y documentación.
9. **Retirada legacy**: solo después de todos los gates anteriores; revisar cada referencia a `frontend/src`, `ui/`, ensamblador, scripts y assets; migrar o mantener utilidades nativas comprobadas; retirar rutas operativas obsoletas sin borrar historial.
10. **Cierre**: auditoría de trazabilidad, pruebas y CI; actualizar artefactos y criterios; tareas solo se marcarán `[X]` con evidencia ejecutada; entregar informe y esperar autorización de integración.

## Puertas de calidad y decisión

- No se inicia el siguiente bloque de vistas hasta que build, TypeScript strict, lint y pruebas del bloque anterior estén verdes.
- No se elimina frontend legacy hasta prueba de paridad al 100 % del inventario y consumidor sin migrar igual a cero o explícitamente conservado.
- La salida offline debe pasar Playwright en navegador real desde `file://`, con red interceptada y backend ausente; verificar cero solicitudes HTTP externas, no solo el proveedor en una prueba unitaria.
- El modo conectado debe conservar puerto, seguridad de origen y cabecera API. Swagger y OpenAPI se comprueban sin exponer FastAPI a la LAN.
- El umbral SC-007 se aplica a flujos comparables; si una regresión supera el 10 %, se corrige o se lleva una propuesta de ajuste al propietario antes de cerrar.
- La CI informa por separado pruebas pasadas, fallidas y omitidas con causa; ninguna omisión se cuenta como aprobación.

## Riesgos principales y rollback

| Riesgo | Mitigación y evidencia de salida | Reversión del bloque |
|---|---|---|
| Diferencia entre OpenAPI publicado y capacidades Vanilla no descritas | Auditoría endpoint/función y pruebas de contrato antes de migrar; cualquier brecha vuelve a revisión SDD. | Mantener bloque React sin activar; revertir commits propios del bloque mediante commits inversos, sin reescribir historial. |
| HTML autocontenido demasiado grande o incompatible con `file://` | Medir baseline, tamaño y arranque; prueba de navegador real con offline completo; optimizar importación selectiva sin partir recursos requeridos offline. | Mantener generador actual y no retirar su consumidor hasta que la nueva salida pase. |
| Acoplamiento de `ui/*.js` con Android/Connect IQ | Búsqueda de referencias y pruebas de consumidores antes de cada eliminación; conservar módulos de cálculo sin DOM mientras sean requisito nativo. | Reponer por commit revertido o conservar módulo compartido con API documentada. |
| Desfase de caché al recibir 304 o conflicto | Pruebas con caché vacía/poblada, mutación y ETag simulado; mantener JSON cacheado como resultado en 304. | Desactivar revalidación condicional en el adaptador hasta corregir, preservando API y vista. |
| Regresión de paridad, accesibilidad o rendimiento | Matriz al 100 %, fixtures y baseline reproducibles, Playwright/axe y revisión manual. | No activar migración de la siguiente función ni retirar la antigua; revertir solo la fase fallida. |
| Incompatibilidad de tooling vigente | Compatibilidad en proyecto mínimo y npm ci en Windows/CI antes de la migración funcional; actualizar propuesta SDD si exige cambiar de línea principal. | Congelar la migración funcional hasta acordar la desviación; conservar commits de infraestructura aislados. |

La reversión nunca usa `git reset`, `clean`, `rebase` o reescritura. La estrategia de salida es mantener el dashboard actual sin cambios hasta tener una entrega React funcional y aprobada; posteriormente revertir commits específicos con commits nuevos si una regresión detectada antes de integración lo exige. No se mezclan en `main` sin «pásalo».

## Seguimiento de complejidad

No se identifica incumplimiento de la constitución en esta revisión. La compilación offline autocontenida, los dos proveedores y la separación por funcionalidades son necesarios para cumplir simultáneamente salida `file://`, FastAPI único y paridad web/Cordova. No se añaden gestores globales de estado, almacenamiento offline nuevo ni backend adicional. Codex no implementará código de producción; la fase de implementación corresponde a Claude Code.
