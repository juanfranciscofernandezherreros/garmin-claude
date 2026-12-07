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
