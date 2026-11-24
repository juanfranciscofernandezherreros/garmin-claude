# 0017 — Marcas redondas en el eje de la gráfica de sueño (SDD)

- **Estado:** cerrada (aprobada de antemano por el usuario junto con todo el backlog pendiente, 24/11)
- **Fecha:** 2026-11-24
- **Tipo:** interfaz
- **Resuelve:** 0008/B2 (marcas redondas en el eje de la gráfica de sueño)
- **Afecta a:** `build_dashboard.py` (`bars()` y la gráfica `#h1`), `ui/mobile.js` (su `bars()`, que sustituye a la del dashboard), `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

`bars()` pone 4 marcas en el eje vertical en 0, 1/3, 2/3 y el máximo de los datos. En la gráfica de sueño salen valores como «7 h 52» o «5 h 15», que no sirven para leer de un vistazo cuánto se ha dormido.

## Objetivo

El eje de la gráfica de sueño marca horas enteras («0 h», «3 h», «6 h», «9 h»…), y las barras se escalan a ese eje.

## Alcance

**Incluye:**
- Opción nueva `paso` en `bars()` (la de `build_dashboard.py` y la de `ui/mobile.js`, que es la que se ve): si se da, el máximo del eje se redondea hacia arriba a un múltiplo del paso más pequeño de la lista `paso` que deje como mucho 4 intervalos, y las marcas van en esos múltiplos. Opción `tfmt` para el texto de las marcas.
- La gráfica de sueño usa `paso:[1,2,3]` y `tfmt:v=>v+' h'`.

**No incluye:**
- Las otras tres gráficas de barras (pasos, volumen semanal y por tipo): sin `paso`, `bars()` se comporta igual que hoy.

## Criterios de aceptación

- [x] CA1 — Las marcas del eje de sueño son horas enteras, como mucho 5 (0 incluido), y el valor más alto del eje es ≥ que la barra más alta.
- [x] CA2 — Las otras pestañas y gráficas no cambian (huellas iguales a las de antes, salvo la pestaña donde está la gráfica de sueño).
- [x] CA3 — `comprobar.py navegador` pasa; escritorio y móvil sin errores.
- [x] CA4 — `0008/B2` queda `hecho (spec 0017, T2)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```js
function bars(el,data,{fmt=v=>v,color='var(--ac)',h=190,colors,paso,tfmt}={}){
 let mx=Math.max(1e-9,...data.map(d=>d[1])),nt=3;
 if(paso){const s=paso.find(s=>Math.ceil(mx/s)<=4)||paso.at(-1);nt=Math.ceil(mx/s);mx=nt*s}
 … marcas en i/nt, texto con (tfmt||fmt)
```

## Riesgos y datos sensibles

- Cambiar sin querer las otras gráficas: lo cubre CA2.
- Sin datos personales en la spec.

## Verificación

- CA1: leer en el navegador los textos de las marcas de `#h1` y compararlos con el máximo de los datos.
- CA2: huellas de las pestañas antes y después.
- CA3: `comprobar.py navegador`.

## Registro de cambios de la spec

- 2026-11-24 — creada y aprobada (aprobación previa del usuario para todo el backlog pendiente).
- 2026-11-24 — al verificar, el eje no cambiaba: `ui/mobile.js` sustituye `bars()` por su propia versión al ancho real. Se añade `ui/mobile.js` al alcance (mismo cambio en las dos funciones).
- 2026-11-24 — implementada y cerrada. CA1–CA4 y CA-cierre verificados.
