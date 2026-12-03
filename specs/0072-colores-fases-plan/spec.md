# 0072 — Color para las fases «Transición» y «Pico específico» (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-12-03
- **Tipo:** corrección
- **Afecta a:** `ui/plan.js` (constante `PH`, comprobación `coherencia()`); pestaña Plan y calendario de Agenda/Hoy que usan los colores de fase
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La comprobación de coherencia (spec 0063) da tres errores en el plan actual: tres semanas tienen fase sin color en el mapa `PH` de `ui/plan.js`. Las fases son «Transición» (semanas del 21/12 y 28/12) y «Pico específico» (semana del 08/03). Mientras haya errores, el cambio no se da por terminado (regla `coherencia.md`).

## Objetivo

Que cada fase del plan tenga color en el calendario y que la comprobación de coherencia pase sin errores de color.

## Alcance

**Incluye:**
- Añadir a `PH` (`ui/plan.js`) un color para «Transición» y otro para «Pico específico».
- Revisar la pestaña Plan y el calendario para ver que las semanas de esas fases se pintan con su color.

**No incluye:**
- Renombrar fases ni cambiar el plan (`semanas[].fase` en Supabase). Eso es un cambio de plan y lo aprueba el usuario (`plan.md`).
- Cambiar cómo `coach.py` trata esas fases (ver backlog B1).

## Criterios de aceptación

- [x] CA1 — `PH` tiene entrada para «Transición» y para «Pico específico», con colores que no repiten los de las fases existentes (`Específica` naranja, `Competición` rojo, `Descarga` gris).
- [x] CA2 — `comprobar.py coherencia` no da ningún error de color de fase.
- [x] CA3 — En la pestaña Plan, las semanas del 21/12, 28/12 y 08/03 se pintan con el color nuevo, en escritorio y en móvil (375 px) sin scroll horizontal, con consola sin errores.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». (Fijo en todas las specs.)

## Diseño

Cambio de dos líneas en el objeto `PH` de `ui/plan.js`, que ya usa colores hexadecimales por fase (patrón existente, no es un estado de salud, así que no aplica `var(--ok)` etc.). Propuesta de colores:

- «Transición»: `#eab308` (amarillo).
- «Pico específico»: `#ec4899` (rosa). Se descartó el naranja porque ya es «Específica».

La app nativa no tiene su propio mapa de colores de fase: lee `datos.json`, que se genera desde `ui/plan.js`. Hay que comprobar que `comprobar.py android` sigue en verde.

Alternativa descartada: renombrar las fases en el plan para que coincidan con `PH`. Obliga a cambiar el plan y no arregla nada que el usuario no haya pedido.

## Riesgos y datos sensibles

- Las fases son texto libre en el plan: si alguna vez se escribe otra variante («Transicion», sin tilde), volverá el error. La comprobación lo seguirá detectando.
- No hay datos personales en este cambio.

## Verificación

- `.\.venv\Scripts\python.exe comprobar.py coherencia`: CA2.
- `build_dashboard.py` sin sincronizar: `dashboard: OK`, `navegador: OK`, `servidor: OK`.
- Navegador en `http://127.0.0.1:5182`, pestaña Plan y Agenda: CA3 (captura de pantalla y lectura de consola).
- `comprobar.py android`: sin cambios de paridad.

## Registro de cambios de la spec

- 2026-12-03 — creada como borrador a partir de la comprobación de coherencia de la generación del dashboard.
- 2026-12-03 — aprobada por el usuario con los colores propuestos.
- 2026-12-03 — pasada a main (PR #45); CA3 comprobado en el dashboard del usuario. Cerrada.
