# Plan de implementación: Rediseño visual premium de Garmin-Claude

**Carpeta**: `specs/0094-diseno-premium/` | **Fecha**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Estado del plan**: pendiente de aprobación del propietario

**Entrada**: la especificación aprobada `specs/0094-diseno-premium/spec.md`

## Resumen

Rediseñar visualmente el frontend React existente para reproducir primero la vista Hoy de la referencia aprobada y, tras la aprobación visual humana de Hoy, extender el lenguaje a las otras nueve secciones. Se mantienen los contratos de FastAPI, los datos y cálculos del backend, las capacidades offline y la arquitectura de la spec 0093. Los cambios de código de producto quedan limitados a `frontend/`; no se modifican Android, Connect IQ ni otros clientes nativos. Para hacerlo compatible con la constitución, la spec aprobada incluye una excepción limitada al principio VI que se deberá registrar antes de iniciar la implementación.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: React 19.3 y TypeScript 5.9 en modo strict; CSS/Tailwind 4; Python del `.venv` solo para las comprobaciones y herramientas existentes. Se conserva Kotlin/Compose y Monkey C sin editar sus proyectos.

**Dependencias principales**: se mantienen Vite, Tailwind, shadcn/Radix, Lucide React, Apache ECharts, TanStack Query, React Router, openapi-typescript, openapi-fetch, Vitest, React Testing Library, Playwright, axe-core, ESLint y Prettier según `frontend/package.json`. No se añade dependencia JavaScript. Inter se incorpora como recurso tipográfico local con su licencia; no se consulta CDN.

**Almacenamiento**: sin cambios. PostgreSQL local y esquema `garmin` son la fuente persistente; FastAPI `/api/v1/` sigue siendo el único acceso conectado. No cambian tablas, snapshots, contratos ni algoritmos.

**Datos disponibles**: `Vistas.forma.vo2`, `Vistas.forma.estado.filas` y `Vistas.salud.recuperacion` ya exponen VO₂, carga aguda/crónica, sueño, VFC, Body Battery y recuperación. Hoy puede presentar los campos existentes; solo los valores ausentes se mostrarán como no disponibles. No se modificarán esquemas ni se derivarán métricas en React.

**Pruebas**: pruebas actuales de `frontend/tests/`; Playwright, axe-core y capturas visuales con fixtures; benchmark `frontend/tests/performance/benchmark.cjs`; comprobaciones existentes de API, topología, offline, Python, documentación y CI. Las verificaciones nativas se ejecutarán solo para detectar regresiones; no se editarán sus fuentes ni datos.

**Plataforma**: Windows 11 y CI. Vite para el frontend conectado; HTML autocontenido por el empaquetador offline existente; Cordova consume la salida React offline. Resoluciones visuales: 1672 × 941, 1920 × 1080, 1440 × 900, 1280 × 800, 1024 × 768, 768 × 1024, 390 × 844, 375 × 812 y 360 × 800.

**Tipo de proyecto**: aplicación web React con salidas autocontenidas y conectadas, un backend FastAPI local y aplicaciones nativas existentes que quedan fuera de los cambios de producto de esta spec.

**Objetivos de rendimiento**: medir antes de modificar `frontend/` con los fixtures, el navegador, el viewport, el freno de CPU y las cinco repeticiones del benchmark 0093. Comparar después las medianas de carga, navegación, gráficas, filtrado, recursos y memoria con esa referencia de `main`. No aceptar una regresión medible; si el ruido impide concluir, repetir el mismo protocolo y documentar la variación. No se abre un objetivo de optimización integral.

**Restricciones**: solo cambios de producto en `frontend/`; sin cambios en backend, Android, Connect IQ ni proyectos Cordova nativos. No escribir en Garmin ni usar datos reales. No crear métricas, algoritmos, contratos o dependencias adicionales. No avanzar más allá de Hoy antes de su aprobación visual.

**Alcance**: `frontend/src/styles/`, `frontend/src/components/layout/`, `frontend/src/components/common/`, `frontend/src/components/ui/`, `frontend/src/components/charts/`, `frontend/src/features/`, recursos locales de fuente y `frontend/tests/` (visual, e2e, integración y rendimiento); artefactos de diseño y capturas sintéticas bajo `specs/0094-diseno-premium/`; documentación y actualización de gobierno indispensables para registrar la excepción aprobada. Ningún cambio de producto en `backend/`, `android/`, `connectiq/`, `apk/` o `ui/`.

## Comprobación de la constitución (Constitution Check)

*Puerta revisada antes de la investigación y después del diseño. La spec y la excepción limitada del principio VI están aprobadas; la modificación documental todavía no se ha aplicado.*

| Principio | Antes de investigar | Después del diseño |
|---|---|---|
| I. La media maratón manda | Cumple: no cambia el plan, ritmos, objetivo ni cálculos. | Cumple: la presentación consulta el entrenamiento vigente sin alterar su significado. |
| II. Privacidad de los datos de salud | Cumple: solo fixtures; no se abre base local, `.env`, `.garmin_tokens`, `data/` ni snapshots personales. | Cumple: las capturas y verificaciones usan exclusivamente datos sintéticos. |
| III. Decide el usuario | Cumple: spec aprobada; plan aún sin aprobación. | Cumple el flujo: tareas e implementación quedan bloqueadas hasta aprobar el plan. |
| IV. En español | Cumple: UI, documentación, evidencias y commits en español. | Cumple; nombres técnicos conservan sus convenciones. |
| V. Un solo sitio para cada dato | Cumple: FastAPI y snapshots conservan la autoridad; React solo presenta. | Cumple: no se cambian datos, contratos ni cálculos. |
| VI. Una interfaz, todas las salidas | Excepción limitada expresamente aprobada en spec 0094. La web y Cordova siguen compartiendo el frontend; Android y Connect IQ no se modifican. | Cumple de forma condicionada: antes de implementar se versionarán la actualización de la constitución y de la regla de interfaz para eximir cambios puramente visuales confinados a React, conservando funciones, tarjetas y datos nativos. La política no se considera actualizada hasta ese cambio. |
| VII. Verificado y documentado | Cumple: el plan define capturas reales, comprobaciones y registro de pendientes. | Cumple: Claude Code verifica y documenta cada resultado; nada no ejecutado se marca como superado. |
| VIII. Git | Cumple: rama `feature/0094-diseno-premium`, hooks activos, commits fichero a fichero y sin publicar. | Cumple; no se integra sin autorización posterior. |
| IX. Colaboración entre agentes | Cumple: Codex prepara spec, plan, tareas y análisis; Claude Code implementa y verifica. | Cumple: aprobación independiente del propietario antes de tareas e implementación. |

**Puerta previa**: no hay bloqueo para preparar este diseño porque el propietario aprobó en la spec 0094 la excepción acotada. Sí hay bloqueo de implementación hasta aprobar `plan.md` y versionar la actualización de gobierno requerida por VI.

## Estructura

### Documentación de este cambio

```text
specs/0094-diseno-premium/
├── spec.md
├── plan.md
├── research.md
├── quickstart.md
├── checklists/requirements.md
├── referencias/hoy-escritorio-oscuro.png
├── referencias/hoy-escritorio-claro.png       # solo después de aprobación
├── referencias/hoy-movil-oscuro.png           # solo después de aprobación
├── referencias/hoy-movil-claro.png            # solo después de aprobación
├── capturas/                                  # capturas reales sintéticas
└── evidencias/                                # rendimiento y validación
```

No se genera `data-model.md` ni `contracts/`: no cambian datos persistidos, API ni snapshot. `quickstart.md` describe cómo ejecutar las validaciones sobre los fixtures existentes.

### Código y límites

```text
frontend/src/styles/             # tokens, tipografía local y temas
frontend/src/components/layout/  # navegación y cabecera React
frontend/src/components/common/  # tarjetas, métricas, estados y controles
frontend/src/components/charts/  # ECharts existentes y presentación accesible
frontend/src/features/           # diez secciones y vistas secundarias
frontend/tests/visual/           # capturas deterministas y comparación
frontend/tests/e2e/              # interacción, responsive, offline y axe
frontend/tests/performance/      # benchmark existente adaptado a la UI React
```

El empaquetador y la generación de snapshot actuales se conservan; se tocarán solo scripts y pruebas que vivan dentro de `frontend/` si hace falta adaptar la salida visual/offline. Android, Connect IQ, proyectos Cordova nativos, API, backend, `ui/` y comprobadores raíz quedan sin cambios de producto.

### Decisiones de diseño

1. Centralizar paletas y demás escalas en `frontend/src/styles/tokens.css`; usar `theme.css` para la aplicación de tokens y conservar `prefers-reduced-motion`.
2. Distribuir la tipografía Inter y su licencia localmente; el CSS conectado carga desde el mismo origen y el build offline incrusta los recursos de fuente (por ejemplo, con el límite de inline de Vite) antes de generar el HTML sin referencias externas.
3. Reutilizar `Card`, `MetricCard`, `Steps`, `Table`, `Drawer`, `ConfirmDialog`, indicadores, `EChart` y las diez páginas existentes. Crear componentes solo para responsabilidades visuales comunes que no cubra el catálogo actual.
4. Mantener títulos, identidad semántica y datos de las tarjetas. VO₂, cargas, recuperación, sueño, VFC y Body Battery se presentan desde `Vistas`; los datos no disponibles permanecen explícitamente ausentes.
5. Usar Lucide React ya instalado en vez de emojis para iconos de interfaz. No introducir otra biblioteca de iconos ni otra instancia de ECharts por vista.
6. Desarrollar Hoy primero. La captura humana aprobada es una puerta: hasta recibir aprobación no se extiende el rediseño a Resumen, Agenda, Forma, Actividad, Plan, Nutrición, Peso, Artículos o Notas.
7. El tema claro y los cuatro estados visuales móvil/tema se presentarán como propuestas, nunca como referencias aprobadas de antemano.

### Fases previstas

**Fase 0 — investigación**

- Confirmar el inventario React, el mapeo de datos disponibles y los consumidores del HTML offline/Cordova sin leer datos personales.
- Capturar el rendimiento base de la versión de `main` con el harness 0093 antes de cambios de frontend.
- Verificar fuente local, versión y licencia Inter, y cómo el empaquetador offline incorpora el recurso.
- Registrar decisiones y límites en `research.md`.

**Fase 1 — diseño**

- Mapear referencia a componentes, tokens, capas y datos actuales; identificar claramente las diferencias de dato que la referencia no pueda obtener.
- Definir capturas, vistas, estados, ocho tamaños, temas y validación accesible en `quickstart.md`.
- Confirmar que no se requiere migración de datos ni cambio de API y reevaluar los nueve principios constitucionales.
- Aprobar la modificación documental limitada del principio VI y de `.claude/rules/interfaz.md` como parte del alcance antes de implementar interfaz.

**Implementación prevista después de aprobar este plan**

1. Preparar la referencia de rendimiento y la automatización visual React.
2. Implementar tokens, tipografía local y elementos de layout compartidos.
3. Implementar Hoy siguiendo la imagen de escritorio oscuro y sus datos reales disponibles.
4. Capturar Hoy en 1672 × 941 y 1920 × 1080; comparar lado a lado; presentar al propietario y detener el avance global hasta su aprobación.
5. Con Hoy aprobado, extender el sistema visual al resto de vistas en grupos trazables.
6. Presentar y aprobar propuestas claras y móvil antes de fijarlas como referencias.
7. Validar ambos temas, ocho resoluciones, capacidades conectadas/offline, accesibilidad, consola, rendimiento y CI con datos sintéticos.
8. Documentar evidencias y dejar handoff para auditoría independiente; no cerrar ni integrar sin autorizaciones posteriores.

## Riesgos y mitigaciones

| Riesgo | Mitigación dentro de la spec |
|---|---|
| Un dato o tendencia de la imagen no existe en el contrato | Usar los campos existentes; mostrar ausencia; documentar brecha y pedir autorización antes de tocar contrato. |
| Una fuente local impide el HTML autocontenido | Empaquetar Inter dentro del CSS offline; verificar cero solicitudes externas y conservar licencia. |
| Fidelidad visual compromete legibilidad o contraste | Medir contraste y hacer la diferencia visible para el propietario antes de aprobarla; no ocultar información funcional. |
| Rendimiento actual tiene variación entre tandas | Capturar cinco repeticiones bajo las condiciones 0093; volver a repetir la misma tanda si el resultado no distingue cambio de ruido. |
| Mantener intactos clientes nativos deja divergencias visuales | Registrar la excepción de VI; conservar funciones, tarjetas y datos, y comprobar que las herramientas semánticas existentes siguen pasando. |
| La pantalla de Hoy dispara trabajo global prematuramente | Hacer que la aprobación visual humana sea una puerta explícita entre fases de tareas. |

## Seguimiento de la complejidad

| Excepción | Por qué hace falta | Alternativa más simple descartada porque |
|---|---|---|
| Principio VI: clientes nativos sin cambios visuales | El propietario limita todos los cambios de producto al frontend. Se mantiene la funcionalidad y equivalencia de datos existente. | Modificar Android/Connect IQ para replicar estilos contradice el alcance aprobado; la excepción queda acotada a rediseños visuales de React y registrada en la constitución antes de implementar. |
| No incluir modelos ni contratos nuevos | La API existente ya contiene los valores usados por la referencia y el cambio es de presentación. | Alterar FastAPI para simplificar componentes duplicaría lógica y cruzaría el límite de alcance. |

## Validación prevista

- `npm --prefix frontend ci`, `typecheck`, `lint`, `format:check`, `test`, `test:e2e` y build conectado/offline.
- Capturas reales Playwright para pantallas, fichas, formularios, diálogos y estados en ocho resoluciones y dos temas, con fixtures sintéticos deterministas.
- axe-core y revisión humana documentada de teclado, foco, lector de pantalla, movimiento reducido, gráficas y tamaño táctil.
- Comparación en navegador de la referencia aprobada y Hoy; aprobación humana bloqueante antes del resto.
- Benchmark antes/después, mismo equipo/navegador/fixture/viewport/CPU/repeticiones; consola y solicitudes de red inspeccionadas.
- Comprobaciones Python y CI aplicables según `quickstart.md`. No se sincroniza Garmin, no se abre la base local y no se usan snapshots personales.
