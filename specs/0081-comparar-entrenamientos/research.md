# Investigación y decisiones: Comparar entrenamientos (spec 0081)

## 1. Dónde vive la lógica

- **Decisión**: `ui/comparar.js`, sin DOM, incrustado por `build_dashboard.py` con un marcador `/*__COMPARAR_JS__*/` después de `ui/actividad.js`.
- **Por qué**: la regla `interfaz.md` pide que lo que se calcula en JavaScript para pintar vaya en `ui/*.js` sin DOM; así se prueba con Node y la app nativa podrá usarlo cuando se haga (P4).
- **Alternativas**: ampliar `ui/actividad.js` (mezcla dos responsabilidades y complica las pruebas); calcular en `datos_dashboard.py` (habría que precalcular todos los pares).

## 2. De dónde salen los valores

- **Decisión**: de los mismos campos de cada actividad que enseña el detalle (`distance`, `duration`, `averageSpeed`, `averageHR`, `maxHR`, `elevationGain`, `calories`), que vienen de Garmin vía Supabase.
- **Por qué**: SC-003 pide que coincidan con el detalle; recalcular desde los puntos GPS daría cifras distintas a las de Garmin.

## 3. Ritmo, velocidad y porcentaje

- **Decisión**: el ritmo se compara en segundos por km (`1000 / averageSpeed`), redondeado al segundo como lo enseña `fP`; la diferencia es `nueva − referencia` y el porcentaje `(nueva − referencia) / referencia × 100`. 360 → 330 s/km da −30 s/km y −8,33 %, y como en el ritmo menos es mejor, se lee como mejora. En ciclismo, velocidad en km/h (más es mejor). En natación, ritmo por 100 m.
- **Por qué**: es el ejemplo de la spec (SC-002) y lo que entiende un corredor; redondear antes de restar evita que «6:00 frente a 5:30» salga −29,9 s.
- **Ceros**: si la referencia es 0 o falta, el porcentaje es `null` y se pinta «—» (FR-010). Si falta cualquiera de los dos valores, la fila es «Sin datos» (FR-009).

## 4. Métricas por deporte

- **Decisión**: una tabla por familia de tipo de Garmin en `ui/comparar.js`:
  - **Ritmo** (carrera, cinta, trail, caminata, senderismo): distancia, tiempo, ritmo, FC media, FC máx, desnivel, kcal.
  - **Velocidad** (ciclismo, spinning, MTB, carretera): igual con velocidad en lugar de ritmo.
  - **Natación** (piscina, aguas abiertas): distancia, tiempo, ritmo /100 m, FC, kcal.
  - **Sin distancia** (fuerza, pilates, yoga, pádel…): tiempo, FC media, FC máx, kcal.
  - **Otros tipos**: tiempo, FC, kcal y distancia y desnivel si las dos los tienen.
- **Mismo deporte** = mismo `type` (supuesto de la spec: Carrera y Cinta no se mezclan).

## 5. Colores (tabla de interpretación)

- **Decisión**: la de los supuestos de la spec, en una sola función. Condiciones parecidas = distancia dentro de ±20 % y desnivel con ≤ 50 m de diferencia o dentro de ±30 %. Cambios de menos del 1 % = «igual» (neutro). Ritmo/velocidad: verde o rojo solo con condiciones parecidas. FC media: verde si baja y rojo si sube solo con condiciones parecidas y ritmo igual o mejor (±3 %). El resto, neutro.
- **Por qué**: la spec pide neutro ante la duda; la FC más baja no es mejora sin condiciones parecidas.
- Los colores se pintan con `var(--ok)`, `var(--bad)` y `var(--neutral)` (regla `interfaz.md`).

## 6. Representación visual

- **Decisión**: en cada fila, una barra divergente desde el centro, con longitud proporcional al porcentaje (tope ±50 % para que una diferencia enorme no tape las demás) y el color de la fila. SVG o `div` con ancho en %, sin librerías.
- **Alternativas**: gráfico de barras agrupadas con los dos valores (las unidades de cada métrica no se pueden comparar en un mismo eje).

## 7. Selección de actividades

- **Decisión**: el botón «Comparar entrenamientos» en la barra de herramientas de la lista activa un modo de selección (`st.cmp = {sel: []}`): tocar una actividad la marca en vez de abrir el detalle; tras marcar la primera, las de otros deportes se ven atenuadas y, si se tocan, se avisa de que no son comparables (SC-005) sin marcarlas. Una barra fija dice «1 de 2», «Comparar» (activo con dos) y «Cancelar». Los filtros de periodo y tipo y la búsqueda que ya tiene la pestaña sirven para encontrarlas (FR-015).
- **Volver**: la pantalla usa el panel `#dr`; «← Volver» lo cierra y deja la lista en modo de selección con la selección vacía, con los mismos filtros (FR-013).
- **Avisos**: sin actividades en el filtro, «No hay actividades para comparar»; si el deporte de la primera marcada solo tiene una, «Hacen falta al menos dos actividades del mismo deporte».

## 8. Resumen y «Copiar para Claude» (opción C)

- **Decisión**: `resumenComparacion(c)` devuelve 3–5 frases construidas con plantillas a partir de las filas: primero el aviso de cautela si lo hay, después las filas en verde y rojo (de más a menos cambio) y una frase con las neutras más grandes; nunca nombra métricas que no estén en la comparación ni da consejos médicos. `textoParaClaude(c)` devuelve un texto con el deporte, las dos columnas de valores, las diferencias y una instrucción («explícame en lenguaje sencillo qué ha cambiado, sin inventar datos ni dar consejos médicos»), sin nombre de la actividad, fecha exacta (solo «la primera» y «la segunda, N días después») ni lugar.
- **Indicador y reintento**: el resumen local es instantáneo y no falla por red; aun así se calcula tras pintar las métricas, con un «Preparando el resumen…» y, si lanza un error, un mensaje y «Reintentar» (FR-012, SC-008, que se prueba forzando el fallo).
- **Copiar**: `navigator.clipboard.writeText`; si no está o falla (fichero local, APK), se enseña el texto en un `<textarea>` de solo lectura para copiarlo a mano.

## 9. Pruebas

- **Decisión**: `ui/comparar_pruebas.js` con casos (`6:00 → 5:30`, ceros, datos que faltan, deportes distintos, condiciones distintas, FC, fuerza, ciclismo, resumen sin métricas inventadas) y `comprobar.py comparar`, que lo ejecuta con Node junto con `ui/formato.js`, `ui/tipos.js` y `ui/comparar.js`. No hay marco de pruebas en el proyecto; se sigue el estilo de `comprobar_coherencia.js`.

## 10. App nativa

- **Decisión**: las tarjetas nuevas (`<h2>` de la pantalla de comparación) se anotan en `android/paridad.json` con `estado: "pendiente"`: `comprobar.py android` da aviso, no error. Sin cambios en Kotlin ni en `ui/exportar_app.js`.
