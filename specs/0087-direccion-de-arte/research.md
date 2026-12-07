# Investigación de la spec 0087

## Decisión 1: conservar el HTML único y sin recursos externos

**Decisión**: los cambios se harán en los estilos incrustados de `build_dashboard.py` y en la lógica común de `ui/*.js`, sin añadir librerías, fuentes remotas ni imágenes externas.

**Motivo**: la constitución exige una única salida HTML para web y Cordova, sin dependencias de red. La APK de Cordova recibirá automáticamente el mismo HTML.

**Alternativas descartadas**: Inter embebida (aumenta el tamaño y contradice la decisión aprobada de pila de fuentes del sistema); un framework visual externo (duplica estilos y añade dependencia).

## Decisión 2: tokens semánticos centralizados

**Decisión**: habrá un bloque único de tokens para claro y otro para oscuro, con color semántico, tipografía, espaciado, radios y sombras. Los gráficos y los módulos `ui/*.js` consumirán esos significados, no colores hexadecimales sueltos.

**Motivo**: evita las definiciones duplicadas detectadas y permite comprobar SC-003 de forma determinista.

**Alternativas descartadas**: mantener estilos por pestaña (perpetúa la divergencia); convertir todos los estilos en clases nuevas sin una fuente única de tokens (no resuelve la gobernanza visual).

## Decisión 3: tres entregas por riesgo y prioridad

**Decisión**: P1 desbloquea legibilidad, gráficos honestos y navegación móvil; P2 consolida el sistema visual, iconos, contenido y estados; P3 remata composición, controles y detalles.

**Motivo**: permite verificar cada incremento y prioriza los fallos que pueden inducir decisiones erróneas o impedir el uso diario.

## Decisión 4: medición automática sin conservar contenido

**Decisión**: `comprobar_navegador.js` medirá contraste, tamaños, zonas táctiles, elementos fijos, desbordamientos y tema en una matriz de pestañas y anchos. El resultado será agregado y no guardará textos ni valores del usuario.

**Motivo**: SC-001 debe ser reproducible y compatible con privacidad.md.

**Alternativas descartadas**: inspección visual únicamente (no garantiza regresión cero); registrar el HTML o textos capturados (innecesario y contrario a privacidad).

## Decisión 5: contenido y paridad

**Decisión**: los cambios de presentación no alteran datos ni cálculos. Si P2 retira o fusiona contenido visible, se actualizará `android/paridad.json`; la app nativa queda fuera de esta spec.

**Motivo**: mantiene el principio de una interfaz y todas las salidas sin ampliar el alcance a Kotlin/Compose.

## Inventario del código de la interfaz (implementación, T001 y T002)

### Estilos de `build_dashboard.py` (bloque `<style>`, T001)

- **Dos juegos de tokens claros**: el primer `:root` (línea ~20, con `--ok`, `--warn`, `--bad`, `--neutral`, `--club`, `--club-f`) y el de la «capa de diseño» (línea ~97), que pisa `--bg`, `--tx`, `--mut`, `--bd` y `--sh` con otros valores y añade `--r`.
- **Tres definiciones del tema oscuro**: `@media(prefers-color-scheme:dark){:root{…}}` (línea ~22, sin `--ok/--warn/--bad`), `@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){…}}` y `:root[data-theme="dark"]{…}`, con fondos distintos entre la primera y las otras dos. En `ui/mobile.css` hay otras dos para el tooltip.
- **Tipografía**: `body` se declara dos veces (`system-ui…` y `Inter,"Segoe UI",…`); `h2` dos veces (12 px y 11,5 px); tamaños sueltos de 9 a 30 px en `.kpi`, `.hero`, `.rsi`, `.ckp`, `.kp`, `.chip2`, `.done`, `.cc`, `.agr`, `.agn`, tablas y `svg text` (10 px aquí y 11 px en `ui/mobile.css`).
- **Colores fijos**: `#fff` del botón y las pestañas activas (texto blanco sobre `--ac`, que en oscuro es azul claro → contraste insuficiente), `#111827` del tooltip, gradiente del logo, `#ef4444` del día de carrera (`.cc.rc`), `rgba(147,51,234,…)` del club, `#2563eb/#1d4ed8/#3b82f6/#93c5fd` del botón de sincronizar.
- **Radios**: 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14 (`--r`), 16, 18, 99 y 999 px y 50 %.
- **Fijos**: `header.topbar` (sticky, translúcido con `backdrop-filter`), `#sincro` (fijo abajo a la derecha), `.cmpbar` (sticky abajo), `#drc .back` (sticky en el detalle).
- **Navegación**: `#tabs` en la barra superior; por debajo de 1100 px se oculta tras `#navtg` (☰) y se despliega en vertical. `setTab()` y `navMenu()` (líneas ~873–879) la gobiernan.
- **Renderizadores con estilo en línea** (unos 190 `style=`): `pasosSesion` (etiquetas de color de Hoy y Nutrición), `hero`, `recovery`, `renderRs`, `renderAg`, `renderPl`, `renderCal`, `renderNu`, `renderPs`, `renderRd`, `renderLs` y los colores de serie de los gráficos (`#f97316`, `#0ea5e9`, `#ef4444`, `#8b5cf6`, `#22c55e`, `#16a34a`, `#6366f1`, `#94a3b8`, `#cbd5e1`…).

### `ui/*.js` y `ui/mobile.css` (T002)

- **Los gráficos los dibuja `ui/mobile.js`**: sustituye `window.bars` y `window.line` de `build_dashboard.py` en todos los anchos. Ahí van las reglas de ejes, dominios, rótulos y tamaño de texto (FR-004 a FR-007). `line()` usa la escala de la primera serie para el eje y una escala propia para cada serie: es el origen de las «dos escalas sobre un eje» de Peso.
- **`ui/tipos.js`**: diccionario `T` de tipos de Garmin `[nombre, icono emoji, color]`; los tipos que no están (`indoor_cardio`, `hiit`…) salen con el nombre crudo de Garmin (`ti()`), de ahí «indoor cardio» y «hiit». Lo usa también `ui/exportar_app.js` (app nativa).
- **`ui/plan.js`**: 26 colores fijos de los tipos de día del calendario (`COL`) y la leyenda; lógica sin DOM que también ejecuta Node para la app nativa.
- **`ui/forma.js`**: series de ritmo, FC y eficiencia por carrera con media móvil (eje x = índice de carrera); 3 colores fijos.
- **`ui/peso.js`**, **`ui/actividad.js`**, **`ui/nutricion.js`**: lógica sin DOM (series, filtros, días de comida); no tienen estilos ni colores. Los renderizadores de esas pestañas están en `build_dashboard.py` (`renderPs`, `renderLs`, `renderNu`).
- **`ui/agenda.js`**: 3 colores fijos de los estados del día.
- **`ui/mobile.css`**: estilos de menos de 860 px (16 `font-size`, radios 10–18 px, `!important` en tarjetas y rejillas), tablas desplazables con máscara (`.tw`), apilado de filas etiqueta/valor solo por debajo de 620 px y por selector de atributo `style*=…`.
