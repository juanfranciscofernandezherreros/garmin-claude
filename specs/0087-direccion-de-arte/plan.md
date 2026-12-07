# Plan de implementación: Dirección de arte del dashboard

**Carpeta**: `specs/0087-direccion-de-arte/` | **Fecha**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificación aprobada `specs/0087-direccion-de-arte/spec.md`.

**Estado del plan**: pendiente de aprobación del propietario.

## Resumen

Aplicar la dirección de arte en tres entregas verificables. P1 corrige contraste, honestidad de gráficos y navegación móvil; P2 establece un sistema visual común y ordena contenido, tablas y estados; P3 resuelve el acabado de composición, controles y tema. Se conserva un único HTML sin recursos externos, la paridad de la APK de Cordova y la lógica común en `ui/*.js` sin DOM.

No se cambia ningún dato, cálculo ni texto del plan. No se incluyen valores concretos de salud, peso, fechas o ritmos en los artefactos de esta spec.

## Contexto técnico

- **Generación**: `build_dashboard.py` contiene el HTML, los estilos incrustados y parte de los renderizadores.
- **Interfaz compartida**: `ui/mobile.css`, `ui/mobile.js`, `ui/forma.js`, `ui/peso.js`, `ui/actividad.js`, `ui/tipos.js`, `ui/plan.js` y `ui/nutricion.js`.
- **Verificación de navegador**: `comprobar_navegador.js`; se ampliará para cubrir la comprobación automática de contraste y tamaños de SC-001 sin registrar textos ni valores.
- **Salidas**: el mismo HTML sirve para web y APK de Cordova. La app nativa queda fuera; cualquier retirada o fusión de contenido que afecte a paridad se refleja en `android/paridad.json`.
- **Dependencias**: JavaScript y CSS sin dependencias externas ni recursos de red.
- **Pruebas**: `comprobar.py coherencia`, `comprobar.py specs`, generación sin sincronizar, comprobación de navegador en escritorio y móvil, consola sin errores y revisión visual de las diez pestañas.

## Comprobación de la constitución

Puerta inicial y de revisión del diseño: **cumple** en todos los principios.

| Principio | Evaluación |
|---|---|
| I. La media maratón manda | Cumple: mejora la lectura del dashboard sin cambiar entrenamiento, objetivos ni datos del plan. |
| II. Privacidad | Cumple: no se incorporan datos personales; las comprobaciones miden presentación y no guardan textos ni valores. |
| III. Decide el usuario | Cumple: la spec y este plan requieren aprobación del propietario antes de tareas e implementación. |
| IV. En español | Cumple: plan, investigación, guía, mensajes y nombres visibles nuevos serán en español. |
| V. Un solo sitio para cada dato | Cumple: solo cambia presentación; los nombres de actividad se centralizan y se comprueba coherencia. |
| VI. Una interfaz, todas las salidas | Cumple: un HTML, claro/oscuro, sin recursos externos, usable en móvil; Cordova recibe el mismo HTML; la lógica común queda sin DOM. |
| VII. Verificado y documentado | Cumple: criterios SC, comprobaciones automáticas, navegador, consola y documentación de cierre quedan en el plan de tareas posterior. |
| VIII. Control de versiones | Cumple: rama de cambio, commits por fichero, hooks activos y sin push, merge ni etiquetas sin autorización. |
| IX. Colaboración entre agentes | Cumple: Codex prepara plan, tareas y análisis; Claude Code implementa y verifica tras las aprobaciones. |

## Estructura y alcance

### Documentación

```text
specs/0087-direccion-de-arte/
├── spec.md       # requisitos aprobados
├── plan.md       # este plan
├── research.md   # investigación y decisiones técnicas
├── quickstart.md # verificación para implementación
└── tasks.md      # se creará solo tras aprobar este plan
```

### Código que estudiará o podría cambiar Claude Code

```text
build_dashboard.py
ui/mobile.css
ui/mobile.js
ui/forma.js
ui/peso.js
ui/actividad.js
ui/tipos.js
ui/plan.js
ui/nutricion.js
comprobar_navegador.js
android/paridad.json  # solo si cambia el contenido visible por retirada o fusión
```

No se autoriza tocar fuentes de datos, cálculos del plan, sincronización, Garmin, Supabase, el reloj ni la app nativa en esta spec.

## Diseño por fases

### Fase P1 — Legibilidad, gráficos y navegación móvil

1. Consolidar las reglas de contraste para claro y oscuro, incluidos botones, chips, etiquetas y gráficos.
2. Elevar ejes, leyendas y textos de gráficos a la escala tipográfica aprobada.
3. Corregir gráficos de Peso y Forma: una escala por magnitud, ejes plausibles, fechas coherentes y atípicos señalados.
4. Sustituir la hamburguesa móvil por barra inferior con **Hoy, Agenda, Plan y Resumen**, y **Más** para el resto.
5. Hacer visible el nombre de la pestaña activa y limitar los elementos fijos a una franja opaca contenida.
6. Mantener la app nativa fuera de esta entrega; la APK de Cordova hereda el mismo HTML.
7. Integrar en `comprobar_navegador.js` la medición automática de SC-001 sin persistir contenido.

Salida: SC-001, SC-002 parcial, SC-004, SC-005 y SC-006 verificables.

### Fase P2 — Sistema visual, contenido y estados

1. Definir un solo juego de tokens para claro y oscuro: color semántico, escala de espaciado, tipografía, radios y sombras.
2. Adoptar la pila de fuentes del sistema aprobada; no embebir Inter ni cargar recursos externos.
3. Centralizar color semántico, tipos de actividad y nombres en español; sustituir iconos emoji de interfaz por SVG monocromo accesible.
4. Extraer la lógica común de renderizado a `ui/*.js` sin acceso al DOM cuando corresponda.
5. Eliminar repeticiones de Hoy, Resumen y Agenda sin alterar significado ni datos.
6. Ordenar primero lo del día y plegar contenido de consulta; destacar el bloque actual y la métrica protagonista.
7. Convertir tablas móviles en filas-tarjeta o detalle desplegable, sin scroll horizontal ni scroll vertical interior.
8. Crear el componente común de estados vacío, sin conexión y error, con acciones solo cuando resuelvan el estado.
9. Si se quita o fusiona contenido, actualizar `android/paridad.json`; no modificar la app Kotlin en esta spec.

Salida: SC-003, SC-007, SC-008, SC-010 y SC-011 verificables.

### Fase P3 — Acabado

1. Reservar el espacio de la barra de desplazamiento para evitar saltos de cabecera.
2. Ajustar rejillas y tarjetas para eliminar huecos sin introducir nuevos patrones arbitrarios.
3. Evitar que el control de sincronización tape contenido y respetar el espacio seguro de la barra inferior.
4. Garantizar zonas táctiles mínimas, selector de tema con nombres y estado anunciado.
5. Revisar textos largos, calendarios, leyendas y pie en las diez pestañas.

Salida: SC-009, SC-012 y los detalles H-M1 a H-M9.

## Orden y dependencias

`tokens y reglas de medición → P1 → componentes visuales y diccionarios → P2 → acabado P3 → verificación final`

La medición de contraste y tamaños debe existir antes de cerrar P1. Los tokens y diccionarios deben existir antes de migrar tarjetas, gráficos y estados en P2. Las tareas de P3 no pueden ocultar un fallo de P1 o P2.

## Verificación y puerta de salida

- Ejecutar la batería de navegador en claro/oscuro, escritorio/375 px y las diez pestañas.
- Confirmar contraste, tamaños, ejes, fechas, toques, elementos fijos, tablas y estados.
- Ejecutar `comprobar.py coherencia` y `comprobar.py specs`.
- Regenerar el dashboard sin sincronizar y revisar consola y navegador.
- Revisar que no aparezcan datos personales en diff, commits, logs ni artefactos.
- Documentar arquitectura, criterios y changelog en la fase de cierre de `tasks.md`, si el cambio finalmente altera esos documentos.

No se considera lista ninguna fase si una comprobación está omitida o si queda una contradicción entre pestañas.

## Aprobación

El propietario debe aprobar este plan antes de ejecutar `$speckit-tasks` o `$speckit-analyze`. Esa aprobación se añadirá al Registro de cambios de la spec con el hash del plan. Hasta entonces no se implementa ni se preparan tareas.
