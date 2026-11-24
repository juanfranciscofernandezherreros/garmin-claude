# 0009 — Decimales con coma en todo el dashboard (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad (interfaz)
- **Resuelve:** 0008/B1 (decimales con coma)
- **Afecta a:** `build_dashboard.py` (JavaScript de la interfaz), `coach.py` (textos del Resumen), `ARQUITECTURA.md` §7
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El dashboard está en español pero muestra los decimales con punto: «0.0 de 18 km», «TE 3.7», «VO2 máx 51.5», «10.11 km». Un escaneo del texto visible el 24/11 encontró **252** números con punto decimal: Agenda 93, Entrenamientos 96, Rendimiento 21, Plan 15, Detalle de actividad 13, Resumen 8, Nutrición 4 y Hoy 2.

Salen de tres sitios:
- `toFixed()` en el JavaScript (unos 35 usos que se muestran).
- Valores sin formatear o redondeados a mano (`Math.round(x*10)/10`): VO2 máx, peso, diferencias.
- Textos de `coach.py` con formato de Python (`f"{x:.1f}"`).

## Objetivo

Todos los decimales visibles usan coma, como el resto del texto en español. El separador de miles se mantiene como está («23.229 pasos»).

## Alcance

**Incluye:**
- Una función `fN(v, d)` en el JavaScript que formatea con coma y `d` decimales fijos (`toLocaleString('es-ES', …)` con agrupación de miles desactivada para no cambiar los enteros de cuatro cifras).
- Sustituir por `fN` todos los decimales **que se muestran**: textos, tarjetas, tablas, etiquetas de ejes y textos emergentes de las gráficas.
- Formatear con coma los valores que hoy salen sin formato (VO2 máx, peso, W/kg, diferencias).
- Una función equivalente en `coach.py` para los textos del Resumen.

**No incluye:**
- Los `toFixed` que generan coordenadas SVG de las gráficas (líneas y puntos): con coma, el dibujo se rompe. Se dejan como están.
- Los datos internos (`PL`, `plan.json`): siguen con punto, que es lo que exige JSON.
- Los textos escritos a mano en `plan.json` (ya están en español).
- Cambiar el número de decimales de ningún valor.

## Criterios de aceptación

- [x] CA1 — El escaneo del texto visible (las 7 pestañas, la Agenda con 60 días, el detalle de una actividad con distancia y una sesión del plan) encuentra **0** números con punto decimal. Expresión: un número, un punto y 1 o 2 cifras que no siguen con otra cifra.
- [x] CA2 — El número de decimales de cada valor no cambia: cada número del escaneo de antes aparece después con coma en lugar de punto, en el mismo orden.
- [x] CA3 — Los textos emergentes de las gráficas (tooltips) usan coma: comprobado en al menos tres gráficas (sueño, VO2 y peso).
- [x] CA4 — Las gráficas se siguen dibujando igual: las coordenadas SVG no cambian (huella de los atributos `d`, `cx` y `cy` idéntica antes y después).
- [x] CA5 — El Resumen (`coach.py`) usa coma en sus textos, y su veredicto, avisos y números clave no cambian salvo el separador.
- [x] CA6 — `comprobar.py dashboard` pasa y no hay errores de consola.
- [x] CA7 — `ARQUITECTURA.md` explica `fN` y la regla: decimales que se muestran con `fN`, coordenadas SVG con `toFixed`. La regla `interfaz.md` lo recoge.
- [x] CA8 — `0008/B1` queda `hecho (spec 0009, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **JavaScript:** `const fN=(v,d=1)=>v==null||isNaN(v)?'–':(+v).toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:false})`. Se sustituye `x.toFixed(d)` por `fN(x,d)` solo donde se muestra.
- **Python:** `_n(x, d=1)` en `coach.py`, que formatea con `d` decimales y cambia el punto por coma. Se usa en los `f"{x:.1f}"` y `:.2f` del texto. Los porcentajes (`:.0%`) y los enteros (`:.0f`) no llevan decimales y no cambian.
- **Comparación (CA2, CA4, CA5):** antes de tocar nada se guardan los números del escaneo de cada pestaña, la huella de las coordenadas SVG y la salida de `coach()`.

## Riesgos y datos sensibles

- **Romper una gráfica** por cambiar un `toFixed` de coordenadas: lo cubre CA4.
- **Comparaciones de texto:** si algún código compara un texto con decimales (por ejemplo, para decidir un color), dejaría de coincidir. Se buscan antes de cambiar.
- Ningún dato personal nuevo.

## Verificación

- CA1, CA2: escaneo en el navegador antes y después.
- CA3: pasar el ratón por tres gráficas y leer el texto emergente.
- CA4: huella de los atributos SVG.
- CA5: comparación de `coach` con los puntos cambiados por comas.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada e implementada. Además de `fN` se añadió `fR` para valores ya redondeados (VO2, peso, diferencias): con decimales fijos, «+4 ppm» habría pasado a «+4,0 ppm», y CA2 pide no cambiar el número de decimales.
- 2026-11-24 — cerrada. CA1–CA8 y CA-cierre verificados: 258 → 0 decimales con punto, mismos números, mismas coordenadas SVG, tooltips con coma y Resumen igual salvo el separador.
