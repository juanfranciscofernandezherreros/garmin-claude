# 0030 — Hoy más enfocado, Resumen en frases y acabados (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** `build_dashboard.py` (`renderHoy`, `recovery`, `daily`, `renderRd`, `renderRs`, botón de tema, colores), `coach.py` (solo expone las frases del mensaje por separado)
- **Backlog:** [backlog.md](backlog.md) · resuelve 0029/B1
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

- **Hoy** mezcla 12 tarjetas al mismo nivel: lo que decide el día (sesión, recuperación, carrera) compite con métricas e históricos de 30 días.
- **Resumen**: el análisis del entrenador es un párrafo largo seguido.
- **Acabados**: el botón de tema es un carácter de texto (◐ ☀ ☾); el texto gris pequeño tiene poco contraste; la gráfica de sueño colorea por puntuación pero solo lo dice un subtítulo, sin leyenda.

## Objetivo

Hoy responde en un vistazo «qué hago hoy y cómo estoy»; el Resumen se lee en frases cortas; y los detalles de acabado se ven cuidados.

## Alcance

**Incluye:**
- **Hoy:** arriba se queda igual (sesión de hoy, próxima carrera, esta semana y la valoración de recuperación). Las cuatro tarjetas de sueño, VFC, pulso en reposo y Body Battery pasan a **una sola franja compacta** con las cuatro cifras y su comparación. La tarjeta de pasos y calorías de hoy se queda. Las gráficas de 30 días (sueño, VFC y pulso, y la tabla o gráficas de pasos) **pasan a Forma**, en una sección «Recuperación y actividad diaria · 30 días» al final.
- **Resumen:** el mensaje del entrenador se muestra como lista de frases, una por línea. Se ven las 3 primeras y el resto en un desplegable «Ver análisis completo». `coach.py` entrega las frases por separado (`msg_partes`) además de `msg`; el texto de cada frase no cambia.
- **Botón de tema:** iconos SVG de sol (claro), luna (oscuro) y medio círculo (automático) en lugar de caracteres de texto, con el mismo comportamiento y `title`.
- **Contraste:** el gris de texto secundario (`--mut`) sube de contraste en claro y en oscuro hasta al menos 4,5:1 sobre las tarjetas.
- **Sueño:** leyenda bajo la gráfica con los colores y su significado: ≥ 80 bueno, 60–79 regular, < 60 flojo, sin datos.

**No incluye:**
- Cambiar umbrales, veredictos ni textos del entrenador.
- Cambiar la lógica de la valoración de recuperación.
- La APK (sigue en 0026/B1).

## Criterios de aceptación

- [x] CA1 — Hoy: en 1280 y 375 px, las cuatro métricas de recuperación van en una única tarjeta y no hay gráficas de 30 días ni la tabla de 30 días de pasos.
- [x] CA2 — En 375 px, Hoy pasa de ~3 a menos de 2 pantallas de alto.
- [x] CA3 — Forma tiene al final la sección de 30 días con la gráfica de sueño, la de VFC y pulso, y la de pasos y calorías, y se dibujan.
- [x] CA4 — Resumen: el mensaje sale como lista de frases; se ven 3 y el resto aparece al abrir «Ver análisis completo»; las frases juntas son idénticas a `msg`.
- [x] CA5 — El botón de tema muestra un icono SVG distinto en automático, claro y oscuro, y sigue cambiando el tema y guardándolo.
- [x] CA6 — `--mut` sobre `--card` da contraste ≥ 4,5:1 en tema claro y oscuro.
- [x] CA7 — La gráfica de sueño tiene leyenda con los cuatro colores y sus rangos.
- [x] CA8 — Sin scroll horizontal, tema oscuro correcto y `comprobar.py navegador` sin errores.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `recovery()` devuelve la franja compacta en lugar de las cuatro tarjetas `tile`; nueva función `recHist()` con las dos tarjetas de 30 días. `daily()` se divide: la tarjeta de hoy se queda en Hoy y la de «Últimos 30 días» pasa a `dailyHist()`. `renderRd()` añade al final `recHist()` y `dailyHist()` y llama a `recCharts()` y `dailyChart()`.
- `coach.py`: añade `"msg_partes": msg` (la lista ya existente) al resultado. `renderRs()` pinta `msg_partes` (o `msg` si no existe) como lista con `<details>`.
- Tema: un objeto `TEMA_SVG` con tres iconos; `ap()` pone el SVG en `#theme`.
- `--mut`: claro `#4b5563`, oscuro `#a8b3c2` (se comprueba el contraste al implementar).
- Leyenda de sueño: fila de cuatro muestras de color con `var(--ok)`, `var(--warn)`, `var(--bad)` y `var(--neutral)`.

## Riesgos y datos sensibles

- `comprobar.py navegador` comprueba que las gráficas se dibujan en cada pestaña: hay que confirmar que sigue encontrando las de Hoy y Forma tras el cambio.
- `ui/mobile.js` sustituye `bars`/`line`: los contenedores cambian de pestaña pero no de función.
- `coach.py` solo añade un campo; el Resumen sigue funcionando con `msg` si falta (skill `ajustar-resumen` para comprobarlo).
- Sin datos personales en la spec.

## Verificación

- CA1–CA3: navegador en 1280 y 375 px, contando tarjetas y gráficas por pestaña y midiendo la altura.
- CA4: comparar el texto de la lista con `PL.coach.msg` y abrir el desplegable.
- CA5: pulsar el botón tres veces y comprobar el SVG y `data-theme`.
- CA6: calcular el contraste con los colores resueltos.
- CA7–CA8: captura, tema oscuro y `comprobar.py navegador`.

## Registro de cambios de la spec

- 2026-11-25 — creada a partir de 0029/B1.
- 2026-11-25 — aprobada por el usuario; en curso.
- 2026-11-25 — durante la verificación apareció una llave `}` sobrante en el CSS (de la 0028) que anulaba la regla siguiente; corregida porque impedía cumplir CA1.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
